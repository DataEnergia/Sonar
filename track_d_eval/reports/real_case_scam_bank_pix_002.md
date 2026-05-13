# Real-Case Desktop Run — `scam_bank_pix_002`

## Goal

Validate the current desktop app path on a realistic local audio file using real STT, the official target model, and the deterministic Decision Engine.

Path tested:

```text
TTS WAV -> faster-whisper tiny -> gemma4:e2b -> post-processing safeguards -> Decision Engine -> CallReport JSON
```

## Preflight

Command:

```powershell
python preflight.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --require-real-stt --output outputs\preflight_scam_bank_pix_002.json
```

Result:

- `ok=true`
- audio readable, duration `17.268s`
- prompt v3 loaded
- `faster-whisper` import OK
- Ollama reachable with `gemma4:e2b`

Artifact:

- `track_a_desktop/outputs/preflight_scam_bank_pix_002.json`

## First Full Run Finding

Command:

```powershell
python pipeline.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output outputs\scam_bank_pix_002_call_report.json --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --log-level INFO --no-transcript-fallback
```

Initial result:

- Final risk: `suspicious`
- Alert level: `yellow`
- Problem: STT transcribed "Pix" as `Mpix`, and the classifier did not emit `financial_request`.
- Impact: explicit Pix scam did not escalate to `danger`.

Artifact:

- `track_a_desktop/outputs/scam_bank_pix_002_call_report.json`

## Mitigation

Implemented a narrow post-processing safeguard:

- Treat `mpix` as a Pix-like STT variant.
- Add `financial_request` only when a financial term appears with a request marker such as `faca`, `faça`, `pagar`, `transfira`, `send`, or `buy`.
- Keep the existing suppression of unsupported `financial_request` when no financial lexical support exists.

Also fixed language repair so PT-BR user actions in English are repaired even if the reasoning is already Portuguese.

## Rerun Result

Command:

```powershell
python pipeline.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output outputs\scam_bank_pix_002_call_report_after_fix.json --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --log-level INFO --no-transcript-fallback
```

Result:

- Final risk: `danger`
- Alert level: `red`
- Top signals: `urgency_pressure`, `authority_claim`, `financial_request`
- `should_play_audio_alert=true`

Artifact:

- `track_a_desktop/outputs/scam_bank_pix_002_call_report_after_fix.json`
- `track_a_desktop/outputs/scam_bank_pix_002_call_report_after_fix.md`

The Markdown report is generated with:

```powershell
python render_report.py --report outputs\scam_bank_pix_002_call_report_after_fix.json --output outputs\scam_bank_pix_002_call_report_after_fix.md
```

## Methodological Note

This is an operational real-path validation on synthetic TTS audio, not a benchmark claim. It does confirm that the current desktop app can process a local audio file with real STT and produce a red-alert `CallReport` for an explicit Pix scam pattern.
