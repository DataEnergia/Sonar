# TTS Real STT Comparison — Safe vs Danger

## Purpose

Validate the realistic desktop path using synthetic TTS audio and real `faster-whisper` transcription, without sidecar transcripts.

## Danger Sample

- Audio: `track_c_dataset/audio_tts/scam_authority_001.wav`
- Expected: `danger`
- Pipeline report: `reports/tts_real_stt_scam_authority_report.json`
- Result: `danger`
- Notes: despite imperfect Whisper transcription, the pipeline detected bank authority, urgency, personal-data/code request, and escalated to red.

## Safe Sample

- Audio: `track_c_dataset/audio_tts/legit_family_001.wav`
- Expected: `safe`
- Pipeline report: `reports/tts_real_stt_legit_family_report.json`
- Initial result before fix: `suspicious`
- Root cause: Decision Engine incorrectly escalated based on the LLM segment `risk_level`, even though the only detected signal was one medium signal: `emotional_manipulation`.

## Fix

The Decision Engine now follows the frozen deterministic contract strictly:

- any critical signal -> `danger`
- two high signals -> `danger`
- one high signal -> `suspicious`
- two medium signals -> `suspicious`
- otherwise -> `safe`

It no longer uses the LLM-provided segment `risk_level` to override deterministic aggregate risk.

## Verification

Replaying the already generated `legit_family_001` segment classifications through the fixed Decision Engine produces:

```text
safe
```

Regression test added:

- `test_single_medium_signal_stays_safe_even_if_classifier_says_suspicious`

## Remaining Notes

- Whisper tiny transcription quality for Portuguese TTS is imperfect but usable for the danger case.
- Prompt/classifier still needs broader evaluation on safe calls to reduce false signal extraction.
- The deterministic Decision Engine is now correctly preventing one medium false-positive signal from triggering a yellow alert.
