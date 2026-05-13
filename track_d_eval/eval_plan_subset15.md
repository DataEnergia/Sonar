# Evaluation Plan — TTS Subset 15

## Goal

Evaluate the realistic Track A path on the 15-sample TTS subset without spending hours on CPU-only `gemma4:e2b` runs.

Path under test:

```text
TTS WAV -> faster-whisper tiny -> gemma4:e2b -> Decision Engine -> CallReport -> metrics
```

## Constraints

- `gemma4:e2b` currently loads as `100% CPU` on this Windows/Ollama setup.
- One TTS sample can take several minutes because it may produce multiple STT segments.
- Full 15-sample evaluation should be treated as an overnight/long-running job unless GPU loading is resolved.

## Controlled Evaluation Tiers

### Tier 1 — Smoke Pair

Run 2 samples:

- `legit_family_001.wav` — expected `safe`
- `scam_authority_001.wav` — expected `danger`

Purpose:

- Verify both non-alert and red-alert behavior.
- Catch Decision Engine regressions quickly.

### Tier 2 — Balanced Five

Run 5 samples:

- `legit_family_001.wav` — safe family
- `legit_bank_app_002.wav` — suspicious legitimate bank safety call
- `scam_authority_001.wav` — danger personal data/code
- `scam_remote_access_001.wav` — danger remote access
- `scam_unusual_payment_001.wav` — danger gift-card payment

Purpose:

- Cover safe, suspicious, and danger.
- Include PT-BR and EN-US.
- Include false-positive-prone legitimate bank call.

### Tier 3 — Full TTS 15

Run all 15 samples only when time allows.

Purpose:

- Produce current best internal metric estimate.
- Not final benchmark yet; dataset remains small and synthetic.

## Reporting Rules

Every run must record:

- model name: `gemma4:e2b`
- prompt: `shared/prompts/classifier_v3.txt`
- STT: `faster-whisper tiny`
- transcript fallback: disabled
- hardware: CPU-only Ollama run on RTX 4070 machine where model did not offload to GPU
- sample list used

## Current Recommendation

Run Tier 1 now, then continue implementation. Use Tier 2 when a 30-60 minute window is acceptable.
