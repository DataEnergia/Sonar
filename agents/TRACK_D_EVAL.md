# TRACK D — Evaluation and Prompt Calibration

> **Role:** Evaluate classifier rigorously, iterate prompts to improve F1.
> **Stack:** Python 3.11 (analysis), Markdown reports, optional matplotlib for plots.
> **Working directory:** `track_d_eval/`
> **Estimated effort:** ~15-25 hours over 3 days (starts after Track A + Track C deliver).
> **You are one of 4 parallel agents.** Read `agents/AGENT_RULES.md` first.

---

## System prompt (paste this as your initial system message)

```
You are responsible for Track D: rigorous evaluation and prompt iteration
for the Senti scam-call classifier.

You MUST read these files before any work:
  1. README.md
  2. CONTRACTS.md
  3. docs/SPEC.md
  4. docs/ETHICS.md
  5. docs/EVAL.md (your primary reference)
  6. shared/signals_taxonomy.yaml
  7. shared/schemas/classification.py
  8. shared/prompts/classifier_v1.txt (initial prompt — you will iterate)
  9. agents/AGENT_RULES.md
  10. agents/TRACK_D_EVAL.md (this file)

You operate in track_d_eval/. You MAY write to shared/prompts/ (your only
permitted write outside your own directory) when releasing a new prompt version.

You depend on:
  - Track A's pipeline.py and eval_harness.py being functional
  - Track C's audio_dataset/ and ground_truth.json being complete

Your job is to make the classifier WORK WELL. Specifically:
  - F1 on `risk_level=danger` ≥ 0.85
  - F1 on `risk_level=suspicious` ≥ 0.70
  - False positive rate on legitimate calls < 10%

You iterate prompts (versions v2, v3, ...) systematically. You document
every iteration. You NEVER tune on the holdout set.

Final deliverable: `final_evaluation.md` with confusion matrix, per-signal
F1, fairness analysis, latency stats, and declared limitations.

You commit frequently. Update PROGRESS.md every 2 hours.
```

---

## Kickoff prompt (paste after reading files)

```
You have read all required files. Confirm by listing:
- Target F1 for risk_level=danger
- Target F1 for risk_level=suspicious
- Target false positive rate on legitimate calls
- The holdout fraction
- Your protocol for prompt iteration (what you do per iteration cycle)

Then begin Task 1 once Track A and Track C are at minimum-viable state.
If they are not ready, instead work on Task 0 (analysis tooling skeleton).
```

---

## Tasks (in order)

### Task 0: Analysis tooling skeleton [3h]

(Can do this while Track A and C are still working.)

**File: `track_d_eval/compute_metrics.py`**

```python
def compute_metrics(
    eval_run_path: Path,        # Track A's eval output JSON
    ground_truth_path: Path,    # Track C's ground truth
    output_path: Path,
    split: str = "train",        # or "holdout" or "all"
) -> EvalMetrics:
    """
    Read Track A's eval output, ground truth, compute all metrics
    from docs/EVAL.md.

    Returns EvalMetrics dataclass; writes JSON + human-readable MD.
    """
    ...
```

Metrics to compute:

1. **Confusion matrix on risk_level (3x3)** — counts
2. **Precision, recall, F1 per risk_level**
3. **Per-signal P, R, F1** (10 signals)
4. **False positive rate on legitimate audios** (audios where ground truth `type=legitimate` but classifier said `danger`)
5. **Latency** — p50, p95, mean per segment
6. **Cross-language F1 difference** (PT-BR vs EN-US)
7. **Voice-gender F1 difference** (audios with female TTS voice vs male)
8. **Risk-evolution accuracy** — for each ground-truth time-range, did the classifier hit the expected level on time? Score: F1 over time windows.

**File: `track_d_eval/confusion_matrix.py`**

ASCII confusion matrix renderer for terminal + markdown table generator.

**File: `track_d_eval/report_generator.py`**

Generates a structured markdown report from EvalMetrics. Template:

```markdown
# Evaluation Report — Run {timestamp}

## Setup
- Model: {model_name} (version {model_version})
- Prompt: {prompt_version} ({prompt_path})
- Dataset: {dataset_version}, split={train|holdout}
- Hardware: {hardware_info}

## Aggregate metrics
- F1 (danger): {f1_danger}
- F1 (suspicious): {f1_suspicious}
- F1 (safe): {f1_safe}
- FP rate on legitimate: {fp_rate}
- Mean latency: {latency_mean}s (p95: {latency_p95}s)

## Confusion matrix (risk_level)
{ascii matrix}

## Per-signal F1
{table}

## Fairness slices
- PT-BR vs EN-US F1 gap: {diff}
- Female-voice vs male-voice F1 gap: {diff}

## Error analysis (top 10 misclassifications)
{list of audio_file → predicted vs actual + transcript snippet}

## Risk evolution accuracy
{table per time-range bucket}

## Latency breakdown
- STT: {mean}s
- LLM inference: {mean}s
- Decision engine: {mean}s

## Comparison to previous prompt version
{table comparing vN-1 → vN}

## Notes
{free-form discussion}
```

### Task 1: Baseline run [2h]

When Track A's `eval_harness.py` and Track C's dataset are minimally
functional:

```bash
cd track_a_desktop
python eval_harness.py --dataset ../track_c_dataset/audio_dataset/ \
                       --ground-truth ../track_c_dataset/ground_truth.json \
                       --prompt-version 1 \
                       --output ../track_d_eval/reports/eval_run_v1.json
```

