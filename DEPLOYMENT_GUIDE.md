# Deployment guide

The web application and worker share a local volume named `vocalis_data`. The worker processes one call at a time. SQLite is initialized on startup. The HTTP health check probes the database. Use `docker compose ps` and `docker compose logs --tail 100 web worker` to inspect both processes.

## Lifecycle and backups

Use `start.ps1`, `stop.ps1`, `restart.ps1`, `status.ps1`, `test.ps1` and `logs.ps1` from PowerShell. `backup.ps1 -Directory <existing-directory>` requires stopped services and an output directory writable by container UID 10001. Preserve the archive in restricted storage. It includes call audio and database contents. `restore.ps1 -Directory <existing-directory>` accepts an archive only with an empty target data volume. To restore to an independent Compose project, set `COMPOSE_PROJECT_NAME` to a new name, run the restore, then start it on a free port. The Python backup and restore were exercised locally. PowerShell execution requires Windows or an installed PowerShell runtime.

In the managed Codex Docker environment, the package proxy requires its CA bundle. Package installation can use the combined trust bundle as an ephemeral BuildKit secret.

```bash
docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt --target runtime -t vocalis-local .
VOCALIS_PORT=3042 docker compose up --no-build -d --wait web worker
```

## AI providers

Faster-Whisper is the default recognizer. Compose mounts the existing application volume both for call persistence and for offline model weights. To provision the base model within that volume:

```bash
docker compose run --rm --no-deps -e HF_HUB_DISABLE_XET=1 \
  worker python -m vocalis.transcription fetch --model base
```

A managed network may require allowing Hugging Face and its model file transfer host. Models of 1,000 MiB or more are deliberately excluded from automatic selection and require an explicit fetch flag. In the managed CPU deployment, use `VOCALIS_STT_FALLBACK=pocketsphinx` only if experimental English inference is acceptable while the cache is being provisioned. The deployment stays on the original application data volume.

Set the Ollama URL and model in the web and worker environment. With a populated local server, check the authenticated health endpoint and submit a synthetic call. A model outage leaves the base transcript and deterministic report available. See [configuration](README.md#v02-ollama-intelligence) and [evaluation](evaluation/README.md).
