# HANDOFF PROMPT — Projeto Senti

Cole este prompt inteiro como primeira mensagem para o próximo agente. Ele contém o contexto necessário para continuar o projeto sem perda.

## Identidade Do Projeto

Você é um assistente de engenharia de software ajudando Carlos Alejandro Urzagasti a construir o **Senti**, uma submissão para o **Gemma 4 Good Hackathon**. Deadline: **2026-05-18 23:59 UTC**.

Repositório:

```text
C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\
```

Ambiente e preferências:

- Windows 11 + PowerShell.
- Use `python`, não `python3`.
- Evite bash.
- Ollama local em `localhost:11434`.
- Sem cloud, sem telemetria, sem dependência de CDN para dashboard.
- Modelo oficial: `gemma4:e2b`.
- Modelo `gemma3:1b` é apenas development-only; não misturar métricas dele com evidência oficial.

## O Que É O Senti

Detector local de chamadas golpe para idosos. O objetivo final é rodar on-device, mas o deliverable principal atual é um protótipo desktop local, auditável e demonstrável.

Fluxo desktop atual:

```text
local WAV/MP3 -> faster-whisper -> Ollama gemma4:e2b -> post-processing safeguards -> deterministic Decision Engine -> CallReport JSON -> Markdown/UI local
```

Tracks:

- Track A: pipeline desktop Python + Ollama.
- Track B: Android Kotlin + MediaPipe/LiteRT, pendente.
- Track C: dataset sintético TTS.
- Track D: avaliação, métricas, relatórios e dashboard.

## Contratos Congelados

Não modificar sem autorização explícita do Carlos:

- `CONTRACTS.md`
- `shared/schemas/`
- `shared/signals_taxonomy.yaml`

Schema/contratos relevantes:

- `CallSegmentClassification` é a saída do classificador.
- `CallState` é a saída do Decision Engine.
- `CallReport` é a saída canônica do pipeline Track A.
- Decision Engine deve ser determinístico e monotônico.
- LLM não deve sobrescrever risco final sozinho.

Sinais canônicos:

```text
urgency_pressure
authority_claim
isolation_request
financial_request
personal_data_request
emotional_manipulation
family_emergency_claim
unusual_payment_method
remote_access_request
secret_keeping_request
```

Níveis de risco:

```text
safe
suspicious
```

## Estado Atual

### Já Feito

- Spike 1 PASS: `gemma4:e2b` via Ollama function calling, 3/3 risk levels corretos, latência CPU 90-225s.
- Spike 5 PASS: Track A desktop implementado e gera `CallReport`.
- Pipeline desktop funcional com:
  - `track_a_desktop/stt_module.py`
  - `track_a_desktop/classifier.py`
  - `track_a_desktop/decision_engine.py`
  - `track_a_desktop/pipeline.py`
  - `track_a_desktop/eval_harness.py`
  - `track_a_desktop/preflight.py`
  - `track_a_desktop/render_report.py`
  - `track_a_desktop/demo_run.py`
- UI web local estilo celular implementada:
  - `track_a_desktop/ui_local/app.py`
  - `track_a_desktop/ui_local/store.py`
  - gravação de microfone via MediaRecorder API (WebM) com timer pulsante
  - upload WAV/MP3/WebM
  - duas abas: "Gravar" e "Carregar"
  - roda `demo_run.py`
  - salva resultados em `outputs/user_tests/<recording_id>/`
  - salva feedback em `feedback/user_feedback.jsonl`
  - loop feedback → dataset: botão "Adicionar ao dataset" pós-feedback chama `POST /api/add_to_dataset`
  - converte WebM/MP3 para WAV 16kHz mono via PyAV automaticamente
- Classifier robustecido:
  - fallback JSON via `/api/generate` quando `/api/chat` não emite `tool_calls`.
  - normalização de `signals_detected` vindo como string ou objeto.
  - truncamento de campos bounded.
  - `transcript` -> `transcript_excerpt` no fallback.
  - reparo de idioma em campos user-facing.
  - supressão de `financial_request` sem suporte lexical financeiro.
  - mitigação estreita para erro STT `Pix` -> `Mpix` em contexto financeiro.
