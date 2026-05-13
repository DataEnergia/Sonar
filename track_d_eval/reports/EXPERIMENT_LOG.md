# Experiment Log — Senti

This file is the master index for experiments, implementation milestones, validation runs, and methodological findings. It is intended to support the final presentation, Kaggle write-up, and a future scientific-style article.

## Methodological Rules

- Official target model: `gemma4:e2b`.
- Development-only model: `gemma3:1b`; never mix its results with official metrics.
- Every reportable run must state model, prompt, dataset, STT mode, hardware, sample split/list, command, output files, and limitations.
- Synthetic TTS results are internal validation unless explicitly promoted to final benchmark.
- CPU latency is recorded as an environment constraint, not an architecture target.

## Experiment Index

| ID | Date | Type | Model | Prompt | Dataset/Input | STT | Output | Result | Key Finding |
|---|---|---|---|---|---|---|---|---|---|
| EXP-001 | 2026-05-12 | Spike 1 | `gemma4:e2b` | `classifier_v1` | 3 text cases | none | `spike_report.md` | PASS | Function calling worked 3/3; risk levels 3/3; CPU latency high. |
| EXP-002 | 2026-05-13 | Spike 5 | `gemma4:e2b` | `classifier_v1` | synthetic sidecar WAV | sidecar transcript | `spike_report.md` | PASS | Track A generated valid `CallReport` with `danger`. |
| EXP-003 | 2026-05-13 | A+C smoke | `gemma4:e2b` | `classifier_v1` | `scam_authority_001` placeholder | sidecar transcript | `track_c_smoke_report.json` | PASS | Parser needed tolerant normalization for tool-call shape drift. |
| EXP-004 | 2026-05-13 | Eval smoke | `gemma4:e2b` | `classifier_v1` | `legit_bank_001` placeholder | sidecar transcript | `eval_smoke.json/md` | PASS | Eval harness produced JSON/Markdown metrics. |
| EXP-005 | 2026-05-13 | Prompt iteration | `gemma4:e2b` | `classifier_v2` | 2 train samples | sidecar transcript | `eval_smoke_v2_en.json/md` | PARTIAL | EN reasoning improved; legitimate bank regressed to false danger. |
| EXP-006 | 2026-05-13 | Prompt iteration | `gemma4:e2b` | `classifier_v3` | `legit_bank_001` | sidecar transcript | `eval_smoke_v3_bank.json/md` | PASS | Negation-aware rules fixed bank false positive in smoke test. |
| EXP-007 | 2026-05-13 | Dev model smoke | `gemma3:1b` | `classifier_v3` | `legit_bank_001` | sidecar transcript | `eval_dev_gemma3_1b.json/md` | FAIL/DEV | Validated fallback path but over-escalated; not useful for quality metrics. |
| EXP-008 | 2026-05-13 | TTS+STT danger smoke | `gemma4:e2b` | `classifier_v3` | `scam_authority_001.wav` TTS | `faster-whisper tiny` | `tts_real_stt_scam_authority_report.json` | PASS | Real TTS+STT path produced valid `CallReport` with `danger`. |
| EXP-009 | 2026-05-13 | TTS+STT safe smoke | `gemma4:e2b` | `classifier_v3` | `legit_family_001.wav` TTS | `faster-whisper tiny` | `tts_real_stt_legit_family_report.json` | FAIL then mitigated | Found Decision Engine bug: LLM segment risk was overriding deterministic rules. |
| EXP-010 | 2026-05-13 | Controlled TTS eval | `gemma4:e2b` | `classifier_v3` | smoke pair list | real STT | `eval_tts_smoke_pair_gemma4.json/md` | PARTIAL | Danger recall ok; safe false-danger due unsupported `financial_request`. |
| EXP-011 | 2026-05-13 | Real-path Pix scam run | `gemma4:e2b` | `classifier_v3` | `scam_bank_pix_002.wav` TTS | `faster-whisper tiny` | `real_case_scam_bank_pix_002.md` | PASS after mitigation | Preflight passed; rerun produced final `danger/red` after STT Pix variant mitigation. |
| EXP-012 | 2026-05-13 | Desktop demo command | `gemma4:e2b` | `classifier_v3` | `scam_bank_pix_002.wav` TTS | `faster-whisper tiny` | `desktop_prototype_status.md` | PASS | One command generated preflight, CallReport JSON, Markdown report, and demo summary with final `danger/red`. |
| EXP-013 | 2026-05-13 | TTS smoke pair rerun | `gemma4:e2b` | `classifier_v3` | smoke pair list | `faster-whisper tiny` | `tts_smoke_pair_after_mitigations.md` | PASS | Previous false-danger legitimate case now `safe`; scam authority remains `danger`. |
| EXP-014 | 2026-05-13 | Preliminary final evaluation | mixed | mixed | indexed artifacts | mixed | `final_evaluation.md` | DRAFT | Consolidates desktop prototype evidence, gaps, limitations, and next evaluation steps. |

