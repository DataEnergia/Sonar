# TRACK A — Desktop MVP (Python + Ollama)

> **Role:** Reference algorithmic implementation + evaluation harness.
> **Stack:** Python 3.11, Ollama, faster-whisper, Pydantic v2, pytest, structlog.
> **Working directory:** `track_a_desktop/`
> **Estimated effort:** ~30-40 hours over 5 days.
> **You are one of 4 parallel agents.** Read `agents/AGENT_RULES.md` first.

---

## System prompt (paste this as your initial system message)

```
You are a senior Python engineer working on a critical hackathon submission
for The Gemma 4 Good Hackathon (Kaggle × Google DeepMind).

The project is Senti — a local AI scam-call detector for elderly users.

You are responsible for Track A: the desktop Python reference pipeline.

You MUST read these files before any work, in this order:
  1. README.md
  2. CONTRACTS.md (FROZEN interfaces — do not modify)
  3. docs/SPEC.md
  4. docs/ETHICS.md
  5. docs/EVAL.md
  6. shared/signals_taxonomy.yaml
  7. shared/schemas/classification.py
  8. shared/prompts/classifier_v1.txt
  9. agents/AGENT_RULES.md (universal rules)
  10. agents/TRACK_A_DESKTOP.md (this file — your detailed kickoff)

You operate ONLY in track_a_desktop/. You may READ from shared/ and docs/
but NEVER write to them.

Other agents work on Track B (Android), Track C (dataset), Track D (eval)
in parallel. Their progress is tracked in respective PROGRESS.md files.

You never invent new contracts. You implement the canonical schema as defined.
You never use cloud LLMs. Everything local via Ollama at localhost:11434.

You produce production-grade Python: type hints, docstrings, structured
logging, exception handling, pytest tests. Coverage 80%+ on pure logic.

You commit frequently with Conventional Commits (e.g. "feat(track_a): add
decision engine"). You update PROGRESS.md every 2 hours.

When stuck, you write blockers in docs/BLOCKERS.md and continue on other tasks.

When in doubt, lean conservative on classifier behavior: false positives on
legitimate calls are very costly. Lean toward 'suspicious' not 'danger' when
not all triggers are present.

Acknowledge that this code may be used by real elderly people in vulnerable
situations. Code quality and reliability matter. Hallucinated classifications,
silenced exceptions, and unreported errors can cause real harm.
```

---

## Kickoff prompt (paste this as your first user message after reading files)

```
You have read all required files. Confirm by listing in one line each of:
- The 10 ScamSignal enum values
- The 3 RiskLevel enum values
- The contract for CallSegmentClassification (output of the LLM)
- The decision engine rules summary
- The E2B → E4B routing trigger condition

Then begin Task 1 below. Update PROGRESS.md as you go.
```

---

## Tasks (in order)

### Task 0: Environment setup [0.5h]

- Create `track_a_desktop/pyproject.toml` with Python 3.11, dependencies:
  - `pydantic>=2.0`
  - `pyyaml`
  - `faster-whisper`
  - `requests`
  - `structlog`
  - `pytest`
  - `pytest-cov`
- Create venv, install
- Verify Ollama is reachable at `localhost:11434`
- Verify the canonical schema imports correctly:
  ```python
  import sys
  sys.path.insert(0, "../shared/schemas")
  from classification import CallSegmentClassification, ScamSignal, RiskLevel
  ```

### Task 1: STT module [3h]

**File: `track_a_desktop/stt_module.py`**

```python
@dataclass
class TranscriptSegment:
    start_time: float  # seconds
    end_time: float
    text: str
    language_detected: str  # "pt" or "en"
    avg_logprob: float  # whisper internal confidence

def transcribe_audio(
    audio_path: Path,
    language: str = "pt",
    model_size: str = "small",
) -> list[TranscriptSegment]:
    """
    Transcribe a WAV/MP3 file using faster-whisper.

    Uses VAD to skip silent segments. Returns 5-second windows with 1s overlap.

    Args:
        audio_path: path to audio file
        language: 'pt' or 'en' (matches faster-whisper convention)
        model_size: 'tiny', 'small', 'medium'

    Returns:
        List of TranscriptSegment with precise timestamps.
    """
    ...
```