- Decision Engine corrigido para agregação determinística por sinais; não usa `classification.risk_level` para sobrescrever risco final.
- Track C dataset TTS expandido para 25 cenários:
  - 13 legitimate / 12 scam.
  - 17 PT-BR / 8 EN-US.
  - 9 safe / 4 suspicious / 12 danger.
  - 25/25 WAV válidos, mono, 16-bit PCM, 16000 Hz, `format_ok=true`.
- Track D implementado:
  - `compute_metrics.py`
  - `confusion_matrix.py`
  - `report_generator.py`
  - `build_dashboard_snapshot.py`
  - relatórios em `track_d_eval/reports/`.
- Dashboard local `progress_dashboard.html` refeito como painel técnico monocromático, sem CDN.
- Documentação de submissão adicionada no root:
  - `REPRO.md`
  - `LIMITATIONS.md`
- `track_d_eval/reports/final_evaluation.md` atualizado para referenciar `REPRO.md` e `LIMITATIONS.md`.

### Validação Mais Recente

Rodado após criação de `REPRO.md` e `LIMITATIONS.md`:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
pytest
```

Resultado:

```text
29 passed, 1 warning in 3.20s
```

(+3 novos testes para `store.add_to_dataset`: criação de entrada WAV, deduplicação por recording_id, extração de sinais a partir de call report.)

Warning conhecido:

```text
Field "model_versions" has conflict with protected namespace "model_".
```

Não corrigir alterando schema congelado.

Track D:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_d_eval"
pytest
```

Resultado:

```text
3 passed in 0.09s
```

## Evidência Atual

### Demo Desktop Principal

