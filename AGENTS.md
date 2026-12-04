# VOCALIS AI

Run Python and tests from the checkout root. Use synthetic data by default. Keep raw recordings local and tenant-scoped. Update PROGRESS.md and TEST_REPORT.md with observed results.

Run `.venv/bin/python -m pytest -q --cov=vocalis` from the checkout root. Keep provider settings in the local environment. The audio fixtures under `evaluation/audio/` are synthetic and are the only WAV files intended for Git. Keep private databases, recordings, models, credentials, and backups outside tracked paths. Update IMPLEMENTATION_MATRIX.md when a feature changes verification status. Maintain existing Git ancestry and check the target branch before publishing.
