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

The built-in offline recognizer is PocketSphinx with its packaged English model. FFmpeg normalizes input to mono 16 kHz PCM. Analysis uses deterministic transcript rules and explicitly requests human review. There are no external provider bindings or external audio transfers. Planned local and cloud provider integrations, model-specific evaluation, and credential handling are tracked in KNOWN_ISSUES.md.
