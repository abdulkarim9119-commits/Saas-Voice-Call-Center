# Initial validation

- Python integration suite: 7 passed. Line coverage was 88% overall and 100% for `vocalis.analysis`. The fresh virtual environment reported one Starlette dependency deprecation warning.
- Browser smoke passed on the host and inside Docker: login, WAV upload, local transcription, transcript rendering, human review, Excel download, action creation, solution ranking, and a 390 px RTL viewport. Restart tests confirmed data persistence on the host and in the Docker volume.
- One labeled English synthesized recording, 3.55 seconds long, took 1.03 seconds from claim to report. The recognizer made 9 word errors in an 11-word reference (~82% WER). This fails a practical accuracy gate and reflects one sample only.
- With 1,000 synthetic rows and one client, 25 sequential requests to the 183-day overview averaged 3.82 ms in the in-process test client. This is a local development measurement.
- Labeled corpus evaluation, speaker diarization, sentiment and classification metrics, citation accuracy, load testing, power-loss recovery, and external model evaluation are pending.
