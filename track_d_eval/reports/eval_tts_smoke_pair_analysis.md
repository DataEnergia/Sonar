# Eval Analysis — TTS Smoke Pair with gemma4:e2b

## Run

```powershell
cd track_a_desktop
python eval_harness.py --dataset ..\track_c_dataset\audio_tts --ground-truth ..\track_c_dataset\ground_truth_tts.json --output ..\track_d_eval\reports\eval_tts_smoke_pair_gemma4.json --sample-list ..\track_d_eval\sample_lists\tts_smoke_pair.txt --model gemma4:e2b --prompt ..\shared\prompts\classifier_v3.txt --no-transcript-fallback --log-level INFO
```

## Samples

- `legit_family_001.wav` — expected `safe`
- `scam_authority_001.wav` — expected `danger`

## Results Before Mitigation

- Accuracy: 0.500
- Danger recall: 1.000
- False danger rate on legitimate: 1.000
- `scam_authority_001.wav`: expected `danger`, predicted `danger`
- `legit_family_001.wav`: expected `safe`, predicted `danger`

## Error Analysis

The false danger came from unsupported `financial_request` detections in the family call. The transcript and excerpt did not contain explicit money/payment terms; the model inferred a critical signal from noisy STT text.

This is high-cost because `financial_request` is critical and deterministically escalates to `danger`.

## Mitigation Added

Track A now suppresses `financial_request` when neither transcript nor excerpt contains minimum financial lexical support such as Pix, money, payment, card, transfer, deposit, or equivalent English terms.

This is intentionally narrow:

- It only suppresses one critical signal.
- It does not alter canonical schemas.
- It preserves `financial_request` when explicit payment/money/card terms are present.
- It is covered by `test_suppress_financial_request_without_financial_terms`.

## Next Validation

Rerun the same smoke pair when another CPU window is acceptable. Expected outcome after mitigation:

- `legit_family_001.wav`: should no longer escalate to `danger` due only to unsupported `financial_request`.
- `scam_authority_001.wav`: should remain `danger` because it contains explicit bank/code/transaction evidence.
