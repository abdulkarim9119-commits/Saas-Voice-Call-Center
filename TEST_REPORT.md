# Initial validation

- Python integration suite: 7 passed. Line coverage was 88% overall and 100% for `vocalis.analysis`. The fresh virtual environment reported one Starlette dependency deprecation warning.
- Browser smoke passed on the host and inside Docker: login, WAV upload, local transcription, transcript rendering, human review, Excel download, action creation, solution ranking, and a 390 px RTL viewport. Restart tests confirmed data persistence on the host and in the Docker volume.
- One labeled English synthesized recording, 3.55 seconds long, took 1.03 seconds from claim to report. The recognizer made 9 word errors in an 11-word reference (~82% WER). This fails a practical accuracy gate and reflects one sample only.
- With 1,000 synthetic rows and one client, 25 sequential requests to the 183-day overview averaged 3.82 ms in the in-process test client. This is a local development measurement.
- Labeled corpus evaluation, speaker diarization, sentiment and classification metrics, citation accuracy, load testing, power-loss recovery, and external model evaluation are pending.

## V0.2 validation

- 16 automated tests passed with 85% Python line coverage. Coverage was 100% for deterministic analysis, 87% for the Ollama client, and 76% for transcription infrastructure. Faster-Whisper conversion and Ollama HTTP behavior use test doubles in automated tests; those checks do not measure model inference.
- The 30-file synthetic corpus was generated and scored with experimental PocketSphinx. English WER/CER were 96.76%/69.05%, Arabic 155.24%/107.03%, and mixed 109.64%/79.73%. English clean WER was 93.62% and Arabic clean WER was 151.39%. Arabic and mixed text exceed the capabilities of the English recognizer. See the [per-sample reports](evaluation/README.md).
- The authorized Faster-Whisper base download received HTTP 403 from the environment proxy. All 30 attempted cases were recorded as blocked before model inference. This yields no measured Faster-Whisper WER or CER. The clean-audio WER target remains unverified.
- Four effective CPU threads, 32 GiB memory ceiling, approximately 48 GiB free disk, and zero detected CUDA devices selected the base model. CPU normalization handled a 302-second 8 kHz μ-law file with optional denoising.
- No live Ollama service or model was available. The test transport verified discovery, model health, structured outputs, streaming, retries, timeout after a partial response, and tenant isolation on the streaming endpoint.
- The v0.2 Docker browser test passed login, real fallback audio recognition, mixed-result batch upload, human review, Excel export, action creation, ranking, RTL layout, and restart persistence.
- A separate upgrade fixture was written using the original Docker image. The new image reopened the same SQLite volume and session, returned the original WAV and report without changes, preserved the review revision and corrective-action progress, and exported the existing call in CSV.
