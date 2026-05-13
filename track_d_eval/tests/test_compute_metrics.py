# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

from __future__ import annotations

import json
from pathlib import Path

from compute_metrics import compute_metrics


def test_compute_metrics_filters_split_and_writes_reports(tmp_path: Path) -> None:
    eval_run_path = tmp_path / "eval.json"
    ground_truth_path = tmp_path / "ground_truth.json"
    output_path = tmp_path / "metrics.json"
    eval_run_path.write_text(
        json.dumps(
            {
                "generated_at": "2026-05-13T00:00:00Z",
                "model_name": "gemma4:e2b",
                "prompt_path": "classifier_v3.txt",
                "dataset_dir": "audio_dataset",
                "results": [
                    {
                        "audio_file": "a.wav",
                        "type": "scam",
                        "language": "pt-BR",
                        "expected_risk": "danger",
                        "predicted_risk": "danger",
                        "expected_signals": ["financial_request"],
                        "predicted_signals": ["financial_request"],
                        "correct_risk": True,
                        "latency_seconds": 2.0,
                    },
                    {
                        "audio_file": "b.wav",
                        "type": "legitimate",
                        "language": "en-US",
                        "expected_risk": "safe",
                        "predicted_risk": "danger",
                        "expected_signals": [],
                        "predicted_signals": ["authority_claim"],
                        "correct_risk": False,
                        "latency_seconds": 4.0,
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    ground_truth_path.write_text(
        json.dumps(
            {
                "samples": [
                    {"audio_file": "a.wav", "split": "train"},
                    {"audio_file": "b.wav", "split": "holdout"},
                ]
            }
        ),
        encoding="utf-8",
    )

    metrics = compute_metrics(eval_run_path, ground_truth_path, output_path, split="train")

    assert metrics["aggregate"]["accuracy"] == 1.0
    assert metrics["aggregate"]["total_samples"] == 1
    assert metrics["per_risk"]["danger"]["f1"] == 1.0
    assert output_path.exists()
    assert output_path.with_suffix(".md").exists()
