# Model Policy — Evaluation Rigor

## Purpose

Senti uses a strict separation between development smoke tests and reportable evaluation results. This prevents CPU/GPU constraints from weakening the methodology.

## Model Tiers

### Target Model

- Model: `gemma4:e2b`
- Role: official classifier target for Spike 1, Spike 5, prompt calibration, and final reported results.
- Requirement: results may be reported as headline metrics only when the eval run records this model name.

### Development Model

- Current model: `gemma3:1b`
- Role: code-path validation only: CLI behavior, JSON parsing, report generation, and dashboard flow.
- Requirement: development-model results must never be mixed with `gemma4:e2b` metrics.
- Status on this machine: loaded as `100% CPU`, but short prompts run in seconds instead of minutes.
- Quality note: first smoke test on `legit_bank_001` over-escalated to `danger`; do not use this model for prompt-quality decisions.

## CPU/GPU Constraint

On this Windows machine, Ollama detects the NVIDIA RTX 4070 Laptop GPU but currently loads `gemma4:e2b` as `100% CPU` because the model runner requires about 7.2 GiB and available VRAM is not sufficient after desktop/app usage.

Until GPU loading is resolved:

- Run unit tests and report-generation code freely.
- Run `gemma4:e2b` only for 1-sample smoke tests or targeted prompt checks.
- Use `gemma4:e2b` on CPU for quality-critical targeted checks when needed.
- Do not run full-dataset evaluations on CPU unless explicitly accepted as a long-running overnight job.
- Use `gemma3:1b` for development-only checks when the goal is speed, not reportable model quality.
- If using a smaller model for speed, label every output as development-only.
- If the development model disagrees with `gemma4:e2b`, trust `gemma4:e2b` for classifier-quality conclusions.

## Development Commands

Fast development smoke test:

```powershell
cd ..\track_a_desktop
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_dev_gemma3_1b.json --limit 1 --model gemma3:1b --prompt ..\shared\prompts\classifier_v3.txt
```

Official target smoke test:

```powershell
cd ..\track_a_desktop
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_target_gemma4_e2b.json --limit 1 --model gemma4:e2b --prompt ..\shared\prompts\classifier_v3.txt
```

## Reporting Rules

Every evaluation report must state:

- model name
- prompt path/version
- dataset version
- split (`train`, `holdout`, or `all`)
- hardware note: CPU or GPU
- whether the run is a smoke test or a reportable benchmark

## Current Candidate

- Current target prompt candidate: `shared/prompts/classifier_v3.txt`
- Rationale: v3 preserved contract-following improvements and fixed the bank-safety false positive observed in v2.
