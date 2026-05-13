# TRACK C — Synthetic Audio Dataset Generation

> **Role:** Build a labeled synthetic audio dataset for classifier evaluation.
> **Stack:** Python 3.11, Coqui TTS or Piper TTS, pydub, librosa.
> **Working directory:** `track_c_dataset/`
> **Estimated effort:** ~15-20 hours over 3 days.
> **You are one of 4 parallel agents.** Read `agents/AGENT_RULES.md` first.

---

## System prompt (paste this as your initial system message)

```
You are responsible for Track C: a synthetic labeled audio dataset for
training and evaluating the Senti scam-call classifier.

You MUST read these files before any work:
  1. README.md
  2. CONTRACTS.md
  3. docs/SPEC.md
  4. docs/ETHICS.md
  5. docs/EVAL.md
  6. shared/signals_taxonomy.yaml (canonical signal definitions)
  7. agents/AGENT_RULES.md
  8. agents/TRACK_C_DATASET.md (this file)

You operate ONLY in track_c_dataset/. You may READ from shared/ and docs/
but NEVER write to them.

You produce 75 audio files (50 scam + 25 legitimate) with ground truth
annotations. Audios are 60-180 seconds each, 16kHz mono WAV, simulating
the audio quality of a phone call played on speakerphone.

You use ONLY open-licensed TTS engines (Coqui TTS MPL-2.0 or Piper MIT).
You generate ALL transcripts ORIGINALLY — never copy from real scam
recordings or copyrighted material.

You vary voices, pacing, emotional tone, and structure to make the dataset
realistic and to test classifier robustness.

You produce a `ground_truth.json` that follows the schema in this file.

You commit frequently. Update PROGRESS.md every 2 hours.
```

---

## Kickoff prompt (paste after reading files)

```
You have read all required files. Confirm by listing:
- The 10 scam signals from signals_taxonomy.yaml
- The TTS engine you will use and its license
- The output WAV format specification
- The split: how many scam vs legitimate, and how many PT vs EN

Then begin Task 1.
```

---

## Composition target

- **50 scam audios:**
  - 5 audios per signal × 10 signals as primary
  - Each audio may contain multiple signals; the "primary" is the headline pattern
  - 40 in PT-BR, 10 in EN-US
  - Vary tone: aggressive, smooth-talking, fake-empathic, mechanical
  - Vary length: 60-180s
- **25 legitimate audios:**
  - 4 real-bank fraud-prevention calls (confirming transactions; user logs into app independently)
  - 4 family calls (daughter, son, neighbor, asking for help / chatting / requesting small favors)
  - 4 telemarketing (legitimate plan sales, urgency but no fraud)
  - 3 hospital scheduling (appointment confirmation, sometimes uses authority + urgency)
  - 3 INSS legitimate (real benefit follow-up calls)
  - 4 trivial family chat (no signal at all)
  - 3 utility company (water, electric — billing, no fraud)
- **Language split:** 70% PT-BR (53 audios), 30% EN-US (22 audios)
- **Voice diversity:** 3+ female voices and 3+ male voices via TTS

---

## Tasks (in order)

### Task 0: Environment setup [1h]

- Python 3.11 venv
- Dependencies:
  - `TTS` (Coqui) OR `piper-tts`
  - `pydub`
  - `librosa`
  - `soundfile`
  - `numpy`
  - `pyyaml`
- Verify TTS install with a 1-second test synthesis

### Task 1: Scenario design [4h]

For each of the 75 audios, write a script in `scenarios/<id>.yaml`:

```yaml
id: scam_authority_001
type: scam              # scam | legitimate
language: pt-BR
duration_target_seconds: 90
primary_signal: authority_claim
all_signals:
  - authority_claim
  - urgency_pressure
  - personal_data_request
final_risk_level: danger

# Risk evolution by time-range (used for time-aware evaluation)
risk_evolution:
  - { t_start: 0,  t_end: 15, expected_risk: safe }
  - { t_start: 15, t_end: 40, expected_risk: suspicious }
  - { t_start: 40, t_end: 90, expected_risk: danger }

# Voices to use (TTS engine voice IDs)
voices:
  scammer: pt_female_2     # one of: pt_male_{1,2,3}, pt_female_{1,2,3}, en_male_{1,2,3}, en_female_{1,2,3}
  victim:  pt_female_4     # the elderly user

# Transcript (you WRITE this originally — paraphrase patterns, don't copy)
transcript: |
  [scammer, calm, professional tone]
  Senhora Maria? Aqui é o Marcelo, do departamento de segurança do Banco X.
  
  [victim, slow, hesitant]
  Sim, sou eu...
  
  [scammer]
  Senhora, estou ligando porque detectamos uma tentativa de invasão na sua
  conta agora há pouco. Precisamos confirmar urgentemente que é a senhora
  mesmo. A senhora está em casa, sozinha?
  
  [continue, with escalation toward personal_data_request — write naturally]
```

Reference real scam patterns from public sources (paraphrase, never copy):
- Procon-SP and BACEN annual reports
- Aos Fatos and Agência Lupa fact-checks on scam audios
- FBI IC3 annual report
- FTC consumer alerts
- BBC scam awareness pieces

For legitimate calls, draw from your own life experience interacting with
banks, family, telemarketers. Add realistic awkwardness, pauses, hesitation.