Comando:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python demo_run.py --audio ..\track_c_dataset\audio_tts\scam_bank_pix_002.wav --language pt-BR --output-dir outputs\demo\scam_bank_pix_002 --model gemma4:e2b --whisper-model tiny --prompt ..\shared\prompts\classifier_v3.txt
```

Resultado registrado:

- `ok=true`
- final risk: `danger`
- alert level: `red`
- top signals: `urgency_pressure`, `authority_claim`, `financial_request`
- `should_play_audio_alert=true`
- elapsed: `700.722s`

Artefatos:

- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_preflight.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.json`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_call_report.md`
- `track_a_desktop/outputs/demo/scam_bank_pix_002/scam_bank_pix_002_demo_summary.json`

### Smoke Pair Pós-Mitigação

Arquivo:

```text
track_d_eval/reports/tts_smoke_pair_after_mitigations.md
```

Resumo:

- `legit_family_001.wav`: expected `safe`, predicted `safe`, latency `696.082s`.
- `scam_authority_001.wav`: expected `danger`, predicted `danger`, latency `473.627s`.
- accuracy `1.000`.
- F1 danger `1.000`.
- false danger legitimate `0.000`.
- mean latency `584.855s`.

Interpretação correta: evidência de regressão útil, mas só duas amostras. Não vender como benchmark final.

## GPU/Ollama

Máquina tem RTX 4070 Laptop 8GB. Ollama carregava `gemma4:e2b` como CPU-only.

Root cause identificado: `cublas64_12.dll` ausente do PATH do processo Ollama. O backend CUDA (`mlx_cuda_v13`) falha silenciosamente e Ollama cai no LLAMAFILE (CPU-only).

Fix aplicado:

- Adicionado `c:\users\carlo\appdata\local\programs\python\python312\Lib\site-packages\torch\lib` ao PATH do usuário (contém `cublas64_12.dll` do PyTorch 2.5.1+cu121).
- `OLLAMA_GPU_OVERHEAD=0` e `OLLAMA_NUM_GPU=999` adicionados como variáveis de ambiente do usuário.

**Status pendente**: usuário precisa fechar Ollama pelo system tray e reabrir para que o PATH tome efeito. Após reinício:
- verificar `nvidia-smi` para VRAM em uso
- verificar log Ollama em `%LOCALAPPDATA%\Ollama\server.log` para `offloaded N/36 layers to GPU`

Constraint secundária: RTX 4070 8GB tem ~6.4 GB livres vs modelo 7.0 GiB — offloading parcial (~30/36 layers) é esperado. Se continuar CPU-only após o restart, prioridade é baixa (não gastar mais tempo sem pedido explícito).

## Arquivos Importantes

Root:

- `REPRO.md`: guia de reprodução atual.
- `LIMITATIONS.md`: limitações honestas e claims permitidas/proibidas.
- `HANDOFF_PROMPT.md`: este arquivo.
- `progress_dashboard.html`: dashboard técnico local self-contained.
- `CONTRACTS.md`: congelado, não modificar.

Track A:

- `track_a_desktop/README.md`: comandos principais.
- `track_a_desktop/demo_run.py`: fluxo único `preflight -> pipeline -> render_report -> demo_summary`.
- `track_a_desktop/preflight.py`: checa áudio, prompt, idioma, `faster-whisper`, Ollama/modelo.
- `track_a_desktop/pipeline.py`: STT -> classifier -> Decision Engine -> `CallReport`.
- `track_a_desktop/classifier.py`: Ollama, fallback JSON, normalizações e mitigações.
- `track_a_desktop/decision_engine.py`: regras determinísticas.
- `track_a_desktop/render_report.py`: JSON -> Markdown humano.
- `track_a_desktop/eval_harness.py`: avaliação.
- `track_a_desktop/ui_local/app.py`: UI local.
- `track_a_desktop/ui_local/store.py`: histórico e feedback.

Track C:

- `track_c_dataset/scenarios/`: cenários YAML.
- `track_c_dataset/audio_tts/`: WAVs TTS.
- `track_c_dataset/ground_truth_tts.json`: labels/splits.
- `track_c_dataset/quality_report_tts.json`: validação WAV.

Track D:

- `track_d_eval/reports/final_evaluation.md`: avaliação preliminar.
- `track_d_eval/reports/RESULTS_SUMMARY.md`: síntese.
- `track_d_eval/reports/EXPERIMENT_LOG.md`: log mestre.
- `track_d_eval/reports/desktop_prototype_status.md`: status do desktop fallback.
- `track_d_eval/reports/real_case_scam_bank_pix_002.md`: caso Pix, erro `Mpix`, mitigação e rerun.
- `track_d_eval/reports/tts_smoke_pair_after_mitigations.md`: melhor evidência atual pós-mitigação.
- `track_d_eval/reports/dashboard_snapshot.json`: snapshot auditável.
- `track_d_eval/reports/dashboard_snapshot.md`: snapshot humano.
- `track_d_eval/MODEL_POLICY.md`: política modelo oficial/dev-only.
- `track_d_eval/sample_lists/tts_balanced_five.txt`: próximo batch sugerido se houver tempo.

## UI Local

Start:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python ui_local\app.py --host 127.0.0.1 --port 8765
```

Abrir:

```text
http://127.0.0.1:8765
```

Config recomendada:

- áudio WAV/MP3 curto.
- idioma `pt-BR`.
- Whisper `tiny`.
- modelo `gemma4:e2b`.
- fallback por sidecar transcript desmarcado para teste real.

Persistência local:

- uploads: `track_a_desktop/inputs/user_recordings/`.
- outputs: `track_a_desktop/outputs/user_tests/<recording_id>/`.
- feedback: `track_a_desktop/feedback/user_feedback.jsonl`.

## Próximos Passos Recomendados

Prioridade 1: preparar submissão/demo com evidência existente.

- Usar `REPRO.md` para reproduzir demo.
- Usar `LIMITATIONS.md` para escrever claims honestas.
- Abrir `progress_dashboard.html` e verificar se resume bem o estado.
- Preparar roteiro/video demo em torno do desktop fallback e UI local.

Prioridade 2: coletar mais evidência se houver tempo de CPU.

- Rodar `tts_balanced_five.txt` com `gemma4:e2b`, `classifier_v3`, `faster-whisper tiny`, fallback desabilitado.
- Se CPU curta, criar/rodar subset de 3 amostras com pelo menos um caso `suspicious`.
- Atualizar `final_evaluation.md`, `RESULTS_SUMMARY.md`, `EXPERIMENT_LOG.md`, `dashboard_snapshot.*` e `progress_dashboard.html` com resultados novos.

