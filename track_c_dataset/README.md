# Track C — Synthetic Audio Dataset

Status: minimal local dataset scaffold.

The final Track C target is 75 TTS-generated audio files. The current mini dataset is a deterministic smoke-test set for Track A and Track D: it creates 16 kHz mono WAV placeholders plus sidecar transcript files consumed by `track_a_desktop/stt_module.py`.

## Generate Mini Dataset

```powershell
python generate_minimal_dataset.py --scenarios scenarios --output audio_dataset --ground-truth ground_truth.json
```

## Generate Offline TTS Audio

```powershell
python tts_generator.py --scenario scenarios\scam_authority_001.yaml --output audio_tts
python quality_check.py --dataset audio_tts --output quality_report.json
```

This uses `pyttsx3` with local Windows SAPI voices. It is offline and cloud-free, but voice quality depends on the voices installed in Windows.

Batch mini dataset:

```powershell
python tts_generator.py --batch scenarios --output audio_tts
python quality_check.py --dataset audio_tts --output quality_report_tts.json
python build_ground_truth.py --scenarios scenarios --audio audio_tts --output ground_truth_tts.json
```

Current `audio_tts/` status:

- 15 / 15 WAV files valid
- 8 legitimate / 7 scam
- 11 PT-BR / 4 EN-US
- risk labels: 6 safe / 2 suspicious / 7 danger
- 16 kHz
- mono
- 16-bit PCM
- `ground_truth_tts.json` generated

Outputs:

- `audio_dataset/*.wav`: local 16 kHz mono WAV placeholders
- `audio_dataset/*.txt`: transcript sidecars for deterministic STT fallback
- `ground_truth.json`: reproducible labels and holdout split

## Current Scope

- 6 original scenarios
- 3 scam / 3 legitimate
- PT-BR and EN-US coverage
- danger, suspicious, and safe final labels

## Next Step

Expand scenario coverage from 6 to 25, then to 75 scenarios per `agents/TRACK_C_DATASET.md`.
