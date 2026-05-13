# Eval Run — 2026-05-13T03:05:06.319274+00:00

- Model: `gemma4:e2b`
- Samples: 1 evaluated / 1 total
- Accuracy: 1.000
- False danger rate on legitimate: 0.000
- Latency mean: 153.313s

## Per-Risk Metrics

| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 0.000 | 0.000 | 0.000 |
| suspicious | 1.000 | 1.000 | 1.000 |
| danger | 0.000 | 0.000 | 0.000 |

## Confusion Matrix

```json
{
  "safe": {
    "safe": 0,
    "suspicious": 0,
    "danger": 0
  },
  "suspicious": {
    "safe": 0,
    "suspicious": 1,
    "danger": 0
  },
  "danger": {
    "safe": 0,
    "suspicious": 0,
    "danger": 0
  }
}
```
