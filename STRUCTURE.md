# STRUCTURE — Quick map of this scaffold

> Read this first. Then read `README.md`, then `IMPLEMENTATION_GUIDE.md`.

## What's inside

```
senti/
├── README.md                          Project overview, what Senti does
├── LICENSE                            Apache 2.0
├── .gitignore                         Python + Android + dataset exclusions
├── STRUCTURE.md                       This file
├── IMPLEMENTATION_GUIDE.md            How to drive OpenCode + Claude Code
├── CONTRACTS.md                       FROZEN interfaces between tracks
│
├── docs/
│   ├── SPEC.md                        Full technical specification
│   ├── ETHICS.md                      Ethics commitments & declared limitations
│   ├── EVAL.md                        Evaluation methodology & targets
│   └── SPIKE_PLAN.md                  24-hour technical validation plan
│
├── shared/                            Canonical source of truth across tracks
│   ├── schemas/
│   │   └── classification.py          Pydantic models (canonical)
│   ├── prompts/
│   │   └── classifier_v1.txt          Initial classifier system prompt
│   └── signals_taxonomy.yaml          10 scam signals (canonical)
│
├── agents/                            Prompts for AI coding agents
│   ├── AGENT_RULES.md                 Universal rules (read by all agents)
│   ├── TRACK_A_DESKTOP.md             Python pipeline agent prompt
│   ├── TRACK_B_ANDROID.md             Android Kotlin agent prompt
│   ├── TRACK_C_DATASET.md             Synthetic dataset agent prompt
│   └── TRACK_D_EVAL.md                Evaluation agent prompt
│
├── track_a_desktop/                   Python + Ollama reference MVP
│   └── README.md                      (placeholder — agent will populate)
├── track_b_android/                   Kotlin + MediaPipe Android app
│   └── README.md                      (placeholder — agent will populate)
├── track_c_dataset/                   Synthetic audio dataset generation
│   └── README.md                      (placeholder — agent will populate)
└── track_d_eval/                      Evaluation & prompt calibration
    └── README.md                      (placeholder — agent will populate)
```

## Reading order

For YOU (Carlos, orchestrator):

1. `README.md` — what we're building
2. `STRUCTURE.md` — this file (you're here)
3. `IMPLEMENTATION_GUIDE.md` — step-by-step to launch agents
4. `docs/SPIKE_PLAN.md` — what you do in the first 24 hours
5. `docs/SPEC.md` — full technical context
6. `docs/ETHICS.md` — what we commit to and what we don't
7. `CONTRACTS.md` — what's frozen between tracks

For each AGENT (Track A, B, C, D):

1. `README.md`
2. `CONTRACTS.md`
3. `docs/SPEC.md`
4. `docs/ETHICS.md`
5. `docs/EVAL.md` (for A and D)
6. `shared/signals_taxonomy.yaml`
7. `shared/schemas/classification.py`
8. `shared/prompts/classifier_v1.txt`
9. `agents/AGENT_RULES.md`
10. `agents/TRACK_<X>_<NAME>.md` (their own kickoff)

## What's frozen, what's free

| File | Status |
|---|---|
| `CONTRACTS.md` | FROZEN — no changes without orchestrator approval |
| `shared/schemas/classification.py` | FROZEN |
| `shared/signals_taxonomy.yaml` | FROZEN |
| `docs/SPEC.md` | Stable — minor clarifications OK |
| `docs/ETHICS.md` | FROZEN — only expand, never weaken |
| `shared/prompts/classifier_v*.txt` | Track D updates these (iteration protocol) |
| Track-specific files | Each track owns its directory |

## Submission target

The Gemma 4 Good Hackathon (Kaggle × Google DeepMind).
Deadline: 2026-05-18 23:59 UTC.
Tracks targeted: Safety & Trust + Digital Equity (Impact) + LiteRT + Cactus (Tech) + Main (stretch).
