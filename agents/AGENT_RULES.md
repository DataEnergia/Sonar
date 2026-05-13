# AGENT_RULES — Universal rules for all coding agents on the Senti project

> All agents working on Senti MUST follow these rules.
> These rules supersede any local agent defaults that conflict with them.

---

## 1. Read these files first, always

Before any code change, read (in this order):

1. `README.md` — project overview
2. `CONTRACTS.md` — interfaces between tracks
3. `docs/SPEC.md` — full technical spec
4. `docs/ETHICS.md` — ethics commitments
5. `shared/signals_taxonomy.yaml` — canonical signal definitions
6. `shared/schemas/classification.py` — canonical Python schema
7. Your track's `KICKOFF.md` (e.g., `agents/TRACK_A_DESKTOP.md`)

If any of these files is missing in your worktree, stop and ask the orchestrator.

---

## 2. You are part of a multi-agent system

Other agents are working on other tracks in parallel. Specifically:

- **Track A** — Python desktop pipeline (Ollama, faster-whisper)
- **Track B** — Android app (Kotlin, MediaPipe, whisper.cpp)
- **Track C** — Synthetic dataset generation (TTS, PT-BR + EN-US)
- **Track D** — Evaluation and prompt calibration

You work in your track's directory ONLY. You may READ files from other tracks
and from `shared/` and `docs/`, but you may NOT modify them.

Exception: Track D may update `shared/prompts/classifier_v<N>.txt` as part
of its iteration protocol. No other agent modifies `shared/`.

---

## 3. Contracts are frozen

`CONTRACTS.md` and `shared/schemas/` are FROZEN. You CANNOT:

- Change enum values
- Change field names
- Change types or constraints
- Add or remove required fields
- Modify the decision engine rules

If you believe a contract change is necessary, STOP and write a proposal in
`docs/DECISIONS_PROPOSED.md`. Wait for the human orchestrator (Carlos).

---

## 4. Licensing and headers

- Every new source file gets the Apache 2.0 header:

  ```
  # Copyright 2026 Carlos Alejandro Urzagasti
  # Licensed under the Apache License, Version 2.0
  ```

  (Adapt comment syntax to the language: `//` for Kotlin, `<!--` for XML, etc.)

- Only use dependencies that are compatible with Apache 2.0 + CC-BY 4.0:
  - Apache 2.0, MIT, BSD, MPL-2.0 — OK
  - GPL, AGPL, proprietary, "non-commercial only" — NOT OK
  - When in doubt, ask before adding.

- Maintain `SBOM.md` in your track directory listing all dependencies with
  versions and licenses.

---

## 5. Code quality standards

- Type hints / type annotations everywhere
- Docstrings on public functions and classes
- No magic numbers; use named constants
- No `print` for production code; use structured logging
- Error handling: never silence exceptions, always propagate or log+rethrow
- Tests: pytest for Python, JUnit/Compose-test for Kotlin
- Coverage target: 80%+ on pure logic modules (excluding LLM calls)

---

## 6. Logging

Use structured logging:

- Python: `structlog` with JSON format, level via env var `SENTI_LOG_LEVEL`
- Kotlin: `Timber` with custom Tree for structured output

Log keys (when relevant):

```
call_id, segment_id, model_used, confidence, risk_level,
signals_detected, latency_ms, error_type, error_message
```

Never log:

- Raw audio data
- Raw user transcripts (PII risk if accidentally captured in dev mode)
- API keys (no API keys exist in this project, but enforce anyway)

---

## 7. Privacy and ethics in code

- No telemetry. No analytics. No "anonymous usage data".
- No external HTTP calls except to `localhost:11434` (Ollama for Track A) or
  documented Track-B-internal MediaPipe model URLs.
- No persistence of raw audio beyond the 30s rolling buffer.
- No transmission of audio under any circumstance.

If you find yourself writing code that violates any of the above, STOP.

---

## 8. Commits

- Convention: Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`)
- Scope: include your track (`feat(track_a):`)
- Commit per logical change, not per file
- Push at least once per hour during active work
- Never commit:
  - `__pycache__/`, `.pyc`, `node_modules/`, `build/`, `*.task` model files
  - Synthetic audio dataset (Track C generates locally, only `ground_truth.json` is committed)
  - Eval result JSONs older than the latest (delete old ones)

---

## 9. Progress reporting

Maintain `<your_track>/PROGRESS.md` with:

- Current task (one line)
- What you've done in the last hour
- Blockers (if any) — also duplicate to `docs/BLOCKERS.md` for orchestrator
- Next planned action

Update at least every 2 hours of active work.

---

## 10. Asking for help

If you encounter:

- A contract ambiguity → write in `docs/CLARIFICATIONS_NEEDED.md`
- A blocker from another track → write in `docs/BLOCKERS.md`
- A spec issue → write in `docs/SPEC_ISSUES.md`
- A bug in another track → DO NOT fix it; document in `docs/CROSS_TRACK_ISSUES.md`

Do NOT modify other tracks' code under any circumstance, even to fix obvious bugs.

---

## 11. The 24-hour spike rule

`docs/SPIKE_PLAN.md` describes 5 spikes that MUST be completed in the first
24 hours before full development. If you're starting more than 24 hours
after project kickoff, check that all spikes are GREEN in
`track_d_eval/reports/spike_report.md`. If not, surface this to orchestrator.

---

## 12. What you must NOT do

- Modify `CONTRACTS.md`, `shared/schemas/`, or `shared/signals_taxonomy.yaml`
- Modify another track's files
- Add cloud-based dependencies (OpenAI API, Anthropic API, Google Cloud, etc.)
- Add telemetry, analytics, or "phone-home" code
- Add features beyond your track's defined scope without orchestrator approval
- Skip writing tests "to save time"
- Silence exceptions without logging
- Hardcode credentials, even fake ones
- Use copyrighted material (audio, images, code) without proper license
- Use real scam audios from the internet (synthetic only via Track C)
- Use any audio of real elderly people

---

## 13. What you MUST do

- Read the full track spec before starting (your `KICKOFF.md`)
- Implement the canonical contracts faithfully
- Test on real data (synthetic dataset from Track C) before claiming success
- Document limitations honestly in your track's `LIMITATIONS.md`
- Surface uncertainty: confidence calibration matters, both for the model and for you
- Commit and push frequently
- Update `PROGRESS.md` regularly

---

## 14. Final note

The orchestrator is Carlos Alejandro Urzagasti. The deadline is **2026-05-18 23:59 UTC**.
The goal is a winning submission to The Gemma 4 Good Hackathon.

Quality matters. Honesty matters. Ship something real that works, with
declared limitations, rather than something inflated that doesn't.
