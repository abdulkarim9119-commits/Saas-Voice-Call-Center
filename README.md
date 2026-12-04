# VOCALIS AI

Local contact-center operations software for synthetic data. The current release supports tenant-scoped WAV processing, offline multilingual transcription infrastructure, report review, issue aggregation, corrective-action progress, and operations exports.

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

## V0.2 speech recognition

Faster-Whisper is the default speech engine. Provision the selected multilingual model before submitting real jobs. The worker loads weights locally and reports unavailable weights as a failed, retryable processing job.

```bash
.venv/bin/python -m vocalis.transcription inspect
HF_HUB_DISABLE_XET=1 .venv/bin/python -m vocalis.transcription fetch --model base
```

Use `VOCALIS_STT_MODEL=base` to pin the choice across machines. Other choices are `auto`, `tiny`, `small`, `medium`, `large-v3` and `large-v3-turbo`. The fetch command requires the explicit `--allow-large` flag for the three largest models. A trusted pre-provisioned CTranslate2 model directory can be configured with `VOCALIS_STT_MODEL_PATH`. Docker uses `/data/models/whisper` in the shared volume for downloaded weights.

WAV intake supports multiple files and recordings up to 128 MiB and one hour per file. FFmpeg normalizes to 16 kHz mono, and Whisper uses VAD, segment-level language detection for multilingual decoding, and word timestamps. Set `VOCALIS_STT_DENOISE=1` for optional high-pass filtering and spectral denoising. `VOCALIS_STT_DEVICE=auto` selects CPU INT8 or CUDA with INT8/float16 when available. A GPU container requires NVIDIA device access and compatible CUDA/cuDNN libraries. CPU testing used four CPU threads without a GPU. `VOCALIS_STT_BATCH_SIZE` allows 1–16 segments per inference batch. CPU defaults to 1 and CUDA to 4.

Set `VOCALIS_STT_FALLBACK=pocketsphinx` to explicitly permit experimental English recognition when Whisper cannot load. Reports identify the actual provider and flag fallback transcripts for review. See [evaluation methodology and results](evaluation/README.md).

## V0.2 Ollama intelligence

Run Ollama on a trusted machine accessible to the worker and load a chat model that supports structured outputs. Set both `VOCALIS_OLLAMA_URL` and `VOCALIS_OLLAMA_MODEL` for web and worker. Docker users must choose an endpoint reachable from inside the containers. A local process uses URLs such as `http://127.0.0.1:11434` when Ollama runs on the same host. `VOCALIS_OLLAMA_TIMEOUT` defaults to 90 seconds and `VOCALIS_OLLAMA_RETRIES` to one retry before a stream starts.

Signed-in operators can inspect version, installed models, and configured model readiness at `GET /api/intelligence/health`. The worker sends bounded, redacted transcript excerpts to the configured endpoint and stores a schema-validated supplemental analysis. The authorized `POST /api/calls/{id}/intelligence/stream` returns NDJSON deltas and a validated terminal result. Its streamed preview is separate from the stored worker analysis. Enable worker enrichment only for a trusted endpoint approved for the recordings it will receive.

## Repository handoff

The source tree includes the [implementation matrix](IMPLEMENTATION_MATRIX.md) and all 30 synthetic recordings with their reference transcripts and SHA-256 manifest in `evaluation/audio/`. The repository can be cloned with Git for Windows after GitHub authentication. With a transfer bundle, run `git clone -b work .\VOCALIS-AI.bundle VOCALIS-AI` in PowerShell. A bundle clone initially points its origin at the bundle. Set origin to your private GitHub repository before publishing.

SQLite tables are initialized by `vocalis/store.py`. The dependency, deployment, and data-retention requirements for unfinished functionality are tracked in the implementation matrix.
