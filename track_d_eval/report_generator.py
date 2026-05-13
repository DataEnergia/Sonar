# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Markdown report generation for Track D metrics."""

from __future__ import annotations

from typing import Any

from confusion_matrix import RISK_LABELS, render_markdown_matrix


def render_report(metrics: dict[str, Any], eval_run: dict[str, Any], split: str) -> str:
    """Render a human-readable evaluation report."""

    aggregate = metrics["aggregate"]
    per_risk = metrics["per_risk"]
    latency = metrics["latency_seconds"]
    lines = [
        f"# Evaluation Metrics — {eval_run.get('generated_at', 'unknown')}",
        "",
        "## Setup",
        f"- Model: `{eval_run.get('model_name', 'unknown')}`",
        f"- Prompt: `{eval_run.get('prompt_path') or 'default'}`",
        f"- Dataset: `{eval_run.get('dataset_dir', 'unknown')}`",
        f"- Split: `{split}`",
        "",
        "## Aggregate Metrics",
        f"- Samples evaluated: {aggregate['evaluated_samples']} / {aggregate['total_samples']}",
        f"- Accuracy: {aggregate['accuracy']:.3f}",
        f"- F1 danger: {per_risk['danger']['f1']:.3f}",
        f"- F1 suspicious: {per_risk['suspicious']['f1']:.3f}",
        f"- False danger rate on legitimate: {aggregate['false_danger_rate_on_legitimate']:.3f}",
        f"- Mean latency: {latency['mean']:.3f}s; p95: {latency['p95']:.3f}s",
        "",
        "## Confusion Matrix",
        render_markdown_matrix(metrics["confusion_matrix"]),
        "",
        "## Per-Risk Metrics",
        "| Risk | Precision | Recall | F1 |",
        "|---|---:|---:|---:|",
    ]
    for risk in RISK_LABELS:
        item = per_risk[risk]
        lines.append(f"| {risk} | {item['precision']:.3f} | {item['recall']:.3f} | {item['f1']:.3f} |")
    lines.extend(["", "## Per-Signal Metrics", "| Signal | Precision | Recall | F1 |", "|---|---:|---:|---:|"])
    for signal, item in sorted(metrics["per_signal"].items()):
        lines.append(f"| {signal} | {item['precision']:.3f} | {item['recall']:.3f} | {item['f1']:.3f} |")
    lines.extend(["", "## Error Analysis"])
    errors = [result for result in metrics["results"] if not result.get("correct_risk")]
    if not errors:
        lines.append("No risk-level misclassifications in this split.")
    else:
        for result in errors[:10]:
            lines.append(
                f"- `{result['audio_file']}`: expected `{result['expected_risk']}`, predicted `{result['predicted_risk']}`"
            )
    lines.extend(["", "## Notes", "Synthetic mini-dataset results are smoke tests, not final benchmark claims."])
    return "\n".join(lines) + "\n"