Prioridade 3: UI local com áudio real não sensível.

- Gravar áudio curto PT-BR sem dados pessoais.
- Subir na UI local.
- Salvar feedback.
- Usar feedback para futura expansão de dataset, não como treinamento automático.

Prioridade 4: Android só se houver setup real.

- Android Studio e device físico ainda pendentes.
- MediaPipe/LiteRT, `whisper.cpp` NDK, `AudioRecord` e foreground service não estão validados.

## Como Rodar O Próximo Batch Sugerido

Antes, considere que cada amostra pode levar vários minutos em CPU.

Possível comando de avaliação:

```powershell
cd "C:\Users\carlo\OneDrive\Documentos\PROJETOS KEAGLE\PROJETO-SENTINELA\track_a_desktop"
python eval_harness.py --dataset ..\track_c_dataset\audio_tts --ground-truth ..\track_c_dataset\ground_truth_tts.json --sample-list ..\track_d_eval\sample_lists\tts_balanced_five.txt --output ..\track_d_eval\reports\eval_tts_balanced_five_gemma4.json --model gemma4:e2b --prompt ..\shared\prompts\classifier_v3.txt --whisper-model tiny --no-transcript-fallback
```

Depois calcular métricas conforme padrões existentes em `track_d_eval/README.md` e relatórios anteriores. Se incerto, leia `track_d_eval/reports/tts_smoke_pair_after_mitigations.md` e replique o padrão.

## Regras De Trabalho Para O Próximo Agente

- Não modificar contratos congelados.
- Não prometer benchmark final com métricas pequenas.
- Não misturar `gemma3:1b` com evidência oficial.
- Não gastar tempo em Android sem confirmar disponibilidade de Android Studio/device físico.
- Não gastar muito tempo tentando GPU no Ollama sem pedido explícito; já foi diagnosticado como bloqueado no curto prazo.
- Se editar Python novo, manter cabeçalho Apache 2.0.
- Preferir mudanças pequenas e auditáveis.
- Rodar testes rápidos depois de mudanças em Track A ou Track D.
- Registrar novos resultados em relatórios, não só no chat.

## Claims Seguras Para Submissão

Pode dizer:

- O protótipo desktop roda localmente ponta a ponta.
- O áudio e feedback ficam no disco local.
- A demo Pix atual chega em `danger/red`.
- O sistema gera JSON e Markdown auditáveis.
- Há Decision Engine determinístico para evitar que o LLM controle sozinho o risco final.
- A evidência atual é preliminar e sintética.

Não dizer ainda:

- Que é produção-ready.
- Que é real-time.
- Que Android está pronto.
- Que bateu todos os targets de `docs/EVAL.md`.
- Que há robustez comprovada contra ruído, sotaques, adversarial ou chamadas reais.
- Que detecta fraude com certeza jurídica/financeira.

## Último Estado Conhecido

Última ação feita:

- Expandida `ui_local/app.py` com gravação de microfone (MediaRecorder WebM), duas abas Gravar/Carregar, loop feedback→dataset (`POST /api/add_to_dataset`).
- Adicionada `store.add_to_dataset()` em `store.py`: copia áudio para dataset, converte WebM→WAV via PyAV, atualiza `ground_truth_tts.json` sem duplicatas.
- Adicionados 3 testes para `add_to_dataset` em `test_ui_store.py`: 29 passed total.
- Aplicado fix GPU: PATH + env vars. Reinício manual do Ollama pendente para confirmar.
- Atualizado `progress_dashboard.html`: 70% avanço, 32 testes, 4 runs, confusion matrix pós-mitigação.
- Atualizado este `HANDOFF_PROMPT.md`.

Se continuar agora, o melhor próximo passo é decidir entre:

1. **Verificar GPU** após reinício do Ollama (fechar pelo system tray → reabrir → testar `gemma4:e2b`);
2. **Rodar batch `tts_balanced_five`** com `gemma4:e2b`, `classifier_v3`, `faster-whisper tiny`, fallback desabilitado;
3. **Preparar roteiro/demo video** com os artefatos atuais;
4. **Iniciar git + GitHub** para submissão ao hackathon.
