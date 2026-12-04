"""Generate synthetic calls and score every reference, including failed recognition."""
import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
import time
import unicodedata
import wave
from collections import defaultdict
from pathlib import Path

from vocalis.transcription import normalize_audio, provider

MANIFEST = Path(__file__).resolve().parents[1] / "evaluation" / "cases.json"
ARABIC = str.maketrans("أإآٱى", "ااااي", "ـ")


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold().translate(ARABIC)
    text = "".join(
        character if character.isalnum() else
        "" if unicodedata.category(character).startswith("M") else " "
        for character in text
    )
    return re.sub(r"\s+", " ", text).strip()


def distance(reference, prediction):
    previous = list(range(len(prediction) + 1))
    for index, expected in enumerate(reference, 1):
        row = [index]
        for offset, actual in enumerate(prediction, 1):
            row.append(min(row[-1] + 1, previous[offset] + 1, previous[offset - 1] + (expected != actual)))
        previous = row
    return previous[-1]


def wav_seconds(path):
    output = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        timeout=15,
    )
    return float(output)


def generate_case(case, destination, tts, scratch):
    speech = scratch / "speech.wav"
    with wave.open(str(speech), "wb") as joined:
        joined.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
        for index, (language, text) in enumerate(case["parts"]):
            if index:
                joined.writeframes(b"\0" * 2 * 6615)
            part = scratch / "part.wav"
            rendered = subprocess.run(
                [*tts, "-v", language, "-s", "145", "--stdout", "--stdin"], input=text.encode(),
                check=True, capture_output=True, timeout=60,
            )
            part.write_bytes(rendered.stdout)
            # eSpeak's stdout header uses a placeholder size. EOF bounds the sample bytes.
            with wave.open(str(part), "rb") as audio:
                if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 22050):
                    raise ValueError("Unexpected eSpeak WAV output format.")
                joined.writeframes(audio.readframes(audio.getnframes()))
    command = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(speech)]
    if case["condition"] == "telephone":
        command += ["-af", "highpass=f=300,lowpass=f=3400", "-ar", "8000", "-c:a", "pcm_mulaw"]
    elif case["condition"] == "noise":
        # Fixed noise seed for repeatable, mixed pink background noise.
        command += [
            "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.12:seed=12345:r=22050",
            "-filter_complex", "amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95",
        ]
    subprocess.run([*command, str(destination)], check=True, timeout=60)


def generate(cases, folder, tts):
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        scratch = Path(temporary)
        for case in cases:
            generate_case(case, folder / f"{case['id']}.wav", tts, scratch)
    refs = [
        {key: value for key, value in case.items() if key != "parts"} | {
            "reference": " ".join(text for _, text in case["parts"]),
            "sha256": hashlib.sha256((folder / f"{case['id']}.wav").read_bytes()).hexdigest(),
        }
        for case in cases
    ]
    (folder / "references.json").write_text(json.dumps(refs, ensure_ascii=False, indent=2) + "\n")


def score(folder, output):
    cases = json.loads((folder / "references.json").read_text())
    denoise = os.getenv("VOCALIS_STT_DENOISE", "0") == "1"
    started = time.perf_counter()
    engine = None
    startup_error = None
    try:
        engine = provider()
    except Exception as error:
        startup_error = type(error).__name__ + ": " + str(error)
    load_seconds = time.perf_counter() - started
    samples = []
    groups = defaultdict(lambda: dict(samples=0, failed=0, word_errors=0, words=0, char_errors=0, chars=0))
    with tempfile.TemporaryDirectory() as temporary:
        normalized = Path(temporary) / "audio.wav"
        for case in cases:
            item = dict(case)
            source = folder / f"{case['id']}.wav"
            if hashlib.sha256(source.read_bytes()).hexdigest() != case["sha256"]:
                raise ValueError("Sample checksum mismatch: " + case["id"])
            start = time.perf_counter()
            prediction = ""
            error_message = startup_error
            detected_language = None
            try:
                if engine:
                    normalized.unlink(missing_ok=True)
                    duration = normalize_audio(source, normalized, denoise=denoise)
                    result = engine.transcribe(normalized, duration)
                    prediction = " ".join(segment["text"] for segment in result.segments)
                    detected_language = result.language
            except Exception as error:
                error_message = type(error).__name__ + ": " + str(error)
            reference = normalize(case["reference"])
            hypothesis = normalize(prediction)
            item.update(
                hypothesis=prediction, detected_language=detected_language, error=error_message,
                duration_seconds=round(wav_seconds(source), 3),
                processing_seconds=round(time.perf_counter() - start, 3),
                word_errors=distance(reference.split(), hypothesis.split()), words=len(reference.split()),
                char_errors=distance(reference.replace(" ", ""), hypothesis.replace(" ", "")),
                chars=len(reference.replace(" ", "")),
            )
            for group in ("overall", case["language"], case["language"] + "/" + case["condition"]):
                row = groups[group]
                row["samples"] += 1
                row["failed"] += int(error_message is not None)
                for key in ("word_errors", "words", "char_errors", "chars"):
                    row[key] += item[key]
            samples.append(item)
    for row in groups.values():
        row["wer"] = round(row["word_errors"] / row["words"], 4)
        row["cer"] = round(row["char_errors"] / row["chars"], 4)
    status = "scored" if engine and groups["overall"]["failed"] < len(samples) else "blocked"
    report = {"status": status, "provider": engine.label if engine else None, "startup_error": startup_error,
              "model_load_seconds": round(load_seconds, 3), "denoise": denoise, "groups": dict(groups), "samples": samples}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"provider": report["provider"], "startup_error": startup_error, "groups": groups}, indent=2))
    return status == "scored"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "score"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--tts", default="espeak-ng", help="eSpeak NG command, including optional Docker wrapper.")
    parser.add_argument("--output", type=Path, default=Path("evaluation/results.json"))
    args = parser.parse_args()
    if args.command == "generate":
        generate(json.loads(MANIFEST.read_text()), args.folder, shlex.split(args.tts))
    elif not score(args.folder, args.output):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
