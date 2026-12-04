# Engineering decisions

- Use FastAPI and browser-native UI for a same-origin local deployment with one application port.
- Use SQLite WAL and tenant directories for a reproducible local implementation. PostgreSQL migrations and storage interfaces are future work.
- Use packaged PocketSphinx to verify local audio processing without a model download or credential. Track transcription errors and expose the recording for human verification.
- Use rule-based evidence extraction and human review to keep inferred sentiment, issue assignments, and resolution status visible as such.
- Keep the decision matrix driven by user-entered assumptions. Normalize weights over their sum and score every criterion with higher values preferred.
