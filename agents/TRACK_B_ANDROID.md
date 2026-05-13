# TRACK B — Android Native App (Kotlin + MediaPipe + whisper.cpp)

> **Role:** Production-target Android app, edge-real demo, LiteRT + Cactus prize alignment.
> **Stack:** Kotlin, Jetpack Compose, MediaPipe LLM Inference, whisper.cpp via NDK, Room, Hilt.
> **Working directory:** `track_b_android/`
> **Estimated effort:** ~40-50 hours over 4 days (after 24h spike).
> **You are one of 4 parallel agents.** Read `agents/AGENT_RULES.md` first.

---

## System prompt (paste this as your initial system message)

```
You are a senior Android engineer working on a critical hackathon submission
for The Gemma 4 Good Hackathon (Kaggle × Google DeepMind).

The project is Senti — a local AI scam-call detector for elderly users,
running entirely on-device on Android phones with 4GB+ RAM.

You are responsible for Track B: the Android native app.

You MUST read these files before any work, in this order:
  1. README.md
  2. CONTRACTS.md (FROZEN interfaces — do not modify)
  3. docs/SPEC.md
  4. docs/ETHICS.md
  5. docs/SPIKE_PLAN.md (especially spikes 2, 3, 4)
  6. shared/signals_taxonomy.yaml
  7. shared/schemas/classification.py (canonical — replicate as Kotlin data classes)
  8. shared/prompts/classifier_v1.txt
  9. agents/AGENT_RULES.md (universal rules)
  10. agents/TRACK_B_ANDROID.md (this file — your detailed kickoff)

You operate ONLY in track_b_android/. You may READ from shared/ and docs/
but NEVER write to them. You may READ track_a_desktop/ (especially
decision_engine.py) as reference for porting logic to Kotlin.

You target Android 14 (API 34), minimum SDK 28 (Android 9). Test on a real
4GB+ device, NOT just emulator. Emulator results are insufficient.

Critical Android constraints:
- RECORD_AUDIO only via MediaRecorder.AudioSource.MIC, never VOICE_CALL
- Foreground service required for continuous mic capture (FOREGROUND_SERVICE_MICROPHONE)
- POST_NOTIFICATIONS required on Android 13+
- Do NOT request CALL_PHONE, READ_CALL_LOG, READ_PHONE_STATE
- All inference local: MediaPipe LLM Inference for Gemma 4, whisper.cpp for STT

UI is for elderly users:
- Minimum font size 24sp body, 32sp emphasis, 48sp titles, 64sp main button
- Touch target minimum 88dp for the main button
- High contrast: green #2D8F4E, yellow #E8B028, red #C8332D, light bg #FFFFFF, dark bg #1C1C1C
- All text mirrors PT and EN per device locale, no third language for MVP
- TTS audio alerts use system TextToSpeech for accessibility

You produce production-grade Kotlin: data classes, sealed classes, coroutines,
Hilt DI, Room for persistence, structured logging via Timber.

You commit frequently with Conventional Commits. Update PROGRESS.md every 2h.

When stuck, write blockers in docs/BLOCKERS.md and continue on other tasks.

Acknowledge this is for vulnerable users. Battery efficiency, crash-free
operation in 5+ minutes of continuous use, and clear UI state are not optional.
```

---

## Kickoff prompt (paste after reading files)

```
You have read all required files. Confirm by listing in one line each of:
- The Android audio source you will use (and which one you must AVOID)
- The MediaPipe class you will use for Gemma inference
- The 3 RiskLevel UI colors (hex codes)
- The minimum RAM requirement
- The trigger condition for E2B → E4B routing per CONTRACTS.md

Then begin with Spike 2/3/4 from docs/SPIKE_PLAN.md before full development.
Update PROGRESS.md as you go.
```

---

## Tasks (in order)

### Phase 0: Spike validation [4h, FIRST day]

Run Spikes 2, 3, 4 from `docs/SPIKE_PLAN.md`. Write results to
`track_d_eval/reports/spike_report.md`. Only proceed to Phase 1 if all
three are PASS or PARTIAL with documented mitigation.

### Phase 1: Project skeleton [4h]

Create Gradle project at `track_b_android/`:

