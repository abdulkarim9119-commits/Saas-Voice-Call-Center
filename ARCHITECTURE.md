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
