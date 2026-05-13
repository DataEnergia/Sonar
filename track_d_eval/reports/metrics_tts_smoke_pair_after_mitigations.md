# Evaluation Metrics — 2026-05-13T18:31:23.370845+00:00

## Setup
- Model: `gemma4:e2b`
- Prompt: `..\shared\prompts\classifier_v3.txt`
- Dataset: `..\track_c_dataset\audio_tts`
- Split: `train`

## Aggregate Metrics
- Samples evaluated: 2 / 2
- Accuracy: 1.000
- F1 danger: 1.000
- F1 suspicious: 0.000
- False danger rate on legitimate: 0.000
- Mean latency: 584.855s; p95: 696.082s

## Confusion Matrix
| actual \ predicted | safe | suspicious | danger |
|---|---:|---:|---:|
| safe | 1 | 0 | 0 |
| suspicious | 0 | 0 | 0 |
| danger | 0 | 0 | 1 |

## Per-Risk Metrics
| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 1.000 | 1.000 | 1.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 1.000 | 1.000 | 1.000 |

## Per-Signal Metrics
| Signal | Precision | Recall | F1 |
|---|---:|---:|---:|
| authority_claim | 1.000 | 1.000 | 1.000 |
| emotional_manipulation | 0.000 | 0.000 | 0.000 |
| personal_data_request | 1.000 | 1.000 | 1.000 |
| urgency_pressure | 1.000 | 1.000 | 1.000 |

## Error Analysis
No risk-level misclassifications in this split.

## Notes
Synthetic mini-dataset results are smoke tests, not final benchmark claims.
