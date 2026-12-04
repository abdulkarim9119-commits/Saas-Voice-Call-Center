import json
import logging
import os
import subprocess
import tempfile
import time
import uuid
import wave
from contextlib import contextmanager

from pocketsphinx import Decoder

from .analysis import analyze
from .store import db, initialize, recording

log = logging.getLogger(__name__)


@contextmanager
def stage(call, name, engine):
    execution = uuid.uuid4().hex
    with db() as connection:
        connection.execute(
            "INSERT INTO executions VALUES (?, ?, ?, CURRENT_TIMESTAMP, NULL, 'Running', ?)",
            (execution, call, name, engine),
        )
    outcome = "Failed"
    try:
        yield
        outcome = "Completed"
    finally:
        with db() as connection:
            connection.execute(
                "UPDATE executions SET finished=CURRENT_TIMESTAMP,status=? WHERE id=?",
                (outcome, execution),
            )


def transcribe(path):
    with wave.open(path, "rb") as audio:
        samples = audio.readframes(audio.getnframes())
        duration = audio.getnframes() / audio.getframerate()
    if not 0.2 <= duration <= 300:
        raise ValueError("Recording duration must be between 0.2 and 300 seconds.")
    decoder = Decoder(samprate=16000, loglevel="ERROR")
    decoder.start_utt()
    decoder.process_raw(samples, False, True)
    decoder.end_utt()
    words = [word for word in decoder.seg() or [] if word.word[0] not in "<["]
    segments = []
    for offset in range(0, len(words), 12):
        group = words[offset:offset + 12]
        segments.append({"start": group[0].start_frame / 100,
                         "end": min(duration, (group[-1].end_frame + 1) / 100),
                         "text": " ".join(word.word.split("(")[0] for word in group),
                         "speaker": None})
    if not segments:
        raise ValueError("No intelligible speech was recognized.")
    return duration, segments


def run_one():
    with db() as connection:
        row = connection.execute(
            """UPDATE calls SET status='Transcribing'
               WHERE id=(SELECT id FROM calls WHERE status='Queued' ORDER BY created LIMIT 1)
               RETURNING id,org"""
        ).fetchone()
    if row is None:
        return False
    call, org = row
    try:
        with tempfile.TemporaryDirectory() as temporary:
            normalized = os.path.join(temporary, "normalized.wav")
            with stage(call, "Normalization", "FFmpeg"):
                subprocess.run(
                    ["ffmpeg", "-nostdin", "-v", "error", "-f", "wav", "-i", str(recording(org, call)),
                     "-t", "301", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", normalized],
                    check=True, capture_output=True, timeout=60,
                )
            with stage(call, "Transcription", "PocketSphinx English"):
                duration, segments = transcribe(normalized)
        with db() as connection:
            connection.execute("UPDATE calls SET status='Analyzing' WHERE id=?", (call,))
        with stage(call, "Analysis", "rules-v1"):
            report = analyze(segments)
            report["language"] = "en (recognizer configuration)"
        with db() as connection:
            connection.execute(
                "UPDATE calls SET status='Human Review Required',report=?,duration=?,error=NULL WHERE id=?",
                (json.dumps(report), duration, call),
            )
    except Exception:
        log.exception("Processing failed for call %s", call)
        with db() as connection:
            connection.execute(
                "UPDATE calls SET status='Failed',error=? WHERE id=?",
                ("Audio processing failed. Check worker logs before retrying.", call),
            )
    return True


def main():
    logging.basicConfig(level=logging.INFO)
    initialize()
    while True:
        if not run_one():
            time.sleep(1)


if __name__ == "__main__":
    main()
