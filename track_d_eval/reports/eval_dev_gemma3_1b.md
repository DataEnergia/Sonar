# Eval Run — 2026-05-13T11:10:03.488932+00:00

- Model: `gemma3:1b`
- Samples: 1 evaluated / 1 total
- Accuracy: 0.000
- False danger rate on legitimate: 1.000
- Latency mean: 137.336s

## Per-Risk Metrics

| Risk | Precision | Recall | F1 |
|---|---:|---:|---:|
| safe | 0.000 | 0.000 | 0.000 |
| suspicious | 0.000 | 0.000 | 0.000 |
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