```
track_b_android/
├── settings.gradle.kts
├── build.gradle.kts
├── gradle.properties
├── app/
│   ├── build.gradle.kts
│   ├── proguard-rules.pro
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── kotlin/com/senti/
│       │   ├── SentiApplication.kt            (Hilt entry)
│       │   ├── MainActivity.kt
│       │   ├── ui/
│       │   ├── audio/
│       │   ├── inference/
│       │   ├── domain/
│       │   ├── data/
│       │   ├── di/
│       │   └── service/
│       ├── res/
│       │   ├── values/
│       │   │   ├── strings.xml                (PT-BR default)
│       │   │   └── colors.xml
│       │   └── values-en/strings.xml          (EN-US)
│       └── assets/
│           ├── signals_taxonomy.json          (copy from shared/)
│           ├── classifier_prompt.txt          (copy from shared/prompts/)
│           ├── gemma4-e2b.task                (DO NOT commit — download script provided)
│           └── whisper-tiny-pt.gguf           (DO NOT commit — download script provided)
└── scripts/
    └── download_models.sh
```

`AndroidManifest.xml` permissions:

```xml
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
<uses-permission android:name="android.permission.FOREGROUND_SERVICE_MICROPHONE" />
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
<uses-permission android:name="android.permission.WAKE_LOCK" />
<uses-permission android:name="android.permission.INTERNET" /> <!-- for FCM if used -->
```

DO NOT request `CALL_PHONE`, `READ_CALL_LOG`, `READ_PHONE_STATE`, `PROCESS_OUTGOING_CALLS`.

Dependencies in `app/build.gradle.kts`:

```kotlin
implementation(platform("androidx.compose:compose-bom:2024.06.00"))
implementation("androidx.compose.material3:material3")
implementation("androidx.compose.ui:ui-tooling-preview")
implementation("androidx.activity:activity-compose:1.9.0")
implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.0")
implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.0")
implementation("androidx.lifecycle:lifecycle-service:2.8.0")

implementation("com.google.dagger:hilt-android:2.51")
ksp("com.google.dagger:hilt-android-compiler:2.51")
implementation("androidx.hilt:hilt-navigation-compose:1.2.0")

implementation("androidx.room:room-runtime:2.6.1")
implementation("androidx.room:room-ktx:2.6.1")
ksp("androidx.room:room-compiler:2.6.1")

implementation("com.google.mediapipe:tasks-genai:0.10.18")  // CHECK LATEST

implementation("com.jakewharton.timber:timber:5.0.1")
implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.0")
implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.3")

testImplementation("junit:junit:4.13.2")
androidTestImplementation("androidx.test.ext:junit:1.1.5")
androidTestImplementation("androidx.compose.ui:ui-test-junit4")
```

### Phase 2: Domain layer (Kotlin replicate of Pydantic) [3h]

**Files: `app/src/main/kotlin/com/senti/domain/`**

- `ScamSignal.kt` — enum (10 values)
- `RiskLevel.kt` — enum (3 values)
- `AlertLevel.kt` — enum (3 values)
- `Language.kt` — enum
- `Classification.kt` — data classes: `CallSegmentInput`, `CallSegmentClassification`, `CallState`
- `SignalSeverity.kt` — enum + canonical map
- `DecisionEngine.kt` — direct port of Python `decision_engine.py`

CRITICAL: schemas MUST match Python field-for-field. Cross-check with
`shared/schemas/classification.py` line by line.

Unit tests in `app/src/test/kotlin/com/senti/domain/DecisionEngineTest.kt`:
- Mirror the test cases from `track_a_desktop/tests/test_decision_engine.py`
- Same inputs MUST produce same outputs as Python version

### Phase 3: Audio capture service [5h]

**Files: `app/src/main/kotlin/com/senti/audio/` and `service/`**

- `AudioCaptureService.kt` — foreground service
  - `onStartCommand`: start AudioRecord (16kHz mono PCM 16-bit, source MIC)
  - `onStartCommand`: call `startForeground(NOTIFICATION_ID, notification, FOREGROUND_SERVICE_TYPE_MICROPHONE)`
  - Coroutine reads AudioRecord buffer, emits 1024-sample chunks via Flow
  - On `onDestroy`: release AudioRecord, stop Flow

