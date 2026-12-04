import json
import subprocess
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from scripts.evaluate_transcription import distance, normalize
from vocalis.analysis import analyze
from vocalis.api import app
from vocalis.ollama import OllamaConfig, OllamaError, OllamaProvider
from vocalis.store import create_admin
from vocalis.transcription import (
    Hardware, ModelUnavailable, NoSpeech, WhisperProvider, choose_model, normalize_audio, provider,
)

STRUCTURED = {"summary": "The customer requested a refund.", "primary_intent": "refund",
              "sentiment": "neutral", "evidence_segments": [0]}
SEGMENTS = [{"text": "I requested a refund."}]


def test_hardware_model_selection_and_opt_in_fallback(monkeypatch):
    assert choose_model(Hardware(4, 8192, 0, 0, 6000)) == "base"
    assert choose_model(Hardware(1, 1024, 0, 0, 400)) == "tiny"
    assert choose_model(Hardware(4, 16384, 1, 8192, 6000)) == "small"
    assert choose_model(Hardware(16, 16384, 0, 0, 6000)) == "small"
    monkeypatch.delenv("VOCALIS_STT_PROVIDER", raising=False)
    monkeypatch.delenv("VOCALIS_STT_FALLBACK", raising=False)

    def unavailable(*args):
        raise ModelUnavailable("Fixture without model weights.")

    monkeypatch.setattr("vocalis.transcription.load_whisper", unavailable)
    with pytest.raises(ModelUnavailable):
        provider()
    monkeypatch.setenv("VOCALIS_STT_FALLBACK", "pocketsphinx")
    assert "experimental" in provider().label


def test_whisper_segment_conversion_review_and_redaction(tmp_path):
    word = SimpleNamespace(start=0.1, end=0.5, word=" test@example.com", probability=0.27)
    chunk = SimpleNamespace(start=0.0, end=0.8, text="مرحبا test@example.com", words=[word],
                            avg_logprob=-1.1, no_speech_prob=0.1, compression_ratio=1.2)

    class Model:
        def transcribe(self, path, **options):
            assert options["multilingual"] and options["vad_filter"] and options["word_timestamps"]
            assert options["task"] == "transcribe"
            info = SimpleNamespace(language="ar", language_probability=0.55, all_language_probs=[("ar", .55)])
            return iter([chunk]), info

    report = WhisperProvider(Model(), "base", "cpu").transcribe(tmp_path / "test.wav", 1)
    assert report.language == "ar"
    assert len(report.review_reasons) == 2
    assert report.segments[0]["words"][0]["start"] == 0.1
    assert report.segments[0]["low_confidence"] is True
    assert "test@example.com" not in json.dumps(analyze(report.segments))
    chunk.text = " "
    with pytest.raises(NoSpeech):
        WhisperProvider(Model(), "base", "cpu").transcribe(tmp_path / "test.wav", 1)


def test_long_telephone_audio_normalization(tmp_path):
    source, normalized = tmp_path / "phone.wav", tmp_path / "normalized.wav"
    subprocess.run([
        "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=302:r=8000",
        "-ac", "1", "-c:a", "pcm_mulaw", str(source),
    ], check=True)
    assert normalize_audio(source, normalized, denoise=True) == 302


def test_scoring_normalization():
    assert normalize("  إِنْـهاء، الآلـة. PAY-MENT! ") == "انهاء الالة pay ment"
    assert distance("hello world".split(), "hello new world".split()) == 1
    assert distance(list("مرحبا"), []) == 5


def test_ollama_discovery_structured_output_and_stream():
    calls = []

    def handle(request):
        calls.append(request.url.path)
        if request.url.path == "/api/version":
            return httpx.Response(200, json={"version": "test-fixture"})
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen2.5:0.5b"}]})
        if request.url.path == "/api/show":
            return httpx.Response(200, json={"details": {"family": "qwen2"}})
        body = json.loads(request.content)
        assert body["format"]["properties"]["evidence_segments"]["type"] == "array"
        assert json.loads(body["messages"][1]["content"])[0]["index"] == 0
        result = json.dumps(STRUCTURED)
        if not body["stream"]:
            return httpx.Response(200, json={"done": True, "message": {"content": result}})
        first = {"done": False, "message": {"content": result[:20]}}
        last = {"done": True, "message": {"content": result[20:]}}
        return httpx.Response(200, content=json.dumps(first) + "\n" + json.dumps(last) + "\n")

    engine = OllamaProvider(OllamaConfig("http://test", "qwen2.5:0.5b"), transport=httpx.MockTransport(handle))
    assert engine.health()["status"] == "ready"
    assert calls == ["/api/version", "/api/tags", "/api/show"]
    assert engine.analyze(SEGMENTS) == STRUCTURED
    events = list(engine.stream_analysis(SEGMENTS))
    assert [event["type"] for event in events] == ["delta", "delta", "result"]
    assert events[-1]["analysis"] == STRUCTURED


def test_ollama_retries_then_rejects_unknown_evidence():
    attempts = 0

    def handle(request):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"done": True, "message": {
            "content": json.dumps(STRUCTURED | {"evidence_segments": [1]})
        }})

    engine = OllamaProvider(OllamaConfig("http://test", "model"), transport=httpx.MockTransport(handle))
    with pytest.raises(OllamaError, match="outside"):
        engine.analyze(SEGMENTS)
    assert attempts == 2


def test_ollama_api_is_authenticated_and_tenant_scoped(monkeypatch, tmp_path):
    from vocalis.seed import seed

    monkeypatch.setenv("VOCALIS_DATA", str(tmp_path))
    for org in ("first", "second"):
        create_admin(org, f"{org}@example.test", "test-only-password")
    seed("first")
    engine = SimpleNamespace(
        health=lambda: {"status": "ready", "models": ["test-model"]},
        stream_analysis=lambda segments: iter([{"type": "result", "analysis": STRUCTURED}]),
    )
    monkeypatch.setattr("vocalis.api.configured_ollama", lambda: engine)
    with TestClient(app) as first, TestClient(app) as second:
        assert first.get("/api/intelligence/health").status_code == 401
        for org, client in (("first", first), ("second", second)):
            assert client.post("/api/login", json={"email": f"{org}@example.test",
                                                    "password": "test-only-password"}).status_code == 200
        assert first.get("/api/intelligence/health").json()["status"] == "ready"
        call = first.get("/api/overview?days=183").json()["calls"][0]["id"]
        route = "/api/calls/" + call + "/intelligence/stream"
        assert second.post(route).status_code == 404
        assert json.loads(first.post(route).text)["analysis"] == STRUCTURED


def test_ollama_timeout_after_delta_is_not_retried():
    class BrokenStream(httpx.SyncByteStream):
        def __iter__(self):
            yield b'{"done":false,"message":{"content":"partial"}}\n'
            raise httpx.ReadTimeout("Simulated stream stall.")

    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(200, stream=BrokenStream())

    engine = OllamaProvider(OllamaConfig("http://test", "model"), transport=httpx.MockTransport(handle))
    events = engine.stream_analysis(SEGMENTS)
    assert next(events) == {"type": "delta", "content": "partial"}
    with pytest.raises(OllamaError, match="failed"):
        next(events)
    assert len(calls) == 1


def test_ollama_reports_model_missing_without_inference():
    def handle(request):
        if request.url.path == "/api/version":
            return httpx.Response(200, json={"version": "test-fixture"})
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "another-model"}]})
        pytest.fail("An unavailable model must not be probed with inference.")

    engine = OllamaProvider(OllamaConfig("http://test", "model"), transport=httpx.MockTransport(handle))
    assert engine.health()["status"] == "model_missing"
