# Preliminary Final Evaluation — Desktop Prototype

## Status

This is a preliminary final evaluation for the desktop prototype fallback path. It is intended to support the project write-up and demo planning while Android remains deferred to the final phase.

This is not a final benchmark claim. The dataset is synthetic TTS, the evaluated subsets are small, and `gemma4:e2b` currently runs CPU-only in this environment.

## Evaluated System

Path under evaluation:

```text
local WAV -> preflight -> faster-whisper tiny -> gemma4:e2b via Ollama -> post-processing safeguards -> deterministic Decision Engine -> CallReport JSON -> Markdown report
```

Manual local testing interface:

```text
browser upload -> inputs/user_recordings -> demo_run -> outputs/user_tests -> feedback/user_feedback.jsonl
```

The local UI is a desktop prototype aid, not the final Android UI. It supports user-recorded audio testing and human feedback collection for future evaluation.

Official model policy:

- Official target model: `gemma4:e2b`.
- Development-only model: `gemma3:1b`; its metrics are not official quality evidence.
- Transcript fallback is disabled for real-STT validation runs.

## Dataset Snapshot

Current Track C TTS subset:

| Metric | Value |
|---|---:|
| Total samples | 25 |
| Legitimate | 13 |
| Scam | 12 |
| PT-BR | 17 |
| EN-US | 8 |
| Safe | 9 |
| Suspicious | 4 |
| Danger | 12 |
| Train split | 20 |
| Holdout split | 5 |
| Valid WAV | 25/25 |
| Format OK | 25/25 |

Source artifacts:

- `track_c_dataset/ground_truth_tts.json`
- `track_c_dataset/quality_report_tts.json`
- `track_d_eval/reports/dashboard_snapshot.json`
- `track_d_eval/reports/dashboard_snapshot.md`

## Main Desktop Demo Evidence

One-command demo:

```powershell
cd track_a_desktop
python demo_run.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output-dir outputs\demo\scam_bank_pix_002 --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt
```

Result:

| Field | Value |
|---|---|
| Status | `ok=true` |
| Audio | `scam_bank_pix_002.wav` |
| Final risk | `danger` |
| Alert level | `red` |
| Top signals | `urgency_pressure`, `authority_claim`, `financial_request` |
| Play audio alert | `true` |
| Elapsed wall-clock | `700.722s` |

Artifacts:

- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_preflight.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.md`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_demo_summary.json`

## Evaluation Runs Indexed

| Run | Model | STT | Samples | Accuracy | F1 Danger | False Danger Legitimate | Mean Latency | Notes |
|---|---|---|---:|---:|---:|---:|---:|---|
| `eval_smoke_v3_bank` | `gemma4:e2b` | sidecar | 1 | 1.000 | 0.000 | 0.000 | 250.595s | Text-sidecar smoke; no danger positive. |
| `eval_dev_gemma3_1b` | `gemma3:1b` | sidecar | 1 | 0.000 | 0.000 | 1.000 | 137.336s | Development-only fallback validation; not official quality evidence. |
| `eval_tts_smoke_pair_gemma4` | `gemma4:e2b` | faster-whisper tiny | 2 | 0.500 | 0.667 | 1.000 | 574.363s | Found false danger on legitimate family sample. |
| `eval_tts_smoke_pair_after_mitigations` | `gemma4:e2b` | faster-whisper tiny | 2 | 1.000 | 1.000 | 0.000 | 584.855s | Known false-danger case fixed; scam authority remains danger. |

## Best Current Internal Result

The most relevant current quality evidence is the post-mitigation smoke pair because it uses real STT and the official target model.

Setup:

- Model: `gemma4:e2b`
- Prompt: `classifier_v3`
- STT: `faster-whisper tiny`
- Transcript fallback: disabled
- Samples: `legit_family_001.wav`, `scam_authority_001.wav`

Result:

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

Interpretation:

- The known false-danger family sample improved from `danger` to `safe`.
- The known scam authority sample remained `danger`.
- This is strong regression evidence for the mitigated failure mode, but it is still only a two-sample smoke test.

