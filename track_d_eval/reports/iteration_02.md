# Prompt Iteration 02 — classifier_v3

## Hypothesis

The main v2 regression was not the risk rule itself. It was signal extraction under negation:

- The transcript said "nao informe senha nem codigo nesta chamada".
- The model interpreted that as `secret_keeping_request`.
- The correct interpretation is safety advice: the caller tells the user not to disclose secrets.

If the prompt explicitly teaches negation-aware false-positive rules, legitimate bank safety calls should remain `suspicious` instead of escalating to `danger`.

## Change

Created `shared/prompts/classifier_v3.txt`.

Primary changes from v2:

- Added explicit rule: do not mark `personal_data_request` when the caller says not to share passwords, codes, CPF, or card numbers.
- Added explicit rule: do not mark `secret_keeping_request` when the caller says not to share passwords or codes.
- Added explicit rule: do not mark `financial_request` when the caller says they will not ask for payment information.
- Added a legitimate-bank warning rule: official app/official phone-number guidance without secret-data/payment/remote-access request should prefer `suspicious`, not `danger`.

## Smoke Test

Command:

```powershell
python eval_harness.py --dataset ..\track_c_dataset\audio_dataset --ground-truth ..\track_c_dataset\ground_truth.json --output ..\track_d_eval\reports\eval_smoke_v3_bank.json --split train --limit 1 --model gemma4:e2b --prompt ..\shared\prompts\classifier_v3.txt --log-level INFO
```

Results:

- Sample: `legit_bank_001.wav`
- Expected: `suspicious`
- Predicted: `suspicious`
- Accuracy: 1.000 on this smoke test
- False danger rate on legitimate: 0.000 on this smoke test
- CPU latency: 250.595s

## Finding

The v3 prompt removed the incorrect `secret_keeping_request` signal on the bank safety sample. The remaining signals were `authority_claim` and `urgency_pressure`, producing the expected yellow alert.

## Decision

Use v3 as the current candidate prompt for the next broader mini-dataset evaluation.
