# Results Summary — Senti

This summary separates implementation evidence, dataset evidence, and internal metrics. Current metrics are validation signals, not final benchmark claims.

Preliminary consolidated evaluation: `track_d_eval/reports/final_evaluation.md`.

## Current State

- Target model: `gemma4:e2b` through local Ollama.
- Execution mode: local only; no cloud inference or telemetry.
- Current hardware constraint: Ollama detects CUDA but loads `gemma4:e2b` as `100% CPU` in this Windows setup.
- Main pipeline under test: `TTS WAV -> faster-whisper tiny -> gemma4:e2b -> deterministic Decision Engine -> CallReport`.

## Implementation Evidence

| Area | Status | Evidence |
|---|---|---|
| Track A desktop pipeline | Implemented | `pipeline.py`, `stt_module.py`, `classifier.py`, `decision_engine.py`, `eval_harness.py` |
| Ollama target model integration | Working | Spike 1 and Spike 5 in `spike_report.md` |
| Real STT path | Working on smoke samples | `tts_real_stt_smoke.md` |
| Real-path Pix scam run | Working after mitigation | `real_case_scam_bank_pix_002.md` |
| Deterministic risk aggregation | Corrected | `tts_safe_vs_danger_comparison.md` |
| Evaluation tooling | Implemented | `compute_metrics.py`, `confusion_matrix.py`, `report_generator.py` |
| Android track | Pending | Requires Android Studio and physical device |

## Dataset Evidence

| Dataset | Samples | Composition | Audio Quality |
|---|---:|---|---|
| Placeholder mini | 6 | 3 scam / 3 legitimate | Sidecar transcripts only |
| TTS mini | 6 | 3 scam / 3 legitimate | 6/6 valid WAV |
| TTS subset 15 | 15 | 7 scam / 8 legitimate | 15/15 valid WAV, 16 kHz mono PCM |
| TTS subset 25 | 25 | 12 scam / 13 legitimate; 17 PT-BR / 8 EN-US | 25/25 valid WAV, `format_ok=true` |

The current dashboard numbers are also exported as auditable snapshots:

- `track_d_eval/reports/dashboard_snapshot.json`
- `track_d_eval/reports/dashboard_snapshot.md`

Regenerate both with:

```powershell
python build_dashboard_snapshot.py
```

Current TTS subset 25 risk-label composition:

| Risk | Samples |
|---|---:|
| safe | 9 |
| suspicious | 4 |
| danger | 12 |

## Internal Metrics So Far

| Run | Samples | Model | STT | Accuracy | F1 Danger | False Danger Rate Legitimate | Notes |
|---|---:|---|---|---:|---:|---:|---|
| `eval_smoke_v3_bank` | 1 | `gemma4:e2b` | sidecar | 1.000 | 0.000 | 0.000 | Prompt v3 fixed bank false positive in text-sidecar smoke. |
| `eval_dev_gemma3_1b` | 1 | `gemma3:1b` | sidecar | 0.000 | 0.000 | 1.000 | Development-only fallback validation; not quality evidence. |
| `eval_tts_smoke_pair_gemma4` | 2 | `gemma4:e2b` | faster-whisper tiny | 0.500 | 0.667 | 1.000 | Found unsupported `financial_request` false positive on legitimate family call. |
| `eval_tts_smoke_pair_after_mitigations` | 2 | `gemma4:e2b` | faster-whisper tiny | 1.000 | 1.000 | 0.000 | Known false-danger smoke pair improved after mitigations; still not a benchmark claim. |

## Claims Supported Today

- Local `gemma4:e2b` classification works end-to-end through Ollama.
- The desktop pipeline can emit valid `CallReport` objects from real WAV input.
- The project has a reproducible synthetic TTS dataset with validated WAV format.
- The Decision Engine now applies deterministic signal rules instead of blindly trusting the LLM risk label.
- The evaluation harness can run controlled subsets and generate JSON/Markdown metrics.
- The desktop app path can process a local WAV with real STT and produce a red-alert `CallReport` for an explicit Pix scam scenario.

## Claims Not Yet Supported

- Final benchmark accuracy or safety performance.
- Android real-time performance.
- GPU-accelerated `gemma4:e2b` inference in this environment.
- Production-ready false-positive and false-negative rates.

## Recommended Next Evidence

1. Run `tts_balanced_five.txt` when a CPU window is acceptable.
2. If time permits, run a stratified subset from the 25-sample dataset rather than the full set.
3. Produce preliminary `final_evaluation.md` with explicit limitations.
4. Keep all new reportable runs indexed in `EXPERIMENT_LOG.md`.