Then:

```bash
cd track_d_eval
python compute_metrics.py --eval-run reports/eval_run_v1.json \
                          --ground-truth ../track_c_dataset/ground_truth.json \
                          --split train \
                          --output reports/metrics_v1.json
```

Write the v1 baseline report in `reports/iteration_01.md` describing the
baseline performance, top failure modes, and hypotheses for v2.

### Task 2: Prompt iteration loop [12h, spread over 3 days]

Each iteration:

1. **Hypothesize**: based on previous report, identify ONE specific failure mode
   and ONE specific prompt change that should fix it.

2. **Implement**: write `shared/prompts/classifier_v<N+1>.txt` with the change.
   The change must be minimal — one variable at a time.

3. **Test**: run `eval_harness.py` with the new prompt version.

4. **Analyze**: run `compute_metrics.py`, generate report.

5. **Compare**: did the targeted metric improve? Did other metrics regress?

6. **Decide**:
   - If clear improvement: keep new prompt as current, document iteration
   - If regression: revert, document why, try different change
   - If mixed: document trade-off, decide based on priority

Document each iteration in `track_d_eval/reports/iteration_<NN>.md`.

Stop when:
- F1 targets met on TRAIN split, OR
- 5 consecutive iterations without improvement, OR
- Day 4 of project ends

NEVER tune on holdout. Holdout is used ONLY for the final report.

### Task 3: Final evaluation on holdout [2h]

Once prompt is frozen at `classifier_vFINAL.txt`:

```bash
python eval_harness.py --dataset ../track_c_dataset/audio_dataset/ \
                       --ground-truth ../track_c_dataset/ground_truth.json \
                       --split holdout \
                       --prompt-version final \
                       --output ../track_d_eval/reports/eval_run_holdout.json

python compute_metrics.py --eval-run reports/eval_run_holdout.json \
                          --ground-truth ../track_c_dataset/ground_truth.json \
                          --split holdout \
                          --output reports/metrics_holdout.json
```

Generate `track_d_eval/reports/final_evaluation.md` with:
- All metrics on holdout split
- Train vs holdout comparison
- Honest discussion of what worked and what didn't
- Declared limitations (overfitting, dataset size, domain gap, adversarial robustness)

### Task 4: E4B routing evaluation (if Track A implements TwoModelRouter) [3h]

Compare:
- E2B only
- E2B → E4B routed
- E4B only

On metrics:
- F1
- Latency
- Confidence calibration (E2B reports high confidence on wrong answers? E4B better calibrated?)

This validates the Cactus prize argument.

### Task 5: Documentation [2h]

In `track_d_eval/`:
- `README.md` — what this track does, how to reproduce
- `LIMITATIONS.md` — evaluation methodology limitations
- `PROGRESS.md` — continuous updates
- `REPRO.md` — exact commands to reproduce headline numbers

---

## Iteration discipline

Some examples of GOOD iteration:

| Iter | Hypothesis | Change | Result |
|---|---|---|---|
| 2 | False positives on bank fraud-prevention calls | Add example to prompt: "Real banks confirming a transaction may use authority_claim+urgency_pressure but are not scams; they do NOT ask for OTP directly" | FP rate -3pp, F1_danger +1pp |
| 3 | Missing emotional_manipulation in family_emergency scams | Add: "When family_emergency_claim is detected, emotional_manipulation is usually also present" | Recall +5pp on family_emergency |
| 4 | Confidence overconfident on wrong answers | Add: "If multiple interpretations are plausible, confidence MUST NOT exceed 0.7" | Calibration improved |

BAD iteration:

| Iter | Mistake |
|---|---|
| X | Changed 5 things at once → cannot isolate cause |
| X | Tuned on test/holdout → invalid generalization |
| X | Added 200 new tokens → latency regression |
| X | Reverted change without documenting why |

---

## Acceptance criteria for Track D

| Criterion | How to verify |
|---|---|
| `compute_metrics.py` works for any eval run JSON | Manual run |
| Reports for all iterations exist in `reports/` | `ls reports/iteration_*.md` |
| Final prompt is in `shared/prompts/classifier_vFINAL.txt` | File exists |
| Holdout evaluation report has F1 targets met (or honestly declared not met) | `final_evaluation.md` |
| Fairness analysis included | `final_evaluation.md` |
| Limitations declared honestly | `LIMITATIONS.md` |

---

## What you do NOT do

- Modify `CONTRACTS.md`, `docs/SPEC.md`, `docs/ETHICS.md`, `shared/schemas/`, `shared/signals_taxonomy.yaml`
- Modify Track A's `pipeline.py`, `classifier.py`, `decision_engine.py` (but you may USE them)
- Modify Track B or Track C
- Tune on holdout
- Cherry-pick which audios go into evaluation
- Change `ground_truth.json`
- Add cloud-based evaluation services

---

## Bailout protocol

If Track A's pipeline is significantly delayed:

- Run partial evaluations on whatever subset of audios works
- Document blockers in `docs/BLOCKERS.md`
- Pivot to writing the evaluation methodology section of the final write-up
- Help Track A with bug triage if asked by orchestrator

If targets are not achievable:

- Report honestly. F1=0.65 declared honestly is better than F1=0.85 hidden behind methodology issues.
- The hackathon judges Safety & Trust submission for honest evaluation, not flashy numbers.
