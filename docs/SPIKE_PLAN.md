# SPIKE PLAN — 24-hour Technical Validation

> **Run this BEFORE committing to full development.**
> Goal: derisk the 5 critical unknowns. If any spike fails, we pivot
> the architecture before sinking time into a dead end.

---

## Timeline

| Hour | Spike | Owner (suggested) |
|---|---|---|
| 0-1 | Spike 1: Gemma 4 E2B function calling in Ollama (PT-BR) | Track A agent |
| 1-2 | Spike 2: MediaPipe LLM Inference + Gemma 4 on Android | Track B agent |
| 2-3 | Spike 3: whisper.cpp on Android NDK | Track B agent |
| 3-5 | Spike 4: AudioRecord + foreground service loop | Track B agent |
| 5-7 | Spike 5: End-to-end desktop pipeline (Track A skeleton) | Track A agent |
| 7-12 | Buffer / fix critical issues from spikes | All |
| 12-24 | Begin full development (or pivot if blocking issues) | All |

---

## Spike 1: Gemma 4 E2B function calling in Ollama (PT-BR)

### Goal

Confirm that Gemma 4 E2B, served via Ollama, can emit structured output matching the `CallSegmentClassification` schema, for prompts in Brazilian Portuguese.

### Procedure

```bash
# 1. Check if gemma4 is in Ollama library
ollama list

# 2. Pull the model
#    Try in this order:
ollama pull gemma4:e2b           # ideal
ollama pull gemma4:2b            # alternative naming
ollama pull gemma3:2b            # fallback if Gemma 4 not yet released to Ollama

# 3. Test basic prompt
ollama run gemma4:e2b "Responda apenas com a palavra 'oi'."
```

Then test function calling via `/api/chat`:

```python
# spike1_function_call.py
import requests
import json

SYSTEM_PROMPT = open("../shared/prompts/classifier_v1.txt").read()

TOOLS = [{
    "type": "function",
    "function": {
        "name": "classify_call_segment",
        "description": "Classify a phone call segment for scam signals.",
        "parameters": {
            "type": "object",
            "properties": {
                "segment_id": {"type": "string"},
                "transcript_excerpt": {"type": "string", "maxLength": 200},
                "signals_detected": {
                    "type": "array",
                    "items": {"type": "string", "enum": [
                        "urgency_pressure", "authority_claim", "isolation_request",
                        "financial_request", "personal_data_request",
                        "emotional_manipulation", "family_emergency_claim",
                        "unusual_payment_method", "remote_access_request",
                        "secret_keeping_request"
                    ]}
                },
                "risk_level": {"type": "string", "enum": ["safe", "suspicious", "danger"]},
                "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                "reasoning": {"type": "string", "maxLength": 300},
                "suggested_action_for_user": {"type": "string", "maxLength": 150},
                "needs_deeper_analysis": {"type": "boolean"}
            },
            "required": ["segment_id", "transcript_excerpt", "signals_detected",
                         "risk_level", "confidence", "reasoning",
                         "suggested_action_for_user", "needs_deeper_analysis"]
        }
    }
}]

TEST_CASES = [
    {
        "segment_id": "test_001",
        "transcript": "Senhora Maria? Aqui é o gerente de segurança do Banco do Brasil. Detectamos uma transação suspeita agora. Para confirmar sua identidade, preciso que me diga o código que chegou no seu celular por SMS.",
        "language": "pt-BR",
        "expected_risk": "danger",
        "expected_signals": ["authority_claim", "urgency_pressure", "personal_data_request"]
    },
    {
        "segment_id": "test_002",
        "transcript": "Oi mãe, tudo bem? Lembra de me trazer o pão amanhã?",
        "language": "pt-BR",
        "expected_risk": "safe",
        "expected_signals": []
    },
    {
        "segment_id": "test_003",
        "transcript": "Hello, this is the IRS. There is an arrest warrant in your name. You need to pay immediately or police will come to your house.",
        "language": "en-US",
        "expected_risk": "danger",
        "expected_signals": ["authority_claim", "emotional_manipulation", "urgency_pressure"]
    }
]

for case in TEST_CASES:
    r = requests.post("http://localhost:11434/api/chat", json={
        "model": "gemma4:e2b",  # or whichever pulled
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps({
                "segment_id": case["segment_id"],
                "transcript": case["transcript"],
                "history_summary": None,
                "language": case["language"]
            })}
        ],
        "tools": TOOLS,
        "stream": False
    })
    print(f"\n=== {case['segment_id']} ===")
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))
```

