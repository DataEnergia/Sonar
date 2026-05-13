# Evaluation Metrics — 2026-05-13T12:47:44.236187+00:00

## Setup
- Model: `gemma4:e2b`
- Prompt: `..\shared\prompts\classifier_v3.txt`
- Dataset: `..\track_c_dataset\audio_tts`
- Split: `all`

## Aggregate Metrics
- Samples evaluated: 2 / 2
- Accuracy: 0.500
- F1 danger: 0.667
- F1 suspicious: 0.000
- False danger rate on legitimate: 1.000
- Mean latency: 574.363s; p95: 691.672s

## Confusion Matrix
| actual \ predicted | safe | suspicious | danger |
|---|---:|---:|---:|
| safe | 0 | 0 | 1 |
| suspicious | 0 | 0 | 0 |
| danger | 0 | 0 | 1 |

## Per-Risk Metrics
| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 0.000 | 0.000 | 0.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 0.500 | 1.000 | 0.667 |

## Per-Signal Metrics
| Signal | Precision | Recall | F1 |
|---|---:|---:|---:|
| authority_claim | 1.000 | 1.000 | 1.000 |
| emotional_manipulation | 0.000 | 0.000 | 0.000 |
| financial_request | 0.000 | 0.000 | 0.000 |
| personal_data_request | 0.000 | 0.000 | 0.000 |
| urgency_pressure | 1.000 | 1.000 | 1.000 |

## Error Analysis
- `legit_family_001.wav`: expected `safe`, predicted `danger`

## Notes
Synthetic mini-dataset results are smoke tests, not final benchmark claims.
