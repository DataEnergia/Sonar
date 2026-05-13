# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Build auditable dashboard snapshots from repository artifacts."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


DEFAULT_EVAL_FILES = [
    "reports/eval_smoke_v3_bank.json",
    "reports/eval_dev_gemma3_1b.json",
    "reports/eval_tts_smoke_pair_gemma4.json",
    "reports/eval_tts_smoke_pair_after_mitigations.json",
]


def build_snapshot(
    project_root: Path,
    output_path: Path,
    eval_files: list[str] | None = None,
    markdown_path: Path | None = None,
) -> dict[str, Any]:
    """Build dashboard data snapshots from real repository artifacts."""

    eval_files = eval_files or DEFAULT_EVAL_FILES
    ground_truth_path = project_root / "track_c_dataset" / "ground_truth_tts.json"
    quality_report_path = project_root / "track_c_dataset" / "quality_report_tts.json"
    experiment_log_path = project_root / "track_d_eval" / "reports" / "EXPERIMENT_LOG.md"

    ground_truth = _read_json(ground_truth_path)
    quality_report = _read_json(quality_report_path)
    eval_runs = [_summarize_eval_run(project_root / "track_d_eval" / path, project_root) for path in eval_files]

    snapshot = {
        "version": "0.1",
        "generated_at": datetime.now(UTC).isoformat(),
        "sources": {
            "ground_truth": _rel(ground_truth_path, project_root),
            "quality_report": _rel(quality_report_path, project_root),
            "experiment_log": _rel(experiment_log_path, project_root),
            "eval_runs": [_rel(project_root / "track_d_eval" / path, project_root) for path in eval_files],
        },
        "dataset": _summarize_dataset(ground_truth, quality_report),
        "experiments": _summarize_experiments(experiment_log_path),
        "eval_runs": eval_runs,
        "headline": _headline(eval_runs, quality_report),
        "methodology_notes": [
            "Metrics are internal validation signals, not final benchmark claims.",
            "gemma3:1b runs are development-only and must not be mixed with official gemma4:e2b metrics.",
            "Synthetic TTS validates the pipeline under controlled local conditions; it is not a substitute for human call audio.",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    markdown_path = markdown_path or output_path.with_suffix(".md")
    markdown_path.write_text(render_markdown(snapshot), encoding="utf-8")
    return snapshot


def main() -> int:
    parser = argparse.ArgumentParser(description="Build dashboard_snapshot.json from repository artifacts")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("reports/dashboard_snapshot.json"))
    parser.add_argument("--markdown-output", type=Path, default=None)
    parser.add_argument("--eval", action="append", default=None, help="Eval JSON path relative to track_d_eval")
    args = parser.parse_args()

    project_root = args.project_root.resolve()
    output_path = args.output if args.output.is_absolute() else Path(__file__).resolve().parent / args.output
    markdown_path = None
    if args.markdown_output is not None:
        markdown_path = args.markdown_output if args.markdown_output.is_absolute() else Path(__file__).resolve().parent / args.markdown_output
    build_snapshot(project_root, output_path, args.eval, markdown_path)
    return 0


def render_markdown(snapshot: dict[str, Any]) -> str:
    """Render a human-readable Markdown audit report from a snapshot."""

    dataset = snapshot["dataset"]
    headline = snapshot["headline"]
    experiments = snapshot["experiments"]
    lines = [
        "# Dashboard Snapshot Audit",
        "",
        f"Generated at: `{snapshot['generated_at']}`",
        "",
        "## Sources",
        "",
        f"- Ground truth: `{snapshot['sources']['ground_truth']}`",
        f"- Quality report: `{snapshot['sources']['quality_report']}`",
        f"- Experiment log: `{snapshot['sources']['experiment_log']}`",
        "- Eval runs:",
    ]
    lines.extend(f"  - `{path}`" for path in snapshot["sources"]["eval_runs"])
    lines.extend(
        [
            "",
            "## Headline",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Audio quality | {headline['audio_quality']} |",
            f"| Official gemma4 runs indexed | {headline['official_gemma4_runs']} |",
            f"| Eval runs indexed | {headline['eval_runs_indexed']} |",
            f"| Max mean latency seconds | {_fmt(headline['max_mean_latency_seconds'])} |",
            "",
            "## Dataset",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Samples | {dataset['sample_count']} |",
            f"| Audio files | {dataset['audio_file_count']} |",
            f"| Valid audio | {dataset['audio_valid_count']} |",
            f"| Format OK | {dataset['audio_format_ok_count']} |",
            "",
            "### Dataset Counts",
            "",
            _counter_table("Type", dataset["type_counts"]),
            "",
            _counter_table("Language", dataset["language_counts"]),
            "",
            _counter_table("Risk", dataset["risk_counts"]),
            "",
            _counter_table("Split", dataset["split_counts"]),
            "",
            _counter_table("Signal", dataset["signal_counts"]),
            "",
            "## Experiments",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Experiment rows | {experiments['experiment_count']} |",
            f"| Dataset milestones | {experiments['dataset_milestone_count']} |",
            "",
            "## Eval Runs",
            "",
            "| File | Model | N | Accuracy | F1 danger | False danger legit | Mean latency | Total latency |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for run in snapshot["eval_runs"]:
        latency = run["latency_seconds"]
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{run['file']}`",
                    f"`{run['model_name']}`",
                    str(run["sample_count"]),
                    _fmt(run["accuracy"]),
                    _fmt(run["f1_danger"]),
                    _fmt(run["false_danger_rate_on_legitimate"]),
                    _fmt(latency["mean"]),
                    _fmt(latency["sum"]),
                ]
            )
            + " |"
        )

    lines.extend(["", "## Sample-Level Eval Records", ""])
    for run in snapshot["eval_runs"]:
        lines.extend(
            [
                f"### `{run['file']}`",
                "",
                "| Audio | Split | Language | Type | Expected | Predicted | Correct | Latency | Error |",
                "|---|---|---|---|---|---|---:|---:|---|",
            ]
        )
        for sample in run["samples"]:
            lines.append(
                "| "
                + " | ".join(
                    [
                        str(sample["audio_file"]),
                        str(sample["split"]),
                        str(sample["language"]),
                        str(sample["type"]),
                        str(sample["expected_risk"]),
                        str(sample["predicted_risk"]),
                        str(sample["correct_risk"]),
                        _fmt(sample["latency_seconds"]),
                        str(sample["error"]),
                    ]
                )
                + " |"
            )
        lines.append("")

    lines.extend(["## Methodology Notes", ""])
    lines.extend(f"- {note}" for note in snapshot["methodology_notes"])
    lines.append("")
    return "\n".join(lines)


def _summarize_dataset(ground_truth: dict[str, Any], quality_report: dict[str, Any]) -> dict[str, Any]:
    samples = ground_truth.get("samples", [])
    by_type = Counter(sample.get("type", "unknown") for sample in samples)
    by_language = Counter(sample.get("language", "unknown") for sample in samples)
    by_risk = Counter(sample.get("final_risk_level", "unknown") for sample in samples)
    by_split = Counter(sample.get("split", "unknown") for sample in samples)
    signal_counts: Counter[str] = Counter()
    for sample in samples:
        signal_counts.update(sample.get("all_signals", []))

    quality_results = quality_report.get("results", [])
    return {
        "sample_count": len(samples),
        "type_counts": dict(sorted(by_type.items())),
        "language_counts": dict(sorted(by_language.items())),
        "risk_counts": dict(sorted(by_risk.items())),
        "split_counts": dict(sorted(by_split.items())),
        "signal_counts": dict(sorted(signal_counts.items())),
        "audio_file_count": quality_report.get("file_count", 0),
        "audio_valid_count": quality_report.get("valid_count", 0),
        "audio_format_ok_count": sum(1 for result in quality_results if result.get("format_ok") is True),
    }


def _summarize_experiments(experiment_log_path: Path) -> dict[str, Any]:
    text = experiment_log_path.read_text(encoding="utf-8")
    experiment_rows = re.findall(r"^\| EXP-\d+ \|", text, flags=re.MULTILINE)
    dataset_rows = re.findall(r"^\| DATA-\d+ \|", text, flags=re.MULTILINE)
    return {
        "experiment_count": len(experiment_rows),
        "dataset_milestone_count": len(dataset_rows),
    }


def _summarize_eval_run(eval_path: Path, project_root: Path) -> dict[str, Any]:
    data = _read_json(eval_path)
    metrics = data.get("metrics", {})
    latency = metrics.get("latency_seconds", {})
    per_risk = metrics.get("per_risk", {})
    results = data.get("results", [])
    return {
        "file": _rel(eval_path, project_root),
        "generated_at": data.get("generated_at"),
        "model_name": data.get("model_name"),
        "prompt_path": data.get("prompt_path"),
        "sample_list_path": data.get("sample_list_path"),
        "transcript_fallback_disabled": data.get("transcript_fallback_disabled"),
        "sample_count": data.get("sample_count", len(results)),
        "evaluated_samples": metrics.get("evaluated_samples"),
        "error_count": metrics.get("error_count"),
        "accuracy": metrics.get("accuracy"),
        "f1_danger": per_risk.get("danger", {}).get("f1"),
        "false_danger_rate_on_legitimate": metrics.get("false_danger_rate_on_legitimate"),
        "latency_seconds": {
            "mean": latency.get("mean"),
            "p50": latency.get("p50"),
            "p95": latency.get("p95"),
            "max": latency.get("max"),
            "sum": round(sum(float(result.get("latency_seconds") or 0.0) for result in results), 3),
        },
        "confusion_matrix": metrics.get("confusion_matrix"),
        "samples": [
            {
                "audio_file": result.get("audio_file"),
                "split": result.get("split"),
                "language": result.get("language"),
                "type": result.get("type"),
                "expected_risk": result.get("expected_risk"),
                "predicted_risk": result.get("predicted_risk"),
                "correct_risk": result.get("correct_risk"),
                "latency_seconds": result.get("latency_seconds"),
                "error": result.get("error"),
            }
            for result in results
        ],
    }


def _headline(eval_runs: list[dict[str, Any]], quality_report: dict[str, Any]) -> dict[str, Any]:
    measured = [run for run in eval_runs if isinstance(run.get("latency_seconds", {}).get("mean"), int | float)]
    max_mean_latency = max((run["latency_seconds"]["mean"] for run in measured), default=None)
    official_runs = [run for run in eval_runs if run.get("model_name") == "gemma4:e2b"]
    return {
        "audio_quality": f"{quality_report.get('valid_count', 0)}/{quality_report.get('file_count', 0)} valid WAV",
        "official_gemma4_runs": len(official_runs),
        "eval_runs_indexed": len(eval_runs),
        "max_mean_latency_seconds": max_mean_latency,
    }


def _counter_table(label: str, values: dict[str, int]) -> str:
    lines = [f"| {label} | Count |", "|---|---:|"]
    lines.extend(f"| `{key}` | {value} |" for key, value in values.items())
    return "\n".join(lines)


def _fmt(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.3f}"
    if value is None:
        return "n/a"
    return str(value)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


if __name__ == "__main__":
    raise SystemExit(main())
