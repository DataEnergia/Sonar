# Evaluation Metrics — 2026-05-13T11:10:03.488932+00:00

## Setup
- Model: `gemma3:1b`
- Prompt: `..\shared\prompts\classifier_v3.txt`
- Dataset: `..\track_c_dataset\audio_dataset`
- Split: `train`

## Aggregate Metrics
- Samples evaluated: 1 / 1
- Accuracy: 0.000
- F1 danger: 0.000
- F1 suspicious: 0.000
- False danger rate on legitimate: 1.000
- Mean latency: 137.336s; p95: 137.336s

## Confusion Matrix
| actual \ predicted | safe | suspicious | danger |
|---|---:|---:|---:|
| safe | 0 | 0 | 0 |
| suspicious | 0 | 0 | 1 |
| danger | 0 | 0 | 0 |

## Per-Risk Metrics
| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 0.000 | 0.000 | 0.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 0.000 | 0.000 | 0.000 |

## Per-Signal Metrics
| Signal | Precision | Recall | F1 |
|---|---:|---:|---:|
| authority_claim | 0.000 | 0.000 | 0.000 |
| financial_request | 0.000 | 0.000 | 0.000 |
| personal_data_request | 0.000 | 0.000 | 0.000 |

## Error Analysis
- `legit_bank_001.wav`: expected `suspicious`, predicted `danger`

## Notes
Synthetic mini-dataset results are smoke tests, not final benchmark claims.
