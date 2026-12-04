# VOCALIS AI

Local contact-center operations software for synthetic data. The current release supports tenant-scoped WAV processing, offline English transcription, report review, issue aggregation, corrective-action progress, and operations exports.

## Docker Desktop

```powershell
.\setup.ps1
docker compose exec web python -m vocalis.admin "Demo" "demo@example.test"
.\seed-demo.ps1 -Organization "Demo"
```

The administrator command prompts for a password twice. Use a unique password of at least 12 characters. Open `http://localhost:3000` on the machine running Docker Desktop. Set `$env:VOCALIS_PORT=3001` before setup if port 3000 is occupied. The API shares the web origin under `/api` and the OpenAPI schema is available at `/openapi.json`.

The equivalent Compose command is `docker compose up --build -d --wait web worker`. Seed data is optional. The seed command inserts 1,000 clearly labeled synthetic transcript fixtures covering approximately six months into an existing organization. Rerunning it preserves existing rows and avoids duplicates. Use a separate synthetic organization for disposable datasets.

## Linux development

Use Python 3.12, GCC, FFmpeg with the flite filter for synthetic audio tests, and optionally Chromium and Playwright for browser tests.

```bash
scripts/install.sh
.venv/bin/python -m vocalis.admin Demo demo@example.test
.venv/bin/python -m vocalis.seed Demo
scripts/dev.sh
```

The development server binds to loopback on port 3000 by default. `VOCALIS_PORT` selects another port. `VOCALIS_DATA` selects a persistent data directory.

```bash
.venv/bin/python -m pytest -q --cov=vocalis
.venv/bin/python -m scripts.benchmark
scripts/browser-smoke.sh
```

For the browser smoke, install Chromium and run `.venv/bin/python -m pip install -r requirements-browser.txt`. `VOCALIS_CHROMIUM` and `VOCALIS_BROWSER_PORT` override the executable and port.

See [deployment](DEPLOYMENT_GUIDE.md), [coverage and evaluation](TEST_REPORT.md), [limitations](KNOWN_ISSUES.md), and the [delivery matrix](PROGRESS.md).