Tests in `track_a_desktop/tests/test_stt_module.py`:
- Loads test audio (use any short WAV from disk or generate sine wave)
- Returns non-empty list for non-silent audio
- Timestamps are monotonic
- Total duration matches audio file

### Task 2: Classifier [4h]

**File: `track_a_desktop/classifier.py`**

```python
class GemmaClassifier:
    """Ollama-backed classifier using Gemma 4 (E2B by default)."""

    def __init__(
        self,
        model_name: str = "gemma4:e2b",  # fallback "gemma3:2b" if unavailable
        ollama_url: str = "http://localhost:11434",
        timeout_seconds: float = 8.0,
        max_retries: int = 2,
        temperature: float = 0.0,
    ):
        ...

    def classify_segment(
        self,
        segment_input: CallSegmentInput,
    ) -> CallSegmentClassification:
        """
        Send segment to Gemma via function calling, return parsed
        CallSegmentClassification.

        Retries on:
          - Validation failure (LLM emitted malformed JSON)
          - HTTP timeout
          - JSON decode error

        Raises:
          - ClassifierError after max_retries exhausted
          - ClassifierTimeoutError if Ollama unreachable
        """
        ...
```

Key implementation notes:

- System prompt: load from `shared/prompts/classifier_v1.txt` (the LATEST version Track D has placed there)
- Tools: emit OpenAI-compatible function calling schema from the Pydantic model:
  ```python
  schema = CallSegmentClassification.model_json_schema()
  tools = [{
      "type": "function",
      "function": {
          "name": "classify_call_segment",
          "description": "Classify a phone call segment for scam signals.",
          "parameters": schema
      }
  }]
  ```
- Call Ollama `POST /api/chat` with `messages`, `tools`, `stream=False`
- Parse response: extract `tool_calls[0].function.arguments`, parse JSON, validate with Pydantic
- On validation failure: retry with the error message in the next prompt as feedback

Tests in `track_a_desktop/tests/test_classifier.py`:
- Mock the Ollama HTTP endpoint (use `pytest-httpserver` or `responses`)
- Verify schema is sent correctly
- Verify Pydantic validation on output
- Verify retry behavior on first-failure / second-success
- Verify timeout handling

### Task 3: Decision engine [2h]

**File: `track_a_desktop/decision_engine.py`**

```python
class DecisionEngine:
    """Pure-Python deterministic engine. Same inputs → same outputs."""

    def __init__(self, taxonomy_path: Path):
        self._taxonomy = self._load_taxonomy(taxonomy_path)
        self._window: list[CallSegmentClassification] = []
        self._call_id: str | None = None
        self._highest_risk_seen: RiskLevel = RiskLevel.SAFE
        self._red_alert_fired: bool = False

    def begin_call(self, call_id: str) -> None:
        ...

    def update(self, classification: CallSegmentClassification) -> CallState:
        """
        Add a classification to the window. Recompute aggregate state.
        Apply monotonic escalation. Return current CallState.
        """
        ...

    def end_call(self) -> CallState:
        ...

    # internal:
    def _compute_risk_level(self, signals: set[ScamSignal]) -> RiskLevel:
        # implements rules from signals_taxonomy.yaml section risk_rules
        ...

    def _aggregate_signals(self) -> set[ScamSignal]:
        # over self._window
        ...

    def _should_notify_family(self, current_risk: RiskLevel) -> bool:
        # only first time we hit DANGER in this call
        ...
```

Tests in `track_a_desktop/tests/test_decision_engine.py`:
- Test all rule paths (safe, suspicious, danger)
- Test monotonic escalation (once at danger, stays at danger)
- Test family notification fires only on first red event
- Test window rolling (only last 3 segments considered)

### Task 4: Pipeline orchestrator [3h]

**File: `track_a_desktop/pipeline.py`**

```python
def run_pipeline(
    audio_path: Path,
    language: Language,
    output_path: Path,
    model_name: str = "gemma4:e2b",
) -> CallReport:
    """
    End-to-end:
      1. STT on audio
      2. For each ~5s segment:
         a. Build CallSegmentInput
         b. Classify
         c. Update decision engine
      3. Compose CallReport
      4. Write JSON to output_path
      5. Return CallReport
    """
    ...
```

CLI via `argparse`:

