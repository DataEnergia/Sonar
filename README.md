# Senti — Local AI Scam Call Detection for Elderly Users

> **One-line:** A privacy-first, on-device AI assistant that detects scam phone calls in real-time using Gemma 4. Fully offline. Fully explainable.

**Submission for The Gemma 4 Good Hackathon (Kaggle × Google DeepMind, May 2026).**

---

## What it does

Senti runs on the elderly user's Android phone. When a suspicious call comes in, the user puts the call on speakerphone and presses one large button. The app:

1. Captures the conversation audio via the phone's microphone (speakerphone mode)
2. Transcribes it locally using whisper.cpp
3. Analyzes the transcription with Gemma 4 E2B running on-device via MediaPipe LLM Inference
4. Detects 10 known social-engineering patterns used in elder-targeted scams
5. Alerts the user in real-time with high-contrast visual cues, large fonts, and TTS audio
6. Optionally notifies a trusted family member (metadata only — never audio)

**Everything happens on the device. No cloud. No audio leaves the phone. Ever.**

## Why this matters

- Phone scams against elderly people cost approximately **R$ 2.5 billion/year in Brazil** and **US$ 11 billion/year in the US**
- **75%+ of victims are over 60**
- Existing solutions (caller-ID blocking, number blacklists) fail because scammers rotate VoIP numbers constantly and the actual scam signal is in the **content** of the conversation, not the metadata
- Cloud-based detection is incompatible with the privacy needs of vulnerable elders, and unusable in low-connectivity contexts (rural, low-income)

## Why Gemma 4

- **On-device:** Gemma 4 E2B fits in ~2GB RAM and runs on consumer Android devices via MediaPipe LLM Inference / LiteRT
- **Multilingual:** Native support for PT, EN, ES with shared signal taxonomy
- **Function calling:** Structured output for auditable, explainable decisions
- **Adaptive routing (E2B → E4B fallback):** When E2B is uncertain (`confidence < 0.7`), the system swaps to E4B for deeper analysis. This is real cross-model routing under hardware constraints (Cactus prize alignment)

## Tracks targeted

| Track | Why it fits |
|-------|-------------|
| **Safety & Trust** (Impact) | Transparency, explainability, human-in-the-loop, no cloud, full audit log |
| **Digital Equity & Inclusivity** (Impact) | High-contrast UI, large fonts, designed for low digital literacy, works in rural/low-connectivity areas |
| **LiteRT** (Special Tech) | Built on Google AI Edge MediaPipe LLM Inference with Gemma 4 E2B `.task` model |
| **Cactus** (Special Tech) | Real model routing: E2B → E4B fallback with on-device memory swap |
| **Main Track** (stretch) | Real-world impact, working demo, defensible architecture |

## Architecture (high level)

```
┌─────────────────────────────────────────────────────────────┐
│  ANDROID PHONE (4GB+ RAM)                                    │
│                                                              │
│  Microphone → AudioCaptureService (foreground)               │
│       │                                                       │
│       ▼                                                       │
│  whisper.cpp tiny (PT/EN) → rolling 30s buffer               │
│       │                                                       │
│       ▼ (every 5s)                                            │
│  Gemma 4 E2B via MediaPipe LLM Inference                     │
│       │   function calling: classify_call_segment            │
│       ▼                                                       │
│  Decision Engine → Risk state (safe → suspicious → danger)   │
│       │                                                       │
│       ▼                                                       │
│  UI (Jetpack Compose, high-contrast, 32sp+)                  │
│       │                                                       │
│       ▼ (if danger)                                           │
│  TTS audio alert + optional FCM push to trusted contact      │
└─────────────────────────────────────────────────────────────┘
```

## Repository structure

```
senti/
├── README.md                     This file
├── LICENSE                       Apache 2.0
├── CONTRACTS.md                  Frozen interfaces between tracks
├── agents/                       Prompts for AI coding agents
│   ├── AGENT_RULES.md
│   ├── TRACK_A_DESKTOP.md
│   ├── TRACK_B_ANDROID.md
│   ├── TRACK_C_DATASET.md
│   └── TRACK_D_EVAL.md
├── docs/
│   ├── SPEC.md                   Full technical specification
│   ├── ETHICS.md                 Ethics checklist
│   ├── EVAL.md                   Evaluation methodology
│   └── SPIKE_PLAN.md             24h technical validation plan
├── shared/
│   ├── schemas/
│   │   └── classification.py     Pydantic models (canonical)
│   ├── prompts/
│   │   └── classifier_v1.txt     Initial classifier prompt
│   └── signals_taxonomy.yaml     10 scam signals (canonical)
├── track_a_desktop/              Python + Ollama reference MVP
├── track_b_android/              Kotlin + MediaPipe Android app
├── track_c_dataset/              Synthetic audio dataset generation
└── track_d_eval/                 Evaluation & prompt calibration
```

## Quick start

See `docs/SPIKE_PLAN.md` for the 24-hour technical validation that runs **before** full development.

Then see each track's own README for build instructions.

## License

- Code: Apache 2.0
- Documentation, prompts, dataset: CC-BY 4.0 (Hackathon requirement)
- Gemma 4 model: Gemma Terms of Use
- whisper.cpp: MIT
- MediaPipe: Apache 2.0

## Hackathon

This project is a submission for **The Gemma 4 Good Hackathon**, hosted on Kaggle in partnership with Google DeepMind.

Submission deadline: 2026-05-18 23:59 UTC

## Ethics statement (summary)

Senti is **not stalkerware**. The app:

- Has its own visible icon and name; is **not disguised as another app**
- Captures audio **only via speakerphone mode**, never via Android's restricted `VOICE_CALL` audio source
- Stores audio **only in a 30-second rolling buffer**, discarded continuously
- Persists **only structured transcriptions**, with an option to disable even that
- **Suggests, never decides** — the user always has final control
- Uses **probabilistic language** ("possible scam", never "this is a scam")
- Shows **every signal detected** in plain language — no black box
- Includes **explicit out-of-scope declarations** (not for domestic violence victims, not for minors, not as legal evidence)

Full ethics checklist in `docs/ETHICS.md`.
