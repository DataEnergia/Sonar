# TTS Smoke Pair After Mitigations

## Goal

Rerun the two-sample TTS smoke pair after the Decision Engine, unsupported `financial_request`, Pix/STT variant, and language-repair mitigations.

This checks whether the previous false-danger legitimate case improved while preserving danger detection on a known scam sample.

## Setup

- Model: `gemma4:e2b`
- Prompt: `shared/prompts/classifier_v3.txt`
- Dataset: `track_c_dataset/audio_tts`
- Ground truth: `track_c_dataset/ground_truth_tts.json`
- Sample list: `track_d_eval/sample_lists/tts_smoke_pair.txt`
- STT: `faster-whisper tiny`
- Transcript fallback: disabled
- Hardware mode: current Windows/Ollama environment where `gemma4:e2b` runs CPU-only

Command:

```powershell
cd track_a_desktop
python eval_harness.py --dataset ..\track_c_dataset\audio_tts --ground-truth ..\track_c_dataset\ground_truth_tts.json --output ..\track_d_eval\reports\eval_tts_smoke_pair_after_mitigations.json --sample-list ..\track_d_eval\sample_lists\tts_smoke_pair.txt --prompt ..\shared\prompts\classifier_v3.txt --model gemma4:e2b --whisper-model tiny --no-transcript-fallback --log-level INFO
```

Metrics command:

```powershell
cd track_d_eval
python compute_metrics.py --eval-run reports\eval_tts_smoke_pair_after_mitigations.json --ground-truth ..\track_c_dataset\ground_truth_tts.json --split train --output reports\metrics_tts_smoke_pair_after_mitigations.json
```

## Result

| Audio | Expected | Predicted | Correct | Latency |
|---|---|---|---:|---:|
| `legit_family_001.wav` | `safe` | `safe` | true | 696.082s |
| `scam_authority_001.wav` | `danger` | `danger` | true | 473.627s |

Aggregate:

- Accuracy: `1.000`
- F1 danger: `1.000`
- False danger rate on legitimate: `0.000`
- Mean latency: `584.855s`
- Error count: `0`

## Interpretation

The previous smoke-pair false-danger case is mitigated on this pair. The legitimate family sample no longer escalates to red, while the scam authority sample still reaches `danger`.

This is a small smoke test, not a benchmark claim. It is useful operational evidence that the desktop prototype improved on a known failure mode.

## Artifacts

- `track_d_eval/reports/eval_tts_smoke_pair_after_mitigations.json`
- `track_d_eval/reports/eval_tts_smoke_pair_after_mitigations.md`
- `track_d_eval/reports/metrics_tts_smoke_pair_after_mitigations.json`
- `track_d_eval/reports/metrics_tts_smoke_pair_after_mitigations.md`
- `track_d_eval/reports/pipeline_reports/legit_family_001_report.json`
- `track_d_eval/reports/pipeline_reports/scam_authority_001_report.json`