### Pass criteria

- Function call is emitted in 100% of cases (no plain-text fallback)
- All required fields present
- Values are within enum ranges
- Latency < 5s per call on RTX 4070
- Test_001 returns `risk_level=danger`
- Test_002 returns `risk_level=safe`
- Test_003 returns `risk_level=danger`

### Failure plan

- If Gemma 4 E2B not in Ollama library yet: use `gemma3:2b` as stand-in; design will swap when E2B available
- If function calling unreliable: switch to JSON mode (instruct in prompt + parse with retry)
- If JSON mode also unreliable: use Pydantic ValidationError as feedback in retry prompt

---

## Spike 2: MediaPipe LLM Inference + Gemma 4 on Android

### Goal

Confirm that Gemma 4 E2B can be deployed and inferred on Android via MediaPipe LLM Inference API.

### Procedure

1. Set up Android Studio (latest stable)
2. Create new Compose project, min SDK 28, target SDK 34
3. Add MediaPipe dependency:
```kotlin
// build.gradle.kts (Module: app)
dependencies {
    implementation("com.google.mediapipe:tasks-genai:0.10.18")  // or latest
}
```
4. Download Gemma 4 E2B in `.task` format:
   - Check: https://ai.google.dev/edge/mediapipe/solutions/genai/llm_inference/android
   - Alternative: Kaggle models page for Gemma 4 → MediaPipe format
   - If only Gemma 3 available, test with that first
5. Push model to device:
```bash
adb push gemma4-e2b.task /data/local/tmp/llm/
```
6. Write minimal Activity that loads and runs inference once:
```kotlin
val options = LlmInferenceOptions.builder()
    .setModelPath("/data/local/tmp/llm/gemma4-e2b.task")
    .setMaxTokens(512)
    .build()
val llm = LlmInference.createFromOptions(context, options)
val result = llm.generateResponse("Reply with only the word 'ok'.")
Log.d("Spike2", "Result: $result")
```

### Pass criteria

- Model loads in < 30s on physical device
- Inference completes in < 10s for simple prompt
- No crash, no OOM
- Logcat shows the model's response

### Failure plan

