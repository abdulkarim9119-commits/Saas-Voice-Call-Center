# Security verification

Verified session-based authentication, access denial after logout, tenant-scoped call and audio access, tenant-scoped exports, tenant-scoped report correction and action changes, WAV header rejection, and required upload authorization.

Passwords use scrypt with distinct salts. Sessions are opaque cookie tokens whose digests are persisted. The UI uses DOM text setters for untrusted transcript and report data. Reports are served as attachments and escape formula-like spreadsheet values. Audio is served only after tenant authorization. The local deployment uses a loopback binding.

Before processing real customer data, implement TLS, MFA, RBAC and department scopes, gateway request-size and rate limits, a full consent ledger, retention and deletion, encrypted storage and backups, upload isolation, detailed access monitoring, and independent security and regulatory review. The simple redaction rules miss sensitive data in both transcripts and audio.
