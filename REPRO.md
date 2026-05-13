# Reproduction Guide

This guide reproduces the current Senti desktop prototype evidence. It focuses on the local, auditable fallback path used for the current demo and evaluation artifacts.

## Environment

Required local services and tools:

- Windows 11 with PowerShell.
- Python environment with the project dependencies installed.
- Ollama running locally on `127.0.0.1:11434`.
- Official target model available in Ollama: `gemma4:e2b`.
- `faster-whisper` available in the Python environment.

Install the desktop package from the repository root:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
pip install -e .[dev]
```

Verify Ollama has the official model:

```powershell
ollama list
```

## Fast Local Checks

These checks do not run a long LLM inference.

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
pytest
```

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_d_eval"
pytest
```

Run preflight before spending CPU time on inference:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python preflight.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --require-real-stt --output outputs\preflight_scam_bank_pix_002.json
```

Expected result: the preflight JSON should contain `"ok": true` if the audio, prompt, STT dependency, Ollama server, and model are available.

## One-Command Demo

This is the main desktop prototype reproduction path. It runs real STT, local Gemma inference through Ollama, deterministic risk aggregation, and report rendering.

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python demo_run.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output-dir outputs\demo\scam_bank_pix_002 --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt
```

Expected current demo outcome:

- `ok=true`
- final risk: `danger`
- alert level: `red`
- top signals include `urgency_pressure`, `authority_claim`, and `financial_request`
- `should_play_audio_alert=true`

Current known runtime in this environment: around 10-12 minutes for the demo sample because `gemma4:e2b` is running CPU-only through Ollama.

Generated artifacts:

- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_preflight.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.md`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_demo_summary.json`

## Manual Local UI

Start the local phone-like browser UI:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python ui_local\app.py --host 127.0.0.1 --port 8765
```

Open:

```text
http://127.0.0.1:8765
```

Recommended settings:

- Audio: short WAV or MP3 recording.
- Language: `pt-BR` for Portuguese tests.
- Whisper: `tiny` for the current CPU-bound prototype.
- Model: `gemma4:e2b`.
- Sidecar transcript fallback: disabled for real-audio validation.

The UI saves local artifacts only:

- uploaded audio: `track_a_desktop/inputs/user_recordings/`
- analysis outputs: `track_a_desktop/outputs/user_tests/<recording_id>/`
- human feedback: `track_a_desktop/feedback/user_feedback.jsonl`

## Evaluation Artifacts

Current evaluation reports are under:

```text
track_d_eval/reports/
```

Most relevant files:

- `final_evaluation.md`
- `RESULTS_SUMMARY.md`
- `EXPERIMENT_LOG.md`
- `desktop_prototype_status.md`
- `real_case_scam_bank_pix_002.md`
- `tts_smoke_pair_after_mitigations.md`
- `dashboard_snapshot.md`
- `dashboard_snapshot.json`

The local dashboard is:

```text
progress_dashboard.html
```

Open it directly in a browser. It is intentionally self-contained and has no CDN dependency.

## Model Policy

Report only `gemma4:e2b` as the official model for current quality evidence.

`gemma3:1b` is development-only. It can validate code paths quickly, but its results should not be mixed with official Senti quality claims.

## Transcript Fallback Policy

Use `--no-transcript-fallback` or leave UI fallback disabled for real-STT validation.

Use sidecar transcript fallback only for deterministic rehearsals or debugging. It should not be presented as real audio understanding.
