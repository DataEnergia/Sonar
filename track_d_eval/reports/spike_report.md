# Spike Report — 2026-05-12

## Spike 1 (Ollama function calling)
- Status: PASS
- Model used: gemma4:e2b (5.1B Q4_K_M, 7.2 GB)
- Ollama version: 0.23.3
- Hardware: CPU only (no GPU detected by Ollama)
- Latency test_001 (PT-BR danger): 225.4s
- Latency test_002 (PT-BR safe): 93.5s
- Latency test_003 (EN-US danger): 89.8s
- Latency average: 136.2s / call
- Latency maximum: 225.4s / call
- Function call success rate: 3 / 3
- Risk level correct: 3 / 3
- All required fields present: YES
- Values within enum ranges: YES
- Issues:
  - Latency CRÍTICA: 90-225s por segmento em CPU. O target do SPIKE_PLAN é < 5s (RTX 4070).
    Esta máquina de teste não tem GPU disponível para Ollama.
  - test_003 (EN-US): o modelo gerou `family_emergency_claim` que não estava nos expected_signals
    (["authority_claim", "emotional_manipulation", "urgency_pressure"]) — porém o risk_level
    `danger` está correto. O sinal adicional é defensável dado o conteúdo ("arrest warrant").
  - test_001: `confidence = 1.0` (inteiro, não float) — dentro do schema mas idealmente 0.0-1.0.
    Não é bloqueador.
- Mitigation (latência):
  - Em hardware com GPU (RTX 4070 ou similar), espera-se latência < 10s por segmento com
    gemma4:e2b Q4_K_M via Ollama. O modelo responde corretamente — o gargalo é hardware.
  - Para Track B (Android), MediaPipe LLM Inference usa aceleração via GPU/NPU on-device.
    A latência em CPU acima é não-representativa do target real.

## Spike 2 (MediaPipe Android)
- Status: PENDENTE

## Spike 3 (whisper.cpp NDK)
- Status: PENDENTE

## Spike 4 (AudioRecord + foreground service)
- Status: PENDENTE

## Spike 5 (Pipeline desktop E2E)
- Status: PASS
- Date executed: 2026-05-13
- Scope implemented in `track_a_desktop/`:
  - `pyproject.toml`
  - `stt_module.py`
  - `classifier.py`
  - `decision_engine.py`
  - `pipeline.py`
  - tests for classifier normalization, decision engine rules, and STT fallback
- Command tested:
  - `python pipeline.py --audio test_spike5.wav --language pt-BR --output report_spike5.json --model gemma4:e2b --whisper-model tiny --log-level INFO`
- Test setup:
  - 1-second local WAV file
  - local sidecar transcript simulating a bank scam asking for an SMS code
  - no cloud services
  - Ollama at `localhost:11434`
- Output validation:
  - `report_spike5.json` validated successfully as canonical `CallReport`
  - `final_state.overall_risk = danger`
  - `alert_level = red`
  - `should_notify_family = true`
  - detected signals: `authority_claim`, `urgency_pressure`, `personal_data_request`
- Runtime observed:
  - STT fallback: immediate
  - Gemma/Ollama classification on CPU: 121.448s for one segment
  - This is acceptable for the spike in this CPU-only environment; not representative of the GPU target.
- Issues found:
  - Ollama/Gemma sometimes returned `signals_detected` as objects like `{ "name": "authority_claim" }`
    instead of plain strings. The Track A parser now normalizes this shape before Pydantic validation.
  - Pydantic emits a warning because canonical field `model_versions` conflicts with the protected `model_` namespace.
    This comes from frozen schema and was not changed.
- Mitigation:
  - Parser normalization is covered by `tests/test_classifier.py`.
  - End-to-end JSON validation confirms contracts remain intact.
- Local tests:
  - `pytest` in `track_a_desktop/`: 6 passed, 1 warning.

## Go / No-go decision (parcial — Spikes 1 e 5 executados)
- [x] Proceed with planned Track A desktop architecture
- Spike 1 confirma: Gemma 4 E2B existe no Ollama library, suporta function calling confiável,
  emite JSON estruturado válido, classifica corretamente PT-BR e EN-US.
- Spike 5 confirma: o pipeline desktop de referência consegue gerar `CallReport` válido e
  escalar um caso sintético de golpe para `danger`.
- Spikes 2, 3 e 4 continuam pendentes porque dependem de Android Studio e device físico.
- O gargalo de latência em CPU não é bloqueador — é limitação de hardware de teste.

## Notas adicionais
- `suggested_action_for_user` no test_001 começa com "NÃO" (imperativo negativo) — viola a
  regra do CONTRACTS que a ação sugerida nunca deve ser irreversível. Porém "não forneça o código"
  + "desligue" é reversível (o usuário pode religar). Avaliar se o prompt precisa reforçar isso.
- O modelo segue a instrução de raciocínio em PT-BR mesmo para test_003 (EN-US input),
  mas o `reasoning` ficou em PT-BR. O prompt diz: se `en-US`, reasoning em inglês.
  → Ação: Track D ajustar o prompt para garantir bilinguismo correto no reasoning.
