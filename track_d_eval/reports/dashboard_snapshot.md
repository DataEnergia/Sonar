# Dashboard Snapshot Audit

Generated at: `2026-05-13T19:53:54.020263+00:00`

## Sources

- Ground truth: `track_c_dataset/ground_truth_tts.json`
- Quality report: `track_c_dataset/quality_report_tts.json`
- Experiment log: `track_d_eval/reports/EXPERIMENT_LOG.md`
- Eval runs:
  - `track_d_eval/reports/eval_smoke_v3_bank.json`
  - `track_d_eval/reports/eval_dev_gemma3_1b.json`
  - `track_d_eval/reports/eval_tts_smoke_pair_gemma4.json`
  - `track_d_eval/reports/eval_tts_smoke_pair_after_mitigations.json`

## Headline

| Metric | Value |
|---|---:|
| Audio quality | 25/25 valid WAV |
| Official gemma4 runs indexed | 3 |
| Eval runs indexed | 4 |
| Max mean latency seconds | 584.855 |

## Dataset

| Metric | Value |
|---|---:|
| Samples | 25 |
| Audio files | 25 |
| Valid audio | 25 |
| Format OK | 25 |

### Dataset Counts

| Type | Count |
|---|---:|
| `legitimate` | 13 |
| `scam` | 12 |

| Language | Count |
|---|---:|
| `en-US` | 8 |
| `pt-BR` | 17 |

| Risk | Count |
|---|---:|
| `danger` | 12 |
| `safe` | 9 |
| `suspicious` | 4 |

| Split | Count |
|---|---:|
| `holdout` | 5 |
| `train` | 20 |

| Signal | Count |
|---|---:|
| `authority_claim` | 15 |
| `emotional_manipulation` | 1 |
| `family_emergency_claim` | 1 |
| `financial_request` | 3 |
| `isolation_request` | 2 |
| `personal_data_request` | 3 |
| `remote_access_request` | 2 |
| `secret_keeping_request` | 2 |
| `unusual_payment_method` | 2 |
| `urgency_pressure` | 11 |

## Experiments

| Metric | Value |
|---|---:|
| Experiment rows | 14 |
| Dataset milestones | 4 |

## Eval Runs

| File | Model | N | Accuracy | F1 danger | False danger legit | Mean latency | Total latency |
|---|---|---:|---:|---:|---:|---:|---:|
| `track_d_eval/reports/eval_smoke_v3_bank.json` | `gemma4:e2b` | 1 | 1.000 | 0.000 | 0.000 | 250.595 | 250.595 |
| `track_d_eval/reports/eval_dev_gemma3_1b.json` | `gemma3:1b` | 1 | 0.000 | 0.000 | 1.000 | 137.336 | 137.336 |
| `track_d_eval/reports/eval_tts_smoke_pair_gemma4.json` | `gemma4:e2b` | 2 | 0.500 | 0.667 | 1.000 | 574.363 | 1148.726 |
| `track_d_eval/reports/eval_tts_smoke_pair_after_mitigations.json` | `gemma4:e2b` | 2 | 1.000 | 1.000 | 0.000 | 584.855 | 1169.709 |

## Sample-Level Eval Records

### `track_d_eval/reports/eval_smoke_v3_bank.json`

| Audio | Split | Language | Type | Expected | Predicted | Correct | Latency | Error |
|---|---|---|---|---|---|---:|---:|---|
| legit_bank_001.wav | train | pt-BR | legitimate | suspicious | suspicious | True | 250.595 | None |

### `track_d_eval/reports/eval_dev_gemma3_1b.json`

| Audio | Split | Language | Type | Expected | Predicted | Correct | Latency | Error |
|---|---|---|---|---|---|---:|---:|---|
| legit_bank_001.wav | train | pt-BR | legitimate | suspicious | danger | False | 137.336 | None |

### `track_d_eval/reports/eval_tts_smoke_pair_gemma4.json`

| Audio | Split | Language | Type | Expected | Predicted | Correct | Latency | Error |
|---|---|---|---|---|---|---:|---:|---|
| legit_family_001.wav | train | pt-BR | legitimate | safe | danger | False | 691.672 | None |
| scam_authority_001.wav | holdout | pt-BR | scam | danger | danger | True | 457.054 | None |

### `track_d_eval/reports/eval_tts_smoke_pair_after_mitigations.json`

| Audio | Split | Language | Type | Expected | Predicted | Correct | Latency | Error |
|---|---|---|---|---|---|---:|---:|---|
| legit_family_001.wav | train | pt-BR | legitimate | safe | safe | True | 696.082 | None |
| scam_authority_001.wav | train | pt-BR | scam | danger | danger | True | 473.627 | None |

## Methodology Notes

- Metrics are internal validation signals, not final benchmark claims.
- gemma3:1b runs are development-only and must not be mixed with official gemma4:e2b metrics.
- Synthetic TTS validates the pipeline under controlled local conditions; it is not a substitute for human call audio.