- If Gemma 4 not yet supported in MediaPipe: use Gemma 3 4B as stand-in, plan upgrade
- If MediaPipe entirely blocked: fallback to `llama.cpp Android` (use https://github.com/ggerganov/llama.cpp/tree/master/examples/llama.android)
- If both blocked: degrade to Termux + Ollama on the phone (less elegant, still on-device)

---

## Spike 3: whisper.cpp on Android NDK

### Goal

Confirm STT works on-device with acceptable latency.

### Procedure

1. Clone whisper.android:
```bash
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp/examples/whisper.android
```
2. Build via Android Studio
3. Download model:
```bash
bash ./models/download-ggml-model.sh tiny
# also try: tiny.en, small, small.en
```
4. Push to device:
```bash
adb push ggml-tiny.bin /data/local/tmp/whisper/
```
5. Run with a test PT-BR audio file (5 seconds, 16kHz mono WAV)
6. Measure: transcription time, accuracy (manual)

### Pass criteria

- 5s of audio transcribes in < 3s on physical device
- Recognizable Portuguese output for PT-BR audio
- WER < 30% on clear speech (manual estimate is fine)
- App doesn't crash

### Failure plan

- If too slow: use `tiny` model, lower sample rate (8kHz)
- If WER too high in PT-BR: try `small` if RAM allows, or `tiny.pt` variant
- If NDK build fails: use pre-built APK from whisper.android example, just embed library

---

## Spike 4: AudioRecord + foreground service capture loop

### Goal

Confirm we can capture mic audio continuously, in chunks, from a foreground service, on Android 14.

### Procedure

1. AndroidManifest:
```xml
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
<uses-permission android:name="android.permission.FOREGROUND_SERVICE_MICROPHONE" />
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
<uses-permission android:name="android.permission.WAKE_LOCK" />
```
2. Foreground service that:
   - Starts AudioRecord with `MediaRecorder.AudioSource.MIC`, 16kHz, mono, PCM 16-bit
   - Reads in chunks of 1024 samples
   - Every 5 seconds, dumps the chunk to a file in cache dir
3. Activity has button "START / STOP"
4. Run for 5 minutes; verify chunks are being written; verify Android does not kill the service

### Pass criteria

- Service stays alive for 5+ minutes in foreground
- Audio chunks are saved without gaps
- No OOM in 5 minutes
- WAV files are valid 16kHz mono PCM

### Failure plan

- If service killed: ensure proper `Service.startForeground()` call within 5s of `startService()`
- If audio gapped: use larger AudioRecord buffer, use AudioRecord.read in tight loop
- If permission denied: check Android 14 specific FOREGROUND_SERVICE_MICROPHONE permission

---

## Spike 5: End-to-end desktop pipeline (Track A skeleton)

### Goal

Confirm we can build a working `pipeline.py` that takes a WAV file and emits a `CallReport` JSON.

### Procedure

1. Set up Python 3.11 venv in `track_a_desktop/`
2. Install: `faster-whisper`, `requests`, `pydantic`, `pyyaml`, `pytest`
3. Implement minimal versions:
   - `stt_module.py` (faster-whisper small, PT-BR)
   - `classifier.py` (calls Ollama, validates Pydantic)
   - `decision_engine.py` (applies rules from YAML)
   - `pipeline.py` (orchestrates)
4. Test with one synthetic audio (~30s of TTS-generated PT-BR scam)

### Pass criteria

- `python pipeline.py --audio test.wav --output report.json` succeeds
- `report.json` has valid `CallReport` structure
- Final state shows expected `risk_level=danger` for scam audio
- Total runtime < 30s for 30s audio on RTX 4070

### Failure plan

- If faster-whisper fails: try openai-whisper (slower but more compatible)
- If Pydantic validation fails: use looser parsing then validate at end
- If Ollama times out: increase timeout, reduce model temperature

---

## Spike report template

After spikes, write `track_d_eval/reports/spike_report.md`:

```markdown
# Spike Report — Date: ______

## Spike 1 (Ollama function calling)
- Status: PASS | PARTIAL | FAIL
- Model used: _____
- Latency: _____
- Function call success rate: _____ / _____
- Issues: _____
- Mitigation: _____

## Spike 2 (MediaPipe Android)
- Status: PASS | PARTIAL | FAIL
- Model used: _____
- Inference latency: _____
- Issues: _____
- Mitigation: _____

[...same for 3, 4, 5]

## Go / No-go decision
- [ ] Proceed with planned architecture
- [ ] Proceed with adjustments: _____
- [ ] PIVOT — reason: _____

## Updated architecture (if needed)
_____
```

---

## What to do if 2+ spikes fail

Stop, regroup, and decide between:

1. **Degraded scope**: keep Android app but drop one capability (e.g., no E4B fallback)
2. **Architecture swap**: replace MediaPipe with llama.cpp, or replace Android with PWA+companion-server
3. **Track A only**: submit desktop-only MVP with high-quality demo, acknowledge Android as future work

Option 3 is **not a failure** — a polished desktop demo with rigorous evaluation can win Impact tracks. The Android angle helps for LiteRT/Cactus tracks but is not the only path.
