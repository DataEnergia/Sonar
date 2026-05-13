# Track D — Evaluation and Prompt Calibration

Status: initial prompt iterations started.

## Current Prompt Candidates

- `shared/prompts/classifier_v1.txt`: baseline prompt.
- `shared/prompts/classifier_v2.txt`: stricter output contract and bilingual instructions.
- `shared/prompts/classifier_v3.txt`: v2 plus negation-aware false-positive rules for legitimate safety calls.

## Reports

- `reports/iteration_01.md`: v2 smoke test, English reasoning fixed, bank false-positive regression found.
- `reports/iteration_02.md`: v3 smoke test, bank false-positive fixed on one sample.
- `MODEL_POLICY.md`: separates official `gemma4:e2b` metrics from development-only fast-model checks.

## Reproduce Smoke Test

```powershell
cd ..\track_a_desktop
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_smoke_v3_bank.json --split train --limit 1 --model gemma4:e2b --prompt ..\shared\prompts\classifier_v3.txt
```

On CPU-only Ollama, each sample can take several minutes.