## Error Analysis So Far

| Finding | Evidence | Mitigation | Current Status |
|---|---|---|---|
| Tool calls can be omitted by Ollama. | TTS runs often returned no `tool_calls`. | JSON fallback via `/api/generate`. | Working; logs show retry then success. |
| LLM risk could override deterministic rules. | Safe family TTS escalated from one medium signal. | Decision Engine now aggregates only deterministic signal rules. | Mitigated. |
| Unsupported `financial_request` caused false danger. | Family TTS marked unsupported financial request. | Suppress `financial_request` without lexical support. | Mitigated on smoke pair. |
| STT distorted Pix as `Mpix`. | `scam_bank_pix_002` initially under-escalated. | Narrow Pix-like STT variant support plus request marker check. | Mitigated; demo reaches `danger/red`. |
| User-facing language can drift. | PT-BR segment action sometimes returned English. | Post-validation and render-time language repair. | Mitigated in current report flow. |

## Contract Compliance

- `CONTRACTS.md` was not modified.
- `shared/schemas/` was not modified.
- `shared/signals_taxonomy.yaml` was not modified.
- New Python files include Apache 2.0 headers.
- `CallReport` JSON remains the canonical Track A output.
- Decision Engine follows deterministic rolling-window rules and monotonic escalation.

## Gaps Against Original Evaluation Targets

Original `docs/EVAL.md` targets:

| Target | Current Status |
|---|---|
| F1 danger >= 0.85 | Met only on two-sample smoke pair; not proven broadly. |
| F1 suspicious >= 0.70 | Not evaluated meaningfully; current smoke pair has no suspicious sample. |
| Precision danger >= 0.90 | Met only on two-sample smoke pair; not proven broadly. |
| False positive rate legitimate < 10% | 0.000 on current smoke pair; not proven broadly. |
| Per-signal F1 >= 0.75 | Not proven across all 10 signals. |
| Desktop latency p50 < 1.5s / p95 < 3s | Not met in current CPU-only Ollama environment. |
| Android latency targets | Not evaluated; Android deferred. |
| Holdout final report | Not completed. |
| Fairness PT-BR vs EN-US | Not meaningful yet; current official STT smoke evidence is PT-BR only. |

## Limitations

1. The evaluated audio is synthetic TTS, not real scam recordings or real elderly-user calls.
2. Current official post-mitigation quality evidence is a two-sample smoke pair.
3. The dataset has 25 samples, below the original 75-sample target.
4. Many samples are shorter than the original 60-180 second dataset target.
5. `gemma4:e2b` runs CPU-only in this environment, causing very high latency.
6. Android, LiteRT, MediaPipe, whisper.cpp NDK, and physical-device tests remain pending.
7. E2B -> E4B routing is not implemented/evaluated in the desktop prototype.
8. The current prototype is a safety assistant, not a definitive fraud detector.

## Preliminary Conclusion

The desktop prototype is operational as a local, auditable fallback deliverable. It can process a local audio file with real STT, classify segments with `gemma4:e2b`, apply deterministic risk aggregation, and produce both machine-readable and human-readable reports.

The strongest current result is operational, not statistical: an explicit Pix scam scenario reaches `danger/red`, and the previous legitimate-family false-danger smoke case is now mitigated.

The project should not claim final benchmark performance yet. The next evidence step should be `tts_balanced_five` or a small stratified subset from the 25-sample dataset, followed by a final write-up that clearly separates working prototype evidence from unproven production claims.

## Recommended Next Steps

1. Run `tts_balanced_five.txt` with `gemma4:e2b`, `classifier_v3`, `faster-whisper tiny`, and transcript fallback disabled.
2. If CPU time is limited, run a 3-sample subset including one `suspicious` legitimate sample.
3. Use root-level `REPRO.md` and `LIMITATIONS.md` as submission-supporting documentation.
4. Prepare demo video around the desktop fallback path.
5. Leave Android implementation for the final phase unless a physical-device setup becomes available.
