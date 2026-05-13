import requests
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent
SYSTEM_PROMPT = (BASE_DIR / "shared" / "prompts" / "classifier_v1.txt").read_text(encoding="utf-8")
MODEL = "gemma4:e2b"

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
            "required": [
                "segment_id", "transcript_excerpt", "signals_detected",
                "risk_level", "confidence", "reasoning",
                "suggested_action_for_user", "needs_deeper_analysis"
            ]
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

results = []

for case in TEST_CASES:
    print(f"\n{'='*60}")
    print(f"=== {case['segment_id']} (esperado: {case['expected_risk']}) ===")
    print(f"Transcript: {case['transcript'][:80]}...")

    start = time.time()
    try:
        r = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": MODEL,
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
            },
            timeout=300
        )
        elapsed = time.time() - start
        data = r.json()

        msg = data.get("message", {})
        tool_calls = msg.get("tool_calls", [])

        if tool_calls:
            args = tool_calls[0]["function"]["arguments"]
            if isinstance(args, str):
                args = json.loads(args)

            got_risk = args.get("risk_level", "N/A")
            got_signals = args.get("signals_detected", [])
            pass_risk = got_risk == case["expected_risk"]

            print(f"\nFUNCTION CALL: classify_call_segment")
            print(json.dumps(args, indent=2, ensure_ascii=False))
            print(f"\nLatência: {elapsed:.1f}s")
            print(f"Risk: {got_risk} (esperado: {case['expected_risk']}) {'✓ PASS' if pass_risk else '✗ FAIL'}")
            print(f"Sinais: {got_signals}")

            results.append({
                "id": case["segment_id"],
                "function_call": True,
                "latency_s": round(elapsed, 1),
                "risk_pass": pass_risk,
                "got_risk": got_risk,
                "expected_risk": case["expected_risk"],
                "signals": got_signals
            })
        else:
            elapsed = time.time() - start
            print(f"\n!!! SEM FUNCTION CALL — resposta em texto puro:")
            print(msg.get("content", "(vazio)"))
            results.append({
                "id": case["segment_id"],
                "function_call": False,
                "latency_s": round(elapsed, 1),
                "risk_pass": False,
                "raw": msg.get("content", "")
            })

    except Exception as e:
        elapsed = time.time() - start
        print(f"\nERRO: {e}")
        results.append({"id": case["segment_id"], "function_call": False, "error": str(e)})

print(f"\n{'='*60}")
print("RESUMO DO SPIKE 1")
print(f"{'='*60}")
fc_ok = sum(1 for r in results if r.get("function_call"))
risk_ok = sum(1 for r in results if r.get("risk_pass"))
latencies = [r["latency_s"] for r in results if "latency_s" in r]
print(f"Function call emitido: {fc_ok}/{len(results)}")
print(f"Risk level correto:    {risk_ok}/{len(results)}")
print(f"Latência média:        {sum(latencies)/len(latencies):.1f}s" if latencies else "N/A")
print(f"Latência máxima:       {max(latencies):.1f}s" if latencies else "N/A")
status = "PASS" if fc_ok == len(results) and risk_ok == len(results) else \
         "PARTIAL" if fc_ok > 0 else "FAIL"
print(f"\nStatus final: {status}")
