# Track A — Desktop Python Pipeline (Reference MVP)

Reference desktop pipeline for Senti:

```text
audio -> faster-whisper/local transcript -> Gemma via Ollama -> decision engine -> CallReport JSON
```

## Setup

```powershell
pip install -e .[dev]
```

## Run

```powershell
python pipeline.py --audio test.wav --language pt-BR --output report.json --model gemma4:e2b --log-level INFO
```

For deterministic local spike testing without a speech WAV, create a sidecar transcript at `test.txt` next to `test.wav`, or set `SENTI_TRANSCRIPT_TEXT`.

## Real-Audio Preflight

Before running a long CPU-only `gemma4:e2b` classification on a real call recording, run preflight. It checks the audio file, prompt, language, `faster-whisper`, and local Ollama model availability without invoking the LLM.

```powershell
python preflight.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --require-real-stt --output outputs\preflight_scam_bank_pix_002.json
```

If `ok` is `true`, copy the `recommended_command` from the JSON output or run the equivalent command:

```powershell
python pipeline.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output outputs\scam_bank_pix_002_call_report.json --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt --log-level INFO --no-transcript-fallback
```

Use `--no-transcript-fallback` for real-case validation so the pipeline cannot silently use a sidecar transcript. Omit it only for deterministic demos or debugging.

Expected practical behavior today:

- The app path is local: WAV -> `faster-whisper` -> Ollama `gemma4:e2b` -> Decision Engine -> `CallReport` JSON.
- CPU-only `gemma4:e2b` can take several minutes per segment.
- `outputs\preflight_*.json` records readiness checks before spending time on inference.
- `outputs\*_call_report.json` is the real-case output artifact to inspect or show in demo.

Render the JSON into a human-readable report for demo or review:

```powershell
python render_report.py --report outputs\scam_bank_pix_002_call_report.json --output outputs\scam_bank_pix_002_call_report.md
```

The Markdown report summarizes the final risk, alert level, top signals, user-facing guidance, and segment-level evidence.

## One-Command Desktop Demo

For the final desktop prototype flow, use `demo_run.py`. It runs:

```text
preflight -> pipeline -> render_report -> demo summary
```

Real-STT demo command:

```powershell
python demo_run.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output-dir outputs\demo\scam_bank_pix_002 --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt
```

Outputs:

- `<audio>_preflight.json` — readiness checks before inference
- `<audio>_call_report.json` — canonical `CallReport`
- `<audio>_call_report.md` — human-readable report
- `<audio>_demo_summary.json` — compact final demo summary

Use `--allow-transcript-fallback` only for deterministic rehearsal. Omit it for real-case validation.

## Local Test UI

The desktop prototype also includes a local browser UI that looks like a phone screen. It is intended for manual testing with your own recorded audio and for collecting local feedback examples.

Start it with:

```powershell
python ui_local\app.py --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765
```

What it does:

- Uploads a WAV/MP3 file from your computer.
- Saves it under `inputs\user_recordings\`.
- Runs `demo_run.py` locally.
- Writes outputs under `outputs\user_tests\<recording_id>\`.
- Displays risk, alert level, signals, transcripts, and actions in a phone-like UI.
- Asks for human feedback after the result.
- Saves feedback locally in `feedback\user_feedback.jsonl`.

This feedback does not train the model automatically. It creates local examples for later prompt iteration, regression tests, and dataset expansion.

Recommended first test:

- Record 10-30 seconds in Portuguese.
- Avoid real personal data.
- Use a scam simulation such as a fake bank asking for Pix, or a legitimate family call.
- Upload the file in the UI and wait for the result.

## Test

```powershell
pytest
```

## Evaluate Mini Dataset

```powershell
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_smoke.json --limit 1 --model gemma4:e2b --prompt ..\shared\prompts\classifier_v2.txt
```

Omit `--limit` to evaluate every sample. On CPU-only Ollama this can take several minutes per sample.

For development-only checks, use the smaller local model:

```powershell
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_dev_gemma3_1b.json --limit 1 --model gemma3:1b --prompt ..\shared\prompts\classifier_v3.txt
```

Do not report `gemma3:1b` metrics as final Senti results. It exists to validate code paths quickly.
