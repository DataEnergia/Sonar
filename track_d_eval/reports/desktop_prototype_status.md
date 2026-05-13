# Desktop Prototype Status

## Current Scope

The desktop prototype is the current primary working deliverable while Android remains deferred to the final phase.

Implemented flow:

```text
local WAV -> preflight -> faster-whisper -> gemma4:e2b via Ollama -> Decision Engine -> CallReport JSON -> Markdown report
```

Manual test UI flow:

```text
browser upload -> inputs/user_recordings -> demo_run -> outputs/user_tests -> feedback/user_feedback.jsonl
```

## Operational Command

```powershell
cd track_a_desktop
python demo_run.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output-dir outputs\demo\scam_bank_pix_002 --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt
```

## Latest Demo Run

Result from the one-command desktop demo:

- Status: `ok=true`
- Final risk: `danger`
- Alert level: `red`
- Top signals: `urgency_pressure`, `authority_claim`, `financial_request`
- `should_play_audio_alert=true`
- Elapsed wall-clock time on current CPU-only Ollama environment: `700.722s`

Artifacts:

- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_preflight.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.md`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_demo_summary.json`

## What This Proves

- The local desktop app path can validate readiness before a long run.
- The pipeline can process a local audio file with real STT.
- The target model `gemma4:e2b` can classify segments locally through Ollama.
- The deterministic Decision Engine can aggregate signals to `danger/red`.
- The result is available as both canonical JSON and human-readable Markdown.
- A local browser UI can collect user audio inputs, display phone-like results, and save human feedback for future evaluation.

## What This Does Not Prove Yet

- Android real-time performance.
- Robust benchmark performance.
- Low false-positive rate on a broad legitimate-call set.
- Human audio robustness beyond synthetic TTS.
- GPU acceleration for `gemma4:e2b` in this environment.

## Next Desktop Closure Items

1. Rerun `tts_smoke_pair` after the financial request mitigation.
2. Run `tts_balanced_five` if CPU time allows.
3. Produce a preliminary `final_evaluation.md` with honest limitations.
4. Prepare demo video script around the desktop fallback.