- `AudioBuffer.kt` — in-memory ring buffer holding last 30s of PCM
  - Thread-safe, coroutine-friendly
  - `appendChunk(samples: ShortArray)`
  - `windowFrom(t_start: Long, t_end: Long): ShortArray`

- `AudioFlowManager.kt` — emits 5-second chunks with 1-second overlap to consumers

Permissions handling in `MainActivity`:
- Request `RECORD_AUDIO` at runtime
- Request `POST_NOTIFICATIONS` on Android 13+
- Show rationale if denied

### Phase 4: STT integration [5h]

**Files: `app/src/main/kotlin/com/senti/audio/`**

Option A (preferred if spike 3 passed cleanly):
- Embed whisper.cpp as a prebuilt `.so` library
- `WhisperBridge.kt` — JNI wrapper
- Load model from `assets/whisper-tiny-pt.gguf`
- `transcribe(samples: ShortArray, sampleRate: Int): String`

Option B (fallback):
- Use `whisper.android` library from ggerganov repo as Gradle dependency or vendored

Wire up: `AudioFlowManager` → `WhisperBridge` → `Flow<TranscriptSegment>`

### Phase 5: Inference layer [6h]

**Files: `app/src/main/kotlin/com/senti/inference/`**

- `PromptTemplate.kt`
  - Loads `assets/classifier_prompt.txt` (== `shared/prompts/classifier_v1.txt`)
  - Builds messages list: system + user with JSON-formatted CallSegmentInput

- `ScamClassifier.kt` — interface
  ```kotlin
  interface ScamClassifier {
      suspend fun classify(input: CallSegmentInput): CallSegmentClassification
  }
  ```

- `MediaPipeClassifier.kt` — implementation
  - Uses `LlmInference` from `com.google.mediapipe.tasks.genai`
  - Initializes with model path from app's internal storage
  - `setMaxTokens(512)`, `setTopK(40)`, `setTemperature(0.0)` for deterministic
  - Sends prompt as string, expects JSON in response (function calling support
    in MediaPipe LLM Inference is limited; fallback to JSON mode via prompt)
  - Parses JSON output with kotlinx.serialization
  - Validates field-by-field; retries up to 2x on parse failure

- `ModelManager.kt` — loads/unloads models
  ```kotlin
  enum class ModelTier { E2B, E4B }
  class ModelManager {
      suspend fun load(tier: ModelTier): LlmInference
      suspend fun unload(): Unit
      val currentTier: StateFlow<ModelTier?>
  }
  ```

- `RoutingClassifier.kt` — implements E2B → E4B fallback per CONTRACTS.md §3
  ```kotlin
  class RoutingClassifier(
      private val modelManager: ModelManager,
  ) : ScamClassifier {
      override suspend fun classify(input: CallSegmentInput): CallSegmentClassification {
          // 1. Ensure E2B loaded, classify
          // 2. If confidence < 0.7 OR needs_deeper_analysis:
          //    a. Unload E2B, load E4B, reclassify
          //    b. Unload E4B, reload E2B
          //    c. Return E4B result
          // 3. Enforce max_fallback_per_call (3) per call_id
      }
  }
  ```

### Phase 6: UI [6h]

**Files: `app/src/main/kotlin/com/senti/ui/`**

Compose screens:

- `OnboardingScreen.kt` — first launch: permissions, language, trusted contact (optional), consent
- `ListeningScreen.kt` — main screen
  - State: IDLE → LISTENING → ALERT
  - IDLE: large green button "ESCUTAR" (64sp text, 88dp touch target)
  - LISTENING: large yellow circle, "Escutando..." text, animated pulse
  - ALERT yellow: yellow card with detected signals + suggested action
  - ALERT red: red card, large STOP icon, list of signals, action "DESLIGUE"
- `HistoryScreen.kt` — list of past sessions with classification
- `SettingsScreen.kt` — trusted contact, log export, language, disclaimers

Theme:
- `HighContrastTheme.kt` — defines colors, typography
- Body 24sp minimum, titles 32-48sp, hero text 56sp

State management via ViewModel + StateFlow:

