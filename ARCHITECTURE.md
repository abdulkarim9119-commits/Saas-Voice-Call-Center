# Architecture

The local application uses FastAPI, a same-origin responsive web UI, SQLite in WAL mode, and tenant-scoped audio files. A separate worker claims queued calls atomically and completes FFmpeg normalization, offline speech recognition, and deterministic evidence extraction. Sessions are stored as token digests. The application serves audio only through an authorized endpoint.

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : contains
    USERS ||--o{ SESSIONS : owns
    ORGANIZATIONS ||--o{ CALLS : owns
    CALLS ||--o{ EXECUTIONS : records
    CALLS ||--o{ REVIEW_REVISIONS : preserves
    ORGANIZATIONS ||--o{ ACTIONS : owns
    ORGANIZATIONS ||--o{ AUDIT : owns
```

The overview displays bounded trends and categories from one snapshot. Pending processing triggers a periodic refresh while the tab is visible. A refresh failure retains the last successful dashboard. Tables provide the same call evidence on desktop and mobile.

## Speech and call intelligence

The worker normalizes tenant audio into 16 kHz mono PCM and calls the selected speech provider. Faster-Whisper reads a provisioned model from local storage and supplies language detection and confidence metadata. The expressly enabled experimental provider supports English audio while model weights are unavailable.

Deterministic analysis keeps report and dashboard behavior consistent. Configured Ollama enrichment receives bounded, redacted transcript segments and adds a validated analysis with evidence indexes. The tenant-scoped streaming endpoint emits incremental NDJSON and a final validated result. If enrichment fails, the worker retains the transcript and rule-based report.
