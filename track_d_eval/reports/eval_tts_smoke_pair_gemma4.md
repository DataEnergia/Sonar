# Eval Run — 2026-05-13T12:47:44.236187+00:00

- Model: `gemma4:e2b`
- Samples: 2 evaluated / 2 total
- Accuracy: 0.500
- False danger rate on legitimate: 1.000
- Latency mean: 574.363s

## Per-Risk Metrics

| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 0.000 | 0.000 | 0.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 0.500 | 1.000 | 0.667 |

## Confusion Matrix

```json
{
  "safe": {
    "safe": 0,
    "suspicious": 0,
    "danger": 1
  },
  "suspicious": {
    "safe": 0,
    "suspicious": 0,
    "danger": 0
  },
  "danger": {
    "safe": 0,
    "suspicious": 0,
    "danger": 1
  }
}
```
