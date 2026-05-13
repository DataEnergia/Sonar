# Prompt Iteration 01 — classifier_v2

## Hypothesis

The baseline failures seen during spikes were mostly contract-following issues:

- `reasoning` sometimes used Portuguese for `language=en-US`.
- `signals_detected` sometimes used objects instead of strings.
- bounded text fields sometimes exceeded schema limits.

`classifier_v2.txt` was created to make the output contract explicit and reinforce bilingual behavior.

## Change

Created `shared/prompts/classifier_v2.txt`.

Primary changes:

- Explicitly requires `signals_detected` as an array of strings only.
- Repeats max lengths for `transcript_excerpt`, `reasoning`, and `suggested_action_for_user`.
- Repeats language rule: `pt-BR` -> Portuguese, `en-US` -> English.
- Keeps the same ten signals and same risk rules.

Track A was updated to accept `--prompt` so prompt versions can be compared without replacing v1.

## Smoke Test

Command:

```powershell
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_smoke_v2_en.json --split train --limit 2 --model gemma4:e2b --prompt ..\shared\prompts\classifier_v2.txt --log-level INFO
```

Results:

- Samples evaluated: 2
- Accuracy: 0.500
- False danger rate on legitimate: 0.500
- Mean latency on CPU: 214.436s

## Findings

Positive:

- The EN-US clinic sample produced English `reasoning` and English `suggested_action_for_user`.
- The output validated without schema errors.

Regression:

- `legit_bank_001` was expected `suspicious` but final state became `danger`.
- The model incorrectly marked `secret_keeping_request` for a safety instruction: "nao informe senha nem codigo nesta chamada".
- This is the opposite of a secrecy request; the caller was warning the user not to disclose credentials.

## Decision

Do not freeze v2 as final. Keep it as a useful contract-following step, but create v3 focused on negation-aware signal detection and legitimate safety instructions.
