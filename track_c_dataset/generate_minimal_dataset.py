# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Generate a minimal local dataset for Track A evaluation smoke tests.

This is not the final TTS dataset. It creates 16 kHz mono WAV placeholders and
sidecar transcripts so the desktop pipeline can run deterministically offline.
"""

from __future__ import annotations

import argparse
import math
import re
import struct
import wave
from pathlib import Path
from typing import Any

import yaml

from build_ground_truth import build_ground_truth

SAMPLE_RATE = 16_000


def generate_minimal_dataset(
    scenarios_dir: Path,
    output_dir: Path,
    ground_truth_path: Path,
    seed: int = 42,
) -> None:
    """Create WAV placeholders, transcript sidecars, and ground truth."""

    output_dir.mkdir(parents=True, exist_ok=True)
    for scenario_path in sorted(scenarios_dir.glob("*.yaml")):
        scenario = yaml.safe_load(scenario_path.read_text(encoding="utf-8"))
        scenario_id = scenario["id"]
        duration_seconds = int(scenario.get("duration_target_seconds", 10))
        transcript = _plain_transcript(scenario["transcript"])
        _write_placeholder_wav(output_dir / f"{scenario_id}.wav", duration_seconds)
        (output_dir / f"{scenario_id}.txt").write_text(transcript, encoding="utf-8")
    build_ground_truth(scenarios_dir, output_dir, ground_truth_path, seed=seed)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate minimal local Track C dataset")
    parser.add_argument("--scenarios", type=Path, default=Path("scenarios"))
    parser.add_argument("--output", type=Path, default=Path("audio_dataset"))
    parser.add_argument("--ground-truth", type=Path, default=Path("ground_truth.json"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate_minimal_dataset(args.scenarios, args.output, args.ground_truth, args.seed)
    return 0


def _plain_transcript(transcript: str) -> str:
    lines = []
    for line in transcript.splitlines():
        clean = re.sub(r"^\[[^\]]+\]\s*", "", line.strip())
        if clean:
            lines.append(clean)
    return " ".join(lines)


def _write_placeholder_wav(audio_path: Path, duration_seconds: int) -> None:
    sample_count = SAMPLE_RATE * duration_seconds
    with wave.open(str(audio_path), "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for index in range(sample_count):
            tone = int(350 * math.sin(2 * math.pi * 220 * index / SAMPLE_RATE))
            frames.extend(struct.pack("<h", tone))
        wav_file.writeframes(bytes(frames))


if __name__ == "__main__":
    raise SystemExit(main())
