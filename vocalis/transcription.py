"""Offline speech recognition and operator-controlled model provisioning."""
import argparse
import json
import os
import shutil
import subprocess
import wave
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Protocol

MODEL_SIZES = {
    "tiny": 80, "base": 150, "small": 500,
    "medium": 1550, "large-v3": 3150, "large-v3-turbo": 1700,
}
MIB = 1024**2
MAX_AUDIO_SECONDS = 3600
MAX_UPLOAD_BYTES = 128 * MIB


class ModelUnavailable(RuntimeError):
    """The configured engine could not be initialized."""


class NoSpeech(ValueError):
    """No recognizable speech was found within the recording."""


def cgroup_value(name):
    try:
        return Path("/sys/fs/cgroup", name).read_text().split()
    except OSError:
        return []


@dataclass(frozen=True)
class Hardware:
    cpu_threads: int
    ram_mib: int
    gpu_count: int
    gpu_vram_mib: int
    free_disk_mib: int


def cache_path():
    return Path(os.getenv("VOCALIS_STT_CACHE", Path(os.getenv("VOCALIS_DATA", "data")) / "models" / "whisper"))


def inspect_hardware(path):
    from ctranslate2 import get_cuda_device_count

    cpu = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    quota = cgroup_value("cpu.max")
    if quota and quota[0] != "max":
        cpu = min(cpu, max(1, int(quota[0]) // int(quota[1])))
    ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") if hasattr(os, "sysconf") else 0
    ceiling = cgroup_value("memory.max")
    if ceiling and ceiling[0] != "max":
        ram = min(ram or int(ceiling[0]), int(ceiling[0]))
    vram = 0
    if shutil.which("nvidia-smi"):
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, check=True, timeout=3,
            )
            # The provider uses CUDA device zero.
            vram = int(result.stdout.splitlines()[0].strip())
        except (subprocess.SubprocessError, OSError, ValueError, IndexError):
            pass
    try:
        gpu_count = get_cuda_device_count()
    except RuntimeError:
        gpu_count = 0
    directory = path.resolve()
    while not directory.exists():
        directory = directory.parent
    return Hardware(cpu, ram // MIB, gpu_count, vram, shutil.disk_usage(directory).free // MIB)


def choose_model(hardware):
    if hardware.free_disk_mib < 450 or 0 < hardware.ram_mib < 2048:
        return "tiny"
    if hardware.free_disk_mib >= 1500 and (
        (hardware.gpu_count and hardware.gpu_vram_mib >= 4096)
        or (hardware.cpu_threads >= 8 and hardware.ram_mib >= 8192)
    ):
        return "small"
    return "base"


@dataclass
class Transcript:
    segments: list[dict]
    language: str
    language_probability: float | None
    languages: list[dict]
    provider: str
    model: str
    device: str
    review_reasons: list[str]


class TranscriptionProvider(Protocol):
    label: str

    def transcribe(self, path: Path, duration: float) -> Transcript: ...


def normalize_audio(source, target, *, denoise=False):
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-f", "wav", "-i", str(source),
        "-map", "0:a:0", "-t", str(MAX_AUDIO_SECONDS + 1), "-ac", "1", "-ar", "16000",
    ]
    if denoise:
        command += ["-af", "highpass=f=80,afftdn=nf=-35"]
    command += ["-c:a", "pcm_s16le", str(target)]
    subprocess.run(command, check=True, capture_output=True, timeout=180)
    with wave.open(str(target), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    if not 0.2 <= duration <= MAX_AUDIO_SECONDS:
        raise ValueError("Audio must be at least 0.2 seconds and at most one hour.")
    return duration


class WhisperProvider:
    def __init__(self, model, name, device, *, multilingual=True, batch_size=1):
        self.model = model
        self.name = name
        self.device = device
        self.multilingual = multilingual
        self.batch_size = batch_size
        self.label = f"Faster-Whisper {name} ({device})"

    def transcribe(self, path, duration):
        batch = {"batch_size": self.batch_size} if self.batch_size > 1 else {}
        chunks, info = self.model.transcribe(
            str(path), task="transcribe", beam_size=5, word_timestamps=True,
            vad_filter=True, multilingual=self.multilingual, language_detection_segments=3,
            **batch,
        )
        segments = []
        reasons = set()
        for chunk in chunks:
            text = chunk.text.strip()
            if not text:
                continue
            confidence = {
                "average_log_probability": round(chunk.avg_logprob, 4),
                "no_speech_probability": round(chunk.no_speech_prob, 4),
            }
            words = [
                {"start": round(max(0, word.start), 3), "end": round(min(duration, word.end), 3),
                 "text": word.word, "probability": round(word.probability, 4)}
                for word in chunk.words or [] if min(duration, word.end) >= max(0, word.start)
            ]
            low_confidence = (
                chunk.avg_logprob < -0.8 or chunk.no_speech_prob > 0.6 or chunk.compression_ratio > 2.4
                or (words and sum(word["probability"] for word in words) / len(words) < 0.55)
            )
            if low_confidence:
                reasons.add("One or more segments have low model confidence.")
            segments.append({
                "start": round(max(0, chunk.start), 3), "end": round(min(duration, chunk.end), 3),
                "text": text, "speaker": None, "words": words,
                "confidence": confidence, "low_confidence": bool(low_confidence),
            })
        if not segments:
            raise NoSpeech("No intelligible speech was recognized.")
        if info.language_probability < 0.65:
            reasons.add("Automatic language detection is uncertain.")
        return Transcript(
            segments, info.language, info.language_probability,
            [{"language": language, "probability": probability}
             for language, probability in (info.all_language_probs or [])[:5]],
            "faster-whisper", self.name, self.device, sorted(reasons),
        )


class PocketSphinxProvider:
    label = "PocketSphinx English (experimental)"

    def transcribe(self, path, duration):
        from pocketsphinx import Decoder

        decoder = Decoder(samprate=16000, loglevel="ERROR")
        decoder.start_utt()
        with wave.open(str(path), "rb") as audio:
            while samples := audio.readframes(16000):
                decoder.process_raw(samples, False, False)
        decoder.end_utt()
        words = [word for word in decoder.seg() or [] if word.word[0] not in "<["]
        segments = []
        for offset in range(0, len(words), 12):
            group = words[offset:offset + 12]
            segments.append({
                "start": group[0].start_frame / 100,
                "end": min(duration, (group[-1].end_frame + 1) / 100),
                "text": " ".join(word.word.split("(")[0] for word in group),
                "speaker": None, "low_confidence": True,
            })
        if not segments:
            raise NoSpeech("No intelligible speech was recognized.")
        return Transcript(segments, "en", None, [], "pocketsphinx", "english-experimental", "cpu",
                          ["Experimental English-only provider used. Verify against the audio."])


@lru_cache(maxsize=2)
def load_whisper(name, cache, local_model, device, threads, multilingual, gpu_present, batch_size):
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    available_devices = ("cuda", "cpu") if device == "auto" and gpu_present else (
        "cpu" if device == "auto" else device,
    )
    for candidate in available_devices:
        try:
            model = WhisperModel(
                local_model or name, device=candidate,
                compute_type="int8_float16" if candidate == "cuda" else "int8",
                cpu_threads=min(8, threads), download_root=cache, local_files_only=True,
            )
            size = batch_size if batch_size is not None else (4 if candidate == "cuda" else 1)
            if size > 1:
                model = BatchedInferencePipeline(model=model)
            return WhisperProvider(model, name, candidate, multilingual=multilingual, batch_size=size)
        except (OSError, ValueError, RuntimeError) as error:
            last_error = error
    raise ModelUnavailable(f"Faster-Whisper model {name} could not be loaded.") from last_error


def provider():
    engine = os.getenv("VOCALIS_STT_PROVIDER", "faster-whisper")
    if engine == "pocketsphinx":
        return PocketSphinxProvider()
    if engine != "faster-whisper":
        raise ValueError("Unknown speech recognition provider.")
    hardware = inspect_hardware(cache_path())
    name = os.getenv("VOCALIS_STT_MODEL", "auto")
    name = choose_model(hardware) if name == "auto" else name
    if name not in MODEL_SIZES:
        raise ValueError("Unknown Faster-Whisper model.")
    device = os.getenv("VOCALIS_STT_DEVICE", "auto")
    if device not in ("auto", "cpu", "cuda"):
        raise ValueError("Unknown inference device.")
    batch_config = os.getenv("VOCALIS_STT_BATCH_SIZE", "")
    batch_size = int(batch_config) if batch_config else None
    if batch_size is not None and not 1 <= batch_size <= 16:
        raise ValueError("Whisper batch size must be between 1 and 16.")
    try:
        return load_whisper(
            name, str(cache_path()), os.getenv("VOCALIS_STT_MODEL_PATH"), device,
            hardware.cpu_threads, os.getenv("VOCALIS_STT_MULTILINGUAL", "1") == "1",
            hardware.gpu_count > 0, batch_size,
        )
    except ModelUnavailable:
        if os.getenv("VOCALIS_STT_FALLBACK") == "pocketsphinx":
            return PocketSphinxProvider()
        raise


def main():
    parser = argparse.ArgumentParser(description="Inspect hardware or provision an offline Faster-Whisper model.")
    parser.add_argument("command", choices=("inspect", "fetch"))
    parser.add_argument("--model", choices=("auto", *MODEL_SIZES), default="auto")
    parser.add_argument("--allow-large", action="store_true")
    args = parser.parse_args()
    path = cache_path()
    hardware = inspect_hardware(path)
    name = choose_model(hardware) if args.model == "auto" else args.model
    print(json.dumps({"hardware": asdict(hardware), "model": name, "estimated_model_mib": MODEL_SIZES[name]}))
    if args.command == "fetch":
        if MODEL_SIZES[name] >= 1000 and not args.allow_large:
            parser.error("Downloading this model requires explicit authorization and --allow-large.")
        if hardware.free_disk_mib < MODEL_SIZES[name] * 2:
            parser.error("Insufficient disk space for this model and temporary files.")
        from faster_whisper.utils import download_model

        print(download_model(name, cache_dir=str(path)))


if __name__ == "__main__":
    main()
