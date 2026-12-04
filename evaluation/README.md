# Synthetic transcription evaluation

The corpus covers 30 synthetic calls. Twelve are Arabic, twelve English and six mixed. There are clean recordings, 8 kHz G.711 μ-law telephone simulation and deterministic pink background noise. Arabic cases use Modern Standard Arabic, Saudi and Gulf wording. The eSpeak Arabic voice has synthetic pronunciation. The corpus does not measure natural Saudi or Gulf pronunciation, dialect coverage in a real contact center, speaker overlap, or every background condition.

References come from [cases.json](cases.json). The generator records SHA-256 values next to the verbatim references. To regenerate with FFmpeg and eSpeak NG 1.51:

```bash
.venv/bin/python -m scripts.evaluate_transcription generate /tmp/vocalis-evaluation
.venv/bin/python -m scripts.evaluate_transcription score /tmp/vocalis-evaluation --output /tmp/whisper-results.json
VOCALIS_STT_PROVIDER=pocketsphinx .venv/bin/python -m scripts.evaluate_transcription score /tmp/vocalis-evaluation --output /tmp/baseline-results.json
```

In environments without eSpeak NG, build the supplied [TTS image](Dockerfile.tts):

```bash
docker build -f evaluation/Dockerfile.tts -t vocalis-eval-tts evaluation
.venv/bin/python -m scripts.evaluate_transcription generate /tmp/vocalis-evaluation \
  --tts 'docker run --rm -i vocalis-eval-tts'
```
 The score command exercises the same FFmpeg normalization as the worker. Baseline and Faster-Whisper accuracy runs should use the same corpus and denoising settings.

## Scoring

Apply Unicode NFKC and case folding. Remove Arabic diacritics and tatweel. Map alef variants to bare alef and alef maqsura to ya. Other letters, dialect forms, digits and units remain distinct. Convert punctuation and symbols to spaces and collapse whitespace. WER uses whitespace-delimited tokens. CER counts Unicode letters and numbers after removing spaces. Report micro-averages using total edits divided by total reference units. Insertions can push rates above 100%. A failed case receives an empty hypothesis and is marked failed. An unavailable engine marks the evaluation blocked rather than establishing its accuracy.

## Recorded runs

| Engine and subset | Samples | WER | CER |
| --- | ---: | ---: | ---: |
| Experimental PocketSphinx, English | 12 | 96.76% | 69.05% |
| Experimental PocketSphinx, Arabic | 12 | 155.24% | 107.03% |
| Experimental PocketSphinx, mixed | 6 | 109.64% | 79.73% |
| Experimental PocketSphinx, English clean | 6 | 93.62% | 66.20% |
| Experimental PocketSphinx, Arabic clean | 6 | 151.39% | 101.30% |

All 30 Faster-Whisper attempts were recorded as blocked before inference because the model weights were unavailable. The 403 came from the model download proxy. Consequently, there is no measured Faster-Whisper WER/CER and no result for the clean-audio WER goal below 20%.

See the per-sample [PocketSphinx results](pocketsphinx-baseline.json) and [blocked Faster-Whisper attempt](faster-whisper-attempt.json).