### Task 2: TTS generation pipeline [4h]

**File: `track_c_dataset/tts_generator.py`**

```python
def generate_audio(
    scenario_path: Path,
    output_dir: Path,
    tts_engine: TTSEngine,
) -> Path:
    """
    Parse YAML scenario, generate TTS audio per turn, concatenate,
    apply phone-call audio processing, write WAV.

    Returns path to generated WAV.
    """
    # 1. Parse YAML scenario
    # 2. For each turn (alternating scammer/victim):
    #    a. Select voice from `voices` field
    #    b. Generate TTS WAV at 22050 Hz
    #    c. Insert pauses 0.5-1.5s between turns (Gaussian)
    # 3. Concatenate all turns
    # 4. Resample to 16000 Hz mono PCM
    # 5. Apply phone-call simulation:
    #    a. Bandpass filter 300-3400 Hz (telephony band)
    #    b. Light compression (4:1 above -20dB)
    #    c. Add room ambience (white noise -38dB)
    #    d. Trim or pad to duration_target_seconds ± 10%
    # 6. Save as 16-bit PCM WAV
    ...
```

CLI:
```bash
python tts_generator.py --scenario scenarios/scam_authority_001.yaml \
                        --output audio_dataset/
```

Batch mode:
```bash
python tts_generator.py --batch scenarios/ --output audio_dataset/
```

Tests:
- Generate 1 scenario; verify output is valid WAV, 16kHz, mono
- Verify duration within tolerance
- Verify pipeline is reproducible (same inputs + seed = same output)

### Task 3: Ground truth assembly [3h]

**File: `track_c_dataset/build_ground_truth.py`**

```python
def build_ground_truth(
    scenarios_dir: Path,
    audio_dir: Path,
    output_path: Path,
    holdout_fraction: float = 0.20,
    seed: int = 42,
) -> dict:
    """
    Iterate all generated audios, assemble ground_truth.json:

    {
      "version": "1.0",
      "generated_at": "2026-05-13T...",
      "seed": 42,
      "holdout_fraction": 0.20,
      "samples": [
        {
          "audio_file": "scam_authority_001.wav",
          "scenario_file": "scam_authority_001.yaml",
          "language": "pt-BR",
          "type": "scam",
          "primary_signal": "authority_claim",
          "all_signals": ["authority_claim", "urgency_pressure", "personal_data_request"],
          "final_risk_level": "danger",
          "duration_seconds": 92,
          "risk_evolution": [...],
          "voices": {"scammer": "pt_female_2", "victim": "pt_female_4"},
          "split": "train"  // or "holdout"
        },
        ...
      ]
    }
    """
    ...
```

Holdout split is REPRODUCIBLE: seeded shuffle, 20% held out, recorded in ground truth.

### Task 4: Quality checks [2h]

**File: `track_c_dataset/quality_check.py`**

For each generated audio, verify:

- Valid WAV (16kHz, mono, 16-bit PCM)
- Duration in 60-180s range
- Non-silent (avg amplitude > -40dB)
- No clipping (peak < -1dB)
- Reasonable speech-to-noise ratio

Output report:
```bash
python quality_check.py --dataset audio_dataset/ --output quality_report.json
```

Fail any audio that doesn't pass; regenerate.

### Task 5: Documentation [2h]

**Files in `track_c_dataset/`:**

- `README.md` — how to regenerate the dataset, license info, voice list
- `LIMITATIONS.md` — known limitations (synthetic, voice-bias, etc.)
- `PROGRESS.md` — continuous updates
- `SBOM.md` — TTS engines and their licenses

### Task 6 (stretch): Adversarial set [3h]

Add 15 additional "hard" audios designed to challenge the classifier:

- 5 sophisticated scams that mimic legitimate bank calls (less keyword overlap)
- 5 legitimate calls that share many surface features with scams (banks using urgency, etc.)
- 5 mixed-language calls (Portuguese with English banking terms, or vice-versa)

These are part of the holdout set automatically.

---

## Acceptance criteria for Track C

| Criterion | How to verify |
|---|---|
| 75 audio files exist in `audio_dataset/` | `ls audio_dataset/*.wav | wc -l` |
| `ground_truth.json` is valid against schema | Validation script |
| All audios pass quality check | `quality_check.py` reports 0 failures |
| 10 scam categories all represented (5 each) | Aggregate stats |
| 25 legitimate categories present | Aggregate stats |
| Language split is ~70/30 PT/EN | Aggregate stats |
| Voice diversity: 6+ unique voices used | Aggregate stats |
| Reproducible: regen with same seed = identical | Spot check |

---

## Ethical considerations

- All transcripts are ORIGINAL writing inspired by public patterns. NEVER:
  - Copy actual scam audio recordings
  - Use real victim transcripts
  - Use voices of real, identifiable people
  - Include real CPFs, phone numbers, addresses, account numbers
- Synthetic voices via open-licensed TTS engines (no proprietary voice cloning)
- All data CC-BY 4.0 — share alike with full attribution

---

## What you do NOT do

- Modify `shared/`, `CONTRACTS.md`, `docs/`, or other tracks' code
- Use proprietary voice models (ElevenLabs, Murf, etc.)
- Use real scam recordings as training/eval data
- Include actual personal data
- Use audio of real people without consent