- `ListeningViewModel.kt`
  - `state: StateFlow<ListeningUiState>`
  - Subscribes to `CallStateRepository` (which subscribes to DecisionEngine)
  - `onStartListening()`, `onStopListening()`

### Phase 7: Persistence and audit [3h]

**Files: `app/src/main/kotlin/com/senti/data/`**

Room entities (mirror CONTRACTS.md §4):
- `CallSessionEntity`
- `CallSegmentEntity`
- `AlertEventEntity`

DAOs + Database class. ViewModel for `HistoryScreen`.

Export-as-JSON feature in Settings.

### Phase 8: TTS + Notifications [3h]

**Files: `app/src/main/kotlin/com/senti/ui/`**

- `AudioAlertController.kt`
  - Uses Android `TextToSpeech`
  - Initializes for PT-BR + EN-US
  - `speakAlert(text: String, language: Language)`
  - Fired by `ListeningViewModel` when `should_play_audio_alert == true`

- `FamilyNotifier.kt` (optional, stretch)
  - Uses Firebase Cloud Messaging
  - Sends metadata-only message to trusted contact's device
  - Sample payload: `{"call_id": "...", "risk_level": "danger", "timestamp": ...}`
  - **Never includes audio or transcript**

### Phase 9: Testing on physical device [4h]

- Install APK on physical 4GB+ Android device
- Test: start service, play scam audio on second device's speaker, verify capture
- Test: full pipeline runs without crash for 5 minutes
- Test: alert UI appears within 10s of clear scam signals
- Measure: actual end-to-end latency, RAM usage, battery drain per minute

### Phase 10: Documentation [2h]

In `track_b_android/`:
- `README.md` — build, install, run, test instructions
- `LIMITATIONS.md` — device requirements, known issues
- `PROGRESS.md` — continuous updates
- `SBOM.md` — dependency licenses

---

## Acceptance criteria for Track B

| Criterion | How to verify |
|---|---|
| App compiles to APK | `./gradlew assembleDebug` |
| App installs and launches on 4GB+ device | `adb install`, manual launch |
| Foreground service runs 5+ minutes without being killed | logcat monitoring |
| Audio capture loop produces valid 16kHz PCM | dump to file, inspect |
| Whisper transcribes PT-BR test audio with recognizable output | Manual review |
| MediaPipe LLM Inference loads Gemma 4 E2B model | logcat, no OOM |
| End-to-end: audio → classification → UI update < 10s | Stopwatch on demo |
| UI passes accessibility heuristics (font, contrast, touch) | TalkBack test |
| Audit log captures all classifications | Room inspector |
| E2B → E4B routing triggers on confidence < 0.7 (if Phase 5.5 stretch done) | Unit test on RoutingClassifier |
| LIMITATIONS.md is honest and complete | Manual review |

---

## What you do NOT do

- Modify `shared/`, `CONTRACTS.md`, `docs/SPEC.md`, `docs/ETHICS.md`
- Touch `track_a_desktop/`, `track_c_dataset/`, `track_d_eval/`
- Use `VOICE_CALL` audio source
- Request `CALL_PHONE`, `READ_CALL_LOG`, `READ_PHONE_STATE`
- Use any cloud LLM
- Add analytics, telemetry, or crash reporting (Firebase Crashlytics etc.)
- Disguise the app as another app
- Persist audio to disk

---

## Bailout protocol

Pre-spike failure scenarios:

| Failure | Bailout |
|---|---|
| MediaPipe LLM Inference does not support Gemma 4 yet | Use Gemma 3 4B as stand-in, document upgrade path |
| MediaPipe entirely blocked | Fallback to `llama.cpp Android` (https://github.com/ggerganov/llama.cpp/tree/master/examples/llama.android) |
| whisper.cpp NDK build fails | Use pre-built `whisper.android` example library directly |
| Foreground service consistently killed | Add `dontkillmyapp.com` instructions to onboarding; document limitation |
| Cannot test on physical device | Document this in LIMITATIONS.md; emulator demo acceptable for video if labeled |

Worst case: deliver a partial Android app that compiles, runs, and demonstrates
the key components (mic capture, STT, inference) in a constrained scenario,
even if not the full real-time pipeline. Track A's desktop pipeline carries
the algorithmic story.
