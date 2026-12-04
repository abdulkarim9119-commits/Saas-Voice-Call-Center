import json
import logging
import os
import tempfile
import time
import uuid
from contextlib import contextmanager

from .analysis import analyze
from .ollama import OllamaError, configured_ollama
from .store import db, initialize, recording
from .transcription import ModelUnavailable, NoSpeech, normalize_audio, provider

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


def enrich(call, report):
    try:
        ollama = configured_ollama()
        if ollama is None:
            return
        with stage(call, "Intelligence", "Ollama " + ollama.config.model):
            result = ollama.analyze(report["segments"])
        report["intelligence"] = {"status": "completed", "model": ollama.config.model, **result}
    except (OllamaError, ValueError) as error:
        log.warning("Ollama analysis for %s could not complete: %s", call, error)
        report["intelligence"] = {"status": "unavailable"}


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
                duration = normalize_audio(
                    recording(org, call), normalized,
                    denoise=os.getenv("VOCALIS_STT_DENOISE", "0") == "1",
                )
            with stage(call, "Transcription", "Speech provider selection"):
                engine = provider()
            with stage(call, "Recognition", engine.label):
                transcript = engine.transcribe(normalized, duration)
        with db() as connection:
            connection.execute("UPDATE calls SET status='Analyzing' WHERE id=?", (call,))
        with stage(call, "Analysis", "rules-v1"):
            report = analyze(transcript.segments)
            report["language"] = transcript.language
            report["transcription"] = {
                "provider": transcript.provider, "model": transcript.model, "device": transcript.device,
                "language_probability": transcript.language_probability, "languages": transcript.languages,
                "review_reasons": transcript.review_reasons,
            }
        enrich(call, report)
        with db() as connection:
            connection.execute(
                "UPDATE calls SET status='Human Review Required',report=?,duration=?,error=NULL WHERE id=?",
                (json.dumps(report), duration, call),
            )
    except Exception as error:
        log.exception("Processing failed for call %s", call)
        message = "Audio processing failed. Check worker logs before retrying."
        if isinstance(error, ModelUnavailable):
            message = "The configured transcription model is unavailable. Provision it and retry."
        elif isinstance(error, NoSpeech):
            message = "No intelligible speech was recognized. Review the source audio before retrying."
        with db() as connection:
            connection.execute(
                "UPDATE calls SET status='Failed',error=? WHERE id=?",
                (message, call),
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
