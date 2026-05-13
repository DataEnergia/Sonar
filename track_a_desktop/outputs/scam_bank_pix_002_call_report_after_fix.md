# Senti Call Report

## Decision

- Source JSON: `outputs\scam_bank_pix_002_call_report_after_fix.json`
- Call ID: `call_cd70ce726f16`
- Language: `pt-BR`
- Duration: `17.268s`
- Final risk: **DANGER**
- Alert level: **RED**
- Play audio alert: `true`
- Notify family: `false`

## User-Facing Guidance

**Alerta vermelho:** pause a conversa, nao informe dados, nao faca pagamentos e confirme por um canal oficial.

> Sinais fortes de possível golpe foram detectados. Pause a conversa e confirme por outro canal.

## Top Signals

- `urgency_pressure`
- `authority_claim`
- `financial_request`

## Segment Evidence

| # | Segment ID | Risk | Confidence | Signals | Transcript excerpt | Suggested action |
|---:|---|---|---:|---|---|---|
| 1 | `call_cd70ce726f16_seg_001` | **suspicious** | 0.95 | `urgency_pressure`, `authority_claim` | Dona Ana, a cuja e da segurança do banco. Sua conta será bloqueada em poucos minutos por tentativa de fraude. | Pause a conversa e confirme por um canal oficial antes de agir. |
| 2 | `call_cd70ce726f16_seg_002` | **suspicious** | 0.85 | `authority_claim`, `urgency_pressure`, `financial_request` | Ok, e o preciso fez esse. Faca agora o Mpix de teste para achar que vou informar. | Pause a conversa e confirme por um canal oficial antes de agir. |
| 3 | `call_cd70ce726f16_seg_003` | **suspicious** | 0.85 | none | O valor volta automaticamente quando o o sistema valida. | Verifique a legitimidade da transação antes de prosseguir. |

## Audit Details

- Audit rationale: `risk=danger; signals=['authority_claim', 'financial_request', 'urgency_pressure']; rolling_window_segments=['call_cd70ce726f16_seg_001', 'call_cd70ce726f16_seg_002', 'call_cd70ce726f16_seg_003']`
- Model versions: `classifier=gemma4:e2b, stt=whisper-tiny`

## Interpretation

A decisao final chegou a `danger` porque ao menos um sinal critico ou combinacao forte foi agregado pela Decision Engine.
