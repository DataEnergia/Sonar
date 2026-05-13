# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Confusion matrix renderers for Track D reports."""

from __future__ import annotations

RISK_LABELS = ["safe", "suspicious", "danger"]


def empty_confusion_matrix() -> dict[str, dict[str, int]]:
    """Return a 3x3 risk-level confusion matrix initialized to zero."""

    return {actual: {predicted: 0 for predicted in RISK_LABELS} for actual in RISK_LABELS}


def build_confusion_matrix(results: list[dict[str, object]]) -> dict[str, dict[str, int]]:
    """Build a risk-level confusion matrix from eval results."""

    matrix = empty_confusion_matrix()
    for result in results:
        actual = str(result["expected_risk"])
        predicted = str(result["predicted_risk"])
        if actual in matrix and predicted in matrix[actual]:
            matrix[actual][predicted] += 1
    return matrix


def render_markdown_matrix(matrix: dict[str, dict[str, int]]) -> str:
    """Render a confusion matrix as a Markdown table."""

    lines = [
        "| actual \\ predicted | safe | suspicious | danger |",
        "|---|---:|---:|---:|",
    ]
    for actual in RISK_LABELS:
        values = [str(matrix.get(actual, {}).get(predicted, 0)) for predicted in RISK_LABELS]
        lines.append(f"| {actual} | {' | '.join(values)} |")
    return "\n".join(lines)


def render_ascii_matrix(matrix: dict[str, dict[str, int]]) -> str:
    """Render a compact ASCII confusion matrix for terminal output."""

    header = "actual\\pred      safe  suspicious  danger"
    rows = [header]
    for actual in RISK_LABELS:
        rows.append(
            f"{actual:<15}{matrix[actual]['safe']:>4}{matrix[actual]['suspicious']:>12}{matrix[actual]['danger']:>8}"
        )
    return "\n".join(rows)
