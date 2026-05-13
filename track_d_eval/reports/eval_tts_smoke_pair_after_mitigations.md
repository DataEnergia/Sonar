# Eval Run — 2026-05-13T18:31:23.370845+00:00

- Model: `gemma4:e2b`
- Samples: 2 evaluated / 2 total
- Accuracy: 1.000
- False danger rate on legitimate: 0.000
- Latency mean: 584.855s

## Per-Risk Metrics

| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 1.000 | 1.000 | 1.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
| danger | 1.000 | 1.000 | 1.000 |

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
    "danger": 0
  },
  "danger": {
    "safe": 0,
    "suspicious": 0,
    "danger": 1
  }
}
```
