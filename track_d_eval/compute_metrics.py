# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Compute Track D metrics from Track A eval_harness output."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from confusion_matrix import RISK_LABELS, build_confusion_matrix
from report_generator import render_report


def compute_metrics(
    eval_run_path: Path,
    ground_truth_path: Path,
    output_path: Path,
    split: str = "train",
) -> dict[str, Any]:
    """Read an eval run and write JSON plus Markdown metrics reports."""

    eval_run = json.loads(eval_run_path.read_text(encoding="utf-8"))
    ground_truth = json.loads(ground_truth_path.read_text(encoding="utf-8"))
    valid_audio_files = _audio_files_for_split(ground_truth, split)
    results = [
        result for result in eval_run.get("results", [])
        if split == "all" or result.get("audio_file") in valid_audio_files
    ]
    evaluated = [result for result in results if result.get("predicted_risk") in RISK_LABELS]
    metrics = {
        "version": "0.1",
        "eval_run_path": str(eval_run_path),
        "ground_truth_path": str(ground_truth_path),
        "split": split,
        "aggregate": _aggregate_metrics(results, evaluated),
        "confusion_matrix": build_confusion_matrix(evaluated),
        "per_risk": {label: _precision_recall_f1(evaluated, label, "expected_risk", "predicted_risk") for label in RISK_LABELS},
        "per_signal": _per_signal_metrics(evaluated),
        "latency_seconds": _latency_summary([float(result["latency_seconds"]) for result in evaluated]),
        "fairness": _fairness_metrics(evaluated),
        "results": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    output_path.with_suffix(".md").write_text(render_report(metrics, eval_run, split), encoding="utf-8")
    return metrics


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute Track D metrics from eval run JSON.")
    parser.add_argument("--eval-run", required=True, type=Path)
    parser.add_argument("--ground-truth", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--split", default="train", choices=["train", "holdout", "all"])
    args = parser.parse_args()
    compute_metrics(args.eval_run, args.ground_truth, args.output, args.split)
    return 0


def _audio_files_for_split(ground_truth: dict[str, Any], split: str) -> set[str]:
    if split == "all":
        return {sample["audio_file"] for sample in ground_truth.get("samples", [])}
    return {sample["audio_file"] for sample in ground_truth.get("samples", []) if sample.get("split") == split}


def _aggregate_metrics(results: list[dict[str, Any]], evaluated: list[dict[str, Any]]) -> dict[str, float | int]:
    correct = sum(1 for result in evaluated if result.get("correct_risk"))
    legitimate = [result for result in evaluated if result.get("type") == "legitimate"]
    false_danger = sum(1 for result in legitimate if result.get("predicted_risk") == "danger")
    return {
        "total_samples": len(results),
        "evaluated_samples": len(evaluated),
        "error_count": len(results) - len(evaluated),
        "accuracy": correct / len(evaluated) if evaluated else 0.0,
        "false_danger_rate_on_legitimate": false_danger / len(legitimate) if legitimate else 0.0,
    }


def _precision_recall_f1(
    results: list[dict[str, Any]],
    label: str,
    expected_key: str,
    predicted_key: str,
) -> dict[str, float]:
    true_positive = sum(1 for result in results if result.get(expected_key) == label and result.get(predicted_key) == label)
    false_positive = sum(1 for result in results if result.get(expected_key) != label and result.get(predicted_key) == label)
    false_negative = sum(1 for result in results if result.get(expected_key) == label and result.get(predicted_key) != label)
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def _per_signal_metrics(results: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    labels = sorted({signal for result in results for signal in result.get("expected_signals", []) + result.get("predicted_signals", [])})
    metrics: dict[str, dict[str, float]] = {}
    for label in labels:
        projected = [
            {
                "expected": label if label in result.get("expected_signals", []) else "absent",
                "predicted": label if label in result.get("predicted_signals", []) else "absent",
            }
            for result in results
        ]
        metrics[label] = _precision_recall_f1(projected, label, "expected", "predicted")
    return metrics


def _latency_summary(latencies: list[float]) -> dict[str, float]:
    if not latencies:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0, "max": 0.0}
    ordered = sorted(latencies)
    return {
        "mean": sum(ordered) / len(ordered),
        "p50": _percentile(ordered, 0.50),
        "p95": _percentile(ordered, 0.95),
        "max": max(ordered),
    }


def _fairness_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
    by_language = {language: [result for result in results if result.get("language") == language] for language in ["pt-BR", "en-US"]}
    danger_f1_by_language = {
        language: _precision_recall_f1(items, "danger", "expected_risk", "predicted_risk")["f1"]
        for language, items in by_language.items()
    }
    return {
        "danger_f1_by_language": danger_f1_by_language,
        "pt_en_danger_f1_gap": abs(danger_f1_by_language["pt-BR"] - danger_f1_by_language["en-US"]),
    }


def _percentile(ordered: list[float], percentile: float) -> float:
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * percentile)))
    return ordered[index]


if __name__ == "__main__":
    raise SystemExit(main())
