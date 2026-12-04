import io
import subprocess

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from vocalis.analysis import TAXONOMY, analyze, rank_solutions, redact, root_cause
from vocalis.api import app
from vocalis.seed import seed
from vocalis.store import create_admin, db
from vocalis.worker import run_one


@pytest.fixture
def accounts(monkeypatch, tmp_path):
    monkeypatch.setenv("VOCALIS_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("VOCALIS_STT_PROVIDER", "pocketsphinx")
    monkeypatch.delenv("VOCALIS_OLLAMA_URL", raising=False)
    monkeypatch.delenv("VOCALIS_OLLAMA_MODEL", raising=False)
    for name in ("first", "second"):
        create_admin(name, f"{name}@example.test", "test-only-password")
    with TestClient(app) as first, TestClient(app) as second:
        for client, name in ((first, "first"), (second, "second")):
            assert client.post("/api/login", json={
                "email": f"{name}@example.test", "password": "test-only-password",
            }).status_code == 200
        yield first, second


def test_authorization_and_audio_workflow(accounts, tmp_path):
    first, second = accounts
    wav = tmp_path / "call.wav"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
        "-i", "flite=text=the customer asked for a refund because the payment was late",
        str(wav),
    ], check=True)
    audio = {"audio": ("synthetic-call.wav", wav.read_bytes(), "audio/wav")}
    assert first.post("/api/calls", files=audio).status_code == 422
    uploaded = first.post("/api/calls", files=audio, data={"authorized": "true"})
    assert uploaded.status_code == 202
    call = uploaded.json()["id"]
    assert first.post("/api/calls", files=audio, data={"authorized": "true"}).json()["duplicate"]
    assert second.get(f"/api/calls/{call}").status_code == 404
    assert second.get(f"/api/calls/{call}/audio").status_code == 404
    assert second.post(f"/api/calls/{call}/retry").status_code == 404
    assert run_one()
    assert not run_one()
    detail = first.get(f"/api/calls/{call}").json()
    assert detail["status"] == "Human Review Required"
    assert detail["duration"] > 0
    assert detail["report"]["segments"][0]["text"]
    assert all(entry["status"] == "Completed" for entry in detail["executions"])
    assert first.get(f"/api/calls/{call}/audio").content == wav.read_bytes()
    assert first.get("/api/overview").json()["totals"]["processed"] == 1
    assert second.get("/api/overview").json()["totals"]["total"] == 0
    assert first.get("/api/reports/pdf").content.startswith(b"%PDF")
    workbook = load_workbook(io.BytesIO(first.get("/api/reports/xlsx").content))
    assert workbook.active["A2"].value == "synthetic-call.wav"
    assert b"synthetic-call.wav" in first.get("/api/reports/csv").content
    assert b"synthetic-call.wav" not in second.get("/api/reports/csv").content
    review = {"category": "Refunds", "note": "Verified against the synthetic reference phrase."}
    assert second.post(f"/api/calls/{call}/review", json=review).status_code == 404
    assert first.post(f"/api/calls/{call}/review", json=review).status_code == 201
    checked = first.get(f"/api/calls/{call}").json()
    assert checked["status"] == "Completed"
    assert checked["revisions"][0]["category"] == "Refunds"
    assert checked["report"] == detail["report"]
    assert first.get("/api/overview").json()["issues"][0]["category"] == "Refunds"
    with TestClient(app) as reopened:
        reopened.cookies.update(first.cookies)
        assert reopened.get(f"/api/calls/{call}").json()["report"] == detail["report"]


def test_corrupt_audio_and_retry(accounts):
    first, _ = accounts
    def upload(content):
        return first.post("/api/calls", data={"authorized": "true"},
                          files={"audio": ("broken.wav", content, "audio/wav")})

    assert upload(b"invalid").status_code == 415
    call = upload(b"RIFF0000WAVE").json()["id"]
    assert run_one()
    assert first.get(f"/api/calls/{call}").json()["status"] == "Failed"
    assert first.post(f"/api/calls/{call}/retry").status_code == 200
    assert first.post(f"/api/calls/{call}/retry").status_code == 409


