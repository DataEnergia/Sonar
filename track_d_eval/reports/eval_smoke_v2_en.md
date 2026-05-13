# Eval Run — 2026-05-13T03:22:30.803234+00:00

- Model: `gemma4:e2b`
- Samples: 2 evaluated / 2 total
- Accuracy: 0.500
- False danger rate on legitimate: 0.500
- Latency mean: 214.436s

## Per-Risk Metrics

| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 1.000 | 1.000 | 1.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 0.000 | 0.000 | 0.000 |

## Confusion Matrix

```json
{
  "safe": {
    "safe": 1,
    "suspicious": 0,
    "danger": 0
  },
  "suspicious": {
    "safe": 0,
    "suspicious": 0,
    "danger": 1
  },
  "danger": {
    "safe": 0,
    "suspicious": 0,
    "danger": 0
  }
}
```