## Dataset Milestones

| ID | Date | Dataset | Samples | Composition | Quality |
|---|---|---|---:|---|---|
| DATA-001 | 2026-05-13 | placeholder mini | 6 | 3 scam / 3 legitimate | WAV placeholders + sidecar transcripts. |
| DATA-002 | 2026-05-13 | TTS mini | 6 | 3 scam / 3 legitimate | 6/6 WAV valid, 16 kHz mono PCM. |
| DATA-003 | 2026-05-13 | TTS subset 15 | 15 | 7 scam / 8 legitimate; 11 PT-BR / 4 EN-US | 15/15 WAV valid, `format_ok=true`. |
| DATA-004 | 2026-05-13 | TTS subset 25 | 25 | 12 scam / 13 legitimate; 17 PT-BR / 8 EN-US; 9 safe / 4 suspicious / 12 danger | 25/25 WAV valid, `format_ok=true`. |

## Implementation Findings

| Finding | Evidence | Mitigation |
|---|---|---|
| Ollama detects RTX 4070 but loads `gemma4:e2b` as CPU. | `nvidia-smi`, `ollama ps`, `server.log`. | Treat CPU as current environment; run targeted checks only. |
| Tool-call output shape drifts. | Signals emitted as `{name: ...}` or `{type: ...}`. | Normalize signal objects before Pydantic validation. |
| Bounded fields can exceed schema limits. | `transcript_excerpt` and action too long. | Truncate bounded fields before validation. |
| Some models reject tools or omit tool calls. | `gemma3:1b` 400; `gemma4:e2b` empty tool calls in TTS run. | JSON fallback via `/api/generate`. |
| Reasoning language can drift in fallback. | PT-BR sample returned English reasoning. | Post-validation language repair for obvious drift. |
| Decision Engine used LLM risk incorrectly. | Safe family TTS escalated from one medium signal. | Aggregate risk now uses deterministic signal rules only. |
| Critical signal false positives are high cost. | Family TTS marked unsupported `financial_request`. | Suppress `financial_request` without lexical support. |
| STT can distort critical financial words. | `Pix` transcribed as `Mpix` in `scam_bank_pix_002`. | Add narrow financial request pattern support for Pix-like STT variants. |

## Current Headline Internal Metrics

These are not final benchmark claims.

| Run | Samples | Accuracy | F1 Danger | False Danger Rate Legitimate | Mean Latency |
|---|---:|---:|---:|---:|---:|
| `eval_smoke_v3_bank` | 1 | 1.000 | 0.000 | 0.000 | 250.595s |
| `eval_dev_gemma3_1b` | 1 | 0.000 | 0.000 | 1.000 | 137.336s |
| `eval_tts_smoke_pair_gemma4` | 2 | 0.500 | 0.667 | 1.000 | 574.363s |
| `eval_tts_smoke_pair_after_mitigations` | 2 | 1.000 | 1.000 | 0.000 | 584.855s |

## Open Evaluation Questions

- Does the `financial_request` lexical support filter preserve recall on explicit money/Pix/card scams?
- Does the Pix-variant mitigation generalize to more STT outputs without raising false positives?
- Does `faster-whisper small` reduce PT-BR TTS transcription noise enough to lower false positives?
- How many samples can be evaluated overnight with CPU-only `gemma4:e2b` before deadline?
- Should final demo use sidecar/desktop transcript mode or real STT mode depending on latency constraints?

## Files to Cite in Final Write-Up

- `track_d_eval/reports/spike_report.md`
- `track_d_eval/MODEL_POLICY.md`
- `track_d_eval/eval_plan_subset15.md`
- `track_d_eval/reports/iteration_01.md`
- `track_d_eval/reports/iteration_02.md`
- `track_d_eval/reports/tts_real_stt_smoke.md`
- `track_d_eval/reports/tts_safe_vs_danger_comparison.md`
- `track_d_eval/reports/eval_tts_smoke_pair_analysis.md`
- `track_d_eval/reports/RESULTS_SUMMARY.md`
- `track_d_eval/reports/dashboard_snapshot.json`
- `track_d_eval/reports/dashboard_snapshot.md`
- `track_d_eval/reports/real_case_scam_bank_pix_002.md`
- `track_d_eval/reports/desktop_prototype_status.md`
- `track_d_eval/reports/tts_smoke_pair_after_mitigations.md`
- `track_d_eval/reports/final_evaluation.md`
- `track_c_dataset/quality_report_tts.json`
- `track_c_dataset/ground_truth_tts.json`
