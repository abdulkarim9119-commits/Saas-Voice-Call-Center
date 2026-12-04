# Implementation matrix

| Area | Status | Evidence or remaining work |
| --- | --- | --- |
| Tenant-scoped sign-in, sessions, dashboards, review history, action tracking, CSV/XLSX/PDF | Verified in local development | Integration tests and prior Docker browser and restart checks |
| Audio intake, batching, normalization and background job processing | Verified in local development | Tenant-scoped WAV handling, failure and retry checks, 302-second telephone input normalization |
| SQLite schema and persistence | Verified in local development | Current table initialization is in `vocalis/store.py`; original volume upgrade verified. Versioned migrations, PostgreSQL, Alembic and RLS are pending. |
| Experimental English transcription | Verified as experimental | PocketSphinx was exercised end to end; English WER was 96.76% on the synthetic corpus. |
| Faster-Whisper | Implemented, inference blocked in the tested environment | Model download received proxy HTTP 403. Arabic, English and mixed-language accuracy, GPU operation, natural dialect performance and the clean-audio WER goal need verification. Speaker diarization is pending. |
| Ollama | Implemented, live inference pending | Automated HTTP contract tests cover health, structured output, streaming and retries. A reachable Ollama endpoint with a compatible model is required. |
| Synthetic evaluation | Verified | 30 WAVs, references, checksums and per-sample reports. Synthetic audio does not establish performance on real calls. |
| Full agent orchestration, intent/QA/compliance, RCA, KPI and forecasting | Partial or pending | Deterministic rules and basic category and ranking workflows exist. Evidence-backed RCA, approved policy evaluation, configurable KPIs and statistical evaluation remain open. |
| CAPA approvals and effectiveness | Partial | Ownership, deadlines and progress exist. Approvals, baselines and verified effectiveness remain open. |
| RAG, executive consultant, live assist, CRM, telephony, billing | Pending | Requires additional implementation and approved integrations. |
| Enterprise infrastructure and governance | Pending | Redis job leases, S3 storage, retention/deletion, MFA, fine-grained RBAC, regulatory review and load testing. |
| Windows PowerShell deployment | Scripts available; execution pending | Docker and Linux were verified. A Windows Docker Desktop run is still needed. |
| Report localization and additional formats | Pending | Arabic PDF, PowerPoint and remaining report templates. |

See [KNOWN_ISSUES.md](KNOWN_ISSUES.md), [SECURITY_REPORT.md](SECURITY_REPORT.md), and [TEST_REPORT.md](TEST_REPORT.md).