def test_actions_and_authentication(accounts):
    first, second = accounts
    assert first.post("/api/login", json={"email": "first@example.test", "password": "wrong"}).status_code == 401
    response = first.post("/api/actions", json={
        "issue": "Refunds", "description": "Measure processing time", "owner": "Finance", "due": "2020-01-01",
    })
    assert response.status_code == 201
    action = response.json()["id"]
    assert first.get("/api/actions").json()[0]["overdue"] == 1
    assert second.patch(f"/api/actions/{action}", json={"progress": 100}).status_code == 404
    assert first.patch(f"/api/actions/{action}", json={"progress": 120}).status_code == 422
    assert first.patch(f"/api/actions/{action}", json={"progress": 100}).status_code == 200
    assert first.get("/api/actions").json()[0]["overdue"] == 0
    assert second.get("/api/actions").json() == []
    assert first.post("/api/logout").status_code == 200
    assert first.get("/api/me").status_code == 401


def test_seed_is_idempotent(accounts):
    first, second = accounts
    seed("first")
    seed("first")
    assert first.get("/api/overview?days=183").json()["totals"]["total"] == 1000
    assert second.get("/api/overview?days=183").json()["totals"]["total"] == 0
    with db() as connection:
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_rules_and_evidence():
    report = analyze([{"text": "I am upset about my refund. Email a@example.test.", "start": 0, "end": 3}])
    assert report["category"] == "Refunds"
    assert report["issue_evidence"] == [{"category": "Refunds", "segment": 0}]
    assert report["sentiment"] == [{"label": "Negative expression", "segment": 0}]
    assert "a@example.test" not in report["segments"][0]["text"]
    assert redact("password is banana and 1234-5678") == "password [redacted] and [redacted]"
    assert analyze([{"text": "happy to help"}])["category"] == "Unclassified"
    assert root_cause("Refunds", 1) == []
    assert root_cause("Unknown", 3) == []
    for category in TAXONOMY:
        assert all(item["status"] == "Proposed" for item in root_cause(category, 2))
    criteria = ["impact", "risk_reduction", "feasibility", "cost_efficiency", "speed", "sustainability", "alignment"]
    assert rank_solutions({"low": dict.fromkeys(criteria, 0.2), "high": dict.fromkeys(criteria, 0.8)}) == [
        {"description": "high", "score": 0.8}, {"description": "low", "score": 0.2},
    ]


def test_backup_restore(accounts, tmp_path):
    from vocalis.backup import backup, restore
    from vocalis.store import root

    archive = tmp_path / "backup.tar.gz"
    backup(root(), archive)
    destination = tmp_path / "restored"
    destination.mkdir()
    restore(destination, archive)
    assert (destination / "vocalis.sqlite3").is_file()
    with pytest.raises(ValueError, match="empty"):
        restore(destination, archive)


def test_solution_comparison_uses_user_weights(accounts):
    from vocalis.analysis import SOLUTION_WEIGHTS

    first, _ = accounts
    alternatives = [
        {"description": "Reduce wait time", "scores": dict.fromkeys(SOLUTION_WEIGHTS, 0.4)},
        {"description": "Improve instructions", "scores": dict.fromkeys(SOLUTION_WEIGHTS, 0.2) | {"speed": 0.9}},
    ]
    defaults = first.post("/api/solutions/compare", json={"alternatives": alternatives})
    assert defaults.json()["ranked"][0]["description"] == "Reduce wait time"
    fast = first.post("/api/solutions/compare", json={
        "alternatives": alternatives, "weights": dict.fromkeys(SOLUTION_WEIGHTS, 0) | {"speed": 0.8},
    })
    assert fast.json()["ranked"][0] == {"description": "Improve instructions", "score": 0.9}
