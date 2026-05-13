# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

from __future__ import annotations

from confusion_matrix import build_confusion_matrix, render_markdown_matrix


def test_confusion_matrix_rendering() -> None:
    matrix = build_confusion_matrix(
        [
            {"expected_risk": "safe", "predicted_risk": "safe"},
            {"expected_risk": "danger", "predicted_risk": "suspicious"},
        ]
    )

    assert matrix["safe"]["safe"] == 1
    assert matrix["danger"]["suspicious"] == 1
    assert "actual \\ predicted" in render_markdown_matrix(matrix)