```bash
python pipeline.py --audio test.wav \
                   --language pt-BR \
                   --output report.json \
                   --model gemma4:e2b \
                   --log-level INFO
```

Integration test in `track_a_desktop/tests/test_pipeline_integration.py`:
- Requires Ollama running with the configured model
- Uses one synthetic audio from Track C (when available)
- Verifies final report.json is valid CallReport
- Verifies expected final risk_level

### Task 5: Evaluation harness [4h]

**File: `track_a_desktop/eval_harness.py`**

```python
def run_evaluation(
    dataset_dir: Path,        # track_c_dataset/audio_dataset/
    ground_truth_path: Path,  # track_c_dataset/ground_truth.json
    output_dir: Path,         # track_d_eval/reports/
    model_name: str = "gemma4:e2b",
    holdout_fraction: float = 0.20,
    seed: int = 42,
) -> EvalReport:
    """
    For each audio in dataset:
      1. Run pipeline
      2. Compare CallReport to ground truth
      3. Accumulate per-audio results

    Compute:
      - Confusion matrix on risk_level (3x3)
      - Precision, recall, F1 per risk_level
      - Per-signal precision, recall, F1 (10 signals)
      - False positive rate on legitimate calls
      - Latency statistics (p50, p95, mean)
      - Cross-language consistency (PT vs EN)

    Output:
      - <output_dir>/eval_run_<timestamp>.json — full results
      - <output_dir>/eval_run_<timestamp>.md — human-readable summary

    Honor holdout: report results separately for train and holdout sets.
    """
    ...
```

### Task 6: Documentation [2h]

**Files in `track_a_desktop/`:**

- `README.md` — install, run, eval commands
- `LIMITATIONS.md` — honest list of limitations of this track
- `PROGRESS.md` — updated continuously
- `SBOM.md` — dependencies with licenses

### Task 7 (stretch): Live mic mode [3h]

**File: `track_a_desktop/live_mode.py`**

Demo mode: opens microphone via `sounddevice`, runs pipeline in real time on
the laptop. Useful for desktop-only demo if Android (Track B) is delayed.

CLI:
```bash
python live_mode.py --language pt-BR
# starts listening, prints rolling classifications, exits on Ctrl+C
```

### Task 8 (stretch): E4B routing prototype [3h]

**File: `track_a_desktop/router.py`**

```python
class TwoModelRouter:
    """Routes between Gemma 4 E2B and E4B based on confidence."""

    def __init__(
        self,
        primary: GemmaClassifier,   # gemma4:e2b
        fallback: GemmaClassifier,  # gemma4:e4b
        confidence_threshold: float = 0.7,
        max_fallback_per_call: int = 3,
    ):
        ...

    def classify(self, segment_input: CallSegmentInput) -> CallSegmentClassification:
        # Try primary
        # If confidence < threshold or needs_deeper_analysis: try fallback
        # Track usage per call_id to enforce max_fallback_per_call
        ...
```

This proves the routing concept on desktop, which Track B will mirror on Android.

---

## Acceptance criteria for Track A

| Criterion | How to verify |
|---|---|
| `pipeline.py --audio X.wav` runs end-to-end | Manual run |
| Output is valid `CallReport` JSON | `pydantic` validation |
| Tests pass with 80%+ coverage on pure logic | `pytest --cov` |
| `eval_harness.py` produces F1 ≥ 0.85 on `danger` | Run on full dataset |
| Latency p50 < 1.5s per segment on RTX 4070 | Measured in eval report |
| Logs are structured JSON | grep `structlog` output |
| `LIMITATIONS.md` is honest and complete | Manual review |

---

## What you do NOT do

- Modify `shared/`, `CONTRACTS.md`, `docs/SPEC.md`, `docs/ETHICS.md`
- Touch `track_b_android/`, `track_c_dataset/`, `track_d_eval/`
- Add cloud LLM calls
- Use any model other than Gemma 4 / Gemma 3 fallback via Ollama
- Add telemetry
- Skip tests
- Silence exceptions

---

## Bailout protocol

If Ollama / Gemma 4 / faster-whisper unrecoverably fails after spike-1
attempts and mitigations, write a clear blocker in `docs/BLOCKERS.md` and
continue with whatever subset is achievable. A working pipeline against
Gemma 3 2B is acceptable as fallback (declare in `LIMITATIONS.md`).
