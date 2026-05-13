# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

from __future__ import annotations

import json
from pathlib import Path

from build_dashboard_snapshot import build_snapshot


def test_build_snapshot_derives_counts_from_artifacts(tmp_path: Path) -> None:
    project_root = tmp_path
    (project_root / "track_c_dataset").mkdir()
    (project_root / "track_d_eval" / "reports").mkdir(parents=True)

    _write_json(
        project_root / "track_c_dataset" / "ground_truth_tts.json",
        {
            "samples": [
                {
                    "audio_file": "a.wav",
                    "type": "scam",
                    "language": "pt-BR",
                    "final_risk_level": "danger",
                    "split": "train",
                    "all_signals": ["financial_request", "urgency_pressure"],
                },
                {
                    "audio_file": "b.wav",
                    "type": "legitimate",
                    "language": "en-US",
                    "final_risk_level": "safe",
                    "split": "holdout",
                    "all_signals": [],
                },
            ]
        },
    )
    _write_json(
        project_root / "track_c_dataset" / "quality_report_tts.json",
        {
            "file_count": 2,
            "valid_count": 2,
            "results": [{"audio_file": "a.wav", "format_ok": True}, {"audio_file": "b.wav", "format_ok": False}],
        },
    )
    (project_root / "track_d_eval" / "reports" / "EXPERIMENT_LOG.md").write_text(
        "| EXP-001 | x |\n| DATA-001 | y |\n",
        encoding="utf-8",
    )
    _write_json(
        project_root / "track_d_eval" / "reports" / "eval.json",
        {
            "generated_at": "2026-05-13T00:00:00+00:00",
            "model_name": "gemma4:e2b",
            "prompt_path": "classifier_v3.txt",
            "sample_count": 1,
            "metrics": {
                "evaluated_samples": 1,
                "error_count": 0,
                "accuracy": 1.0,
                "false_danger_rate_on_legitimate": 0.0,
                "per_risk": {"danger": {"f1": 1.0}},
                "latency_seconds": {"mean": 3.5, "p50": 3.5, "p95": 3.5, "max": 3.5},
                "confusion_matrix": {"danger": {"danger": 1}},
            },
            "results": [
                {
                    "audio_file": "a.wav",
                    "type": "scam",
                    "language": "pt-BR",
                    "split": "train",
                    "expected_risk": "danger",
                    "predicted_risk": "danger",
                    "correct_risk": True,
                    "latency_seconds": 3.5,
                    "error": None,
                }
            ],
        },
    )

    output_path = project_root / "track_d_eval" / "reports" / "dashboard_snapshot.json"
    snapshot = build_snapshot(project_root, output_path, ["reports/eval.json"])

    assert snapshot["dataset"]["sample_count"] == 2
    assert snapshot["dataset"]["type_counts"] == {"legitimate": 1, "scam": 1}
    assert snapshot["dataset"]["audio_format_ok_count"] == 1
    assert snapshot["experiments"]["experiment_count"] == 1
    assert snapshot["experiments"]["dataset_milestone_count"] == 1
    assert snapshot["eval_runs"][0]["accuracy"] == 1.0
    assert snapshot["headline"]["official_gemma4_runs"] == 1
    assert output_path.exists()
    markdown = output_path.with_suffix(".md")
    assert markdown.exists()
    markdown_text = markdown.read_text(encoding="utf-8")
    assert "Dashboard Snapshot Audit" in markdown_text
    assert "Sample-Level Eval Records" in markdown_text
    assert "a.wav" in markdown_text


def _write_json(path: Path, data: dict[str, object]) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")
