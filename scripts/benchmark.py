import os
import subprocess
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient
from vocalis.api import app
from vocalis.seed import seed
from vocalis.store import create_admin
from vocalis.worker import run_one

reference = "the customer asked for a refund because the payment was late"
with tempfile.TemporaryDirectory() as folder:
    os.environ["VOCALIS_DATA"] = folder
    audio = Path(folder) / "synthetic.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"flite=text={reference}", str(audio)], check=True)
    create_admin("Benchmark", "bench@example.test", "benchmark-only-password")
    seed("Benchmark")
    with TestClient(app) as client:
        client.post("/api/login", json={"email": "bench@example.test", "password": "benchmark-only-password"}).raise_for_status()
        start = time.perf_counter()
        for _ in range(25):
            client.get("/api/overview?days=183").raise_for_status()
        print(f"Overview for 1,000 seeded calls, 25 sequential requests: mean {(time.perf_counter() - start) * 40:.2f} ms")
        call = client.post("/api/calls", data={"authorized": "true"}, files={"audio": (audio.name, audio.read_bytes())}).json()
        start = time.perf_counter()
        assert run_one()
        elapsed = time.perf_counter() - start
        report = client.get(f"/api/calls/{call['id']}").json()
        if not report["report"]:
            raise RuntimeError(report["error"])
        print(report["report"]["transcription"])
        recognized = " ".join(segment["text"] for segment in report["report"]["segments"])
        previous = list(range(len(recognized.split()) + 1))
        for i, word in enumerate(reference.split(), start=1):
            current = [i]
            for j, predicted in enumerate(recognized.split(), start=1):
                current.append(min(current[-1] + 1, previous[j] + 1, previous[j-1] + (word != predicted)))
            previous = current
        print(f"Audio duration {report['duration']:.2f} s, processing {elapsed:.2f} s, WER {previous[-1]}/{len(reference.split())}")
        print(f"Recognized: {recognized}")
