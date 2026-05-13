# Copyright 2026 Carlos Alejandro Urzagasti
# Licensed under the Apache License, Version 2.0

"""Local browser UI for testing Senti with user-provided audio."""

from __future__ import annotations

import argparse
import cgi
import json
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

CURRENT_DIR = Path(__file__).resolve().parent
TRACK_A_DIR = CURRENT_DIR.parent
REPO_ROOT = TRACK_A_DIR.parent
if str(TRACK_A_DIR) not in sys.path:
    sys.path.insert(0, str(TRACK_A_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from demo_run import run_demo  # noqa: E402
from shared.schemas.classification import Language  # noqa: E402
from ui_local.store import (  # noqa: E402
    add_to_dataset,
    new_recording_id,
    read_jsonl,
    save_feedback,
    summarize_call_report,
)

INPUT_DIR = TRACK_A_DIR / "inputs" / "user_recordings"
OUTPUT_DIR = TRACK_A_DIR / "outputs" / "user_tests"
FEEDBACK_PATH = TRACK_A_DIR / "feedback" / "user_feedback.jsonl"
PROMPT_PATH = REPO_ROOT / "shared" / "prompts" / "classifier_v3.txt"
DATASET_AUDIO_DIR = REPO_ROOT / "track_c_dataset" / "audio_tts"
GROUND_TRUTH_PATH = REPO_ROOT / "track_c_dataset" / "ground_truth_tts.json"


class SentiUiHandler(BaseHTTPRequestHandler):
    """HTTP handler for the local-only desktop UI."""

    server_version = "SentiLocalUI/0.2"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_html(_index_html())
            return
        if parsed.path == "/api/history":
            self._send_json({"items": read_jsonl(FEEDBACK_PATH, limit=50)})
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/analyze":
            self._handle_analyze()
            return
        if parsed.path == "/api/feedback":
            self._handle_feedback()
            return
        if parsed.path == "/api/add_to_dataset":
            self._handle_add_to_dataset()
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("[senti-ui] " + fmt % args + "\n")

    def _handle_analyze(self) -> None:
        form = cgi.FieldStorage(fp=self.rfile, headers=self.headers, environ={"REQUEST_METHOD": "POST"})
        audio_item = form["audio"] if "audio" in form else None
        if audio_item is None or not getattr(audio_item, "filename", None):
            self._send_json({"ok": False, "error": "missing_audio_file"}, status=HTTPStatus.BAD_REQUEST)
            return

        language = _field_value(form, "language", "pt-BR")
        model = _field_value(form, "model", "gemma4:e2b")
        whisper_model = _field_value(form, "whisper_model", "tiny")
        allow_fallback = _field_value(form, "allow_transcript_fallback", "false") == "true"

        recording_id = new_recording_id()
        raw_filename = str(audio_item.filename or "recording.webm")
        suffix = Path(raw_filename).suffix.lower() or ".webm"
        audio_path = INPUT_DIR / f"{recording_id}{suffix}"
        audio_path.parent.mkdir(parents=True, exist_ok=True)
        audio_path.write_bytes(audio_item.file.read())

        run_output_dir = OUTPUT_DIR / recording_id
        try:
            summary = run_demo(
                audio_path=audio_path,
                language=Language(language),
                output_dir=run_output_dir,
                model_name=model,
                whisper_model=whisper_model,
                prompt_path=PROMPT_PATH,
                require_real_stt=not allow_fallback,
            )
        except Exception as exc:
            self._send_json(
                {"ok": False, "recording_id": recording_id, "audio_file": str(audio_path), "error": str(exc)},
                status=HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        report_summary = summarize_call_report(Path(summary["call_report"])) if summary.get("ok") else None
        self._send_json(
            {
                "ok": summary.get("ok", False),
                "recording_id": recording_id,
                "audio_suffix": suffix,
                "summary": summary,
                "report": report_summary,
            }
        )

    def _handle_feedback(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"ok": False, "error": "invalid_json"}, status=HTTPStatus.BAD_REQUEST)
            return
        saved = save_feedback(FEEDBACK_PATH, payload)
        self._send_json({"ok": True, "feedback": saved})

    def _handle_add_to_dataset(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"ok": False, "error": "invalid_json"}, status=HTTPStatus.BAD_REQUEST)
            return

        recording_id = payload.get("recording_id", "")
        user_label = payload.get("user_label", "uncertain")
        user_corrected_risk = payload.get("user_corrected_risk", "safe")
        language = payload.get("language", "pt-BR")
        notes = payload.get("notes", "")

        # Locate audio file.
        audio_path: Path | None = None
        for suffix in (".webm", ".wav", ".mp3", ".m4a", ".ogg"):
            candidate = INPUT_DIR / f"{recording_id}{suffix}"
            if candidate.exists():
                audio_path = candidate
                break
        if audio_path is None:
            self._send_json(
                {"ok": False, "error": f"audio not found for recording_id={recording_id}"},
                status=HTTPStatus.NOT_FOUND,
            )
            return

        # Locate call report.
        report_dir = OUTPUT_DIR / recording_id
        report_candidates = list(report_dir.glob("*_call_report.json")) if report_dir.exists() else []
        report_path = report_candidates[0] if report_candidates else None

        try:
            entry = add_to_dataset(
                audio_src=audio_path,
                report_path=report_path,
                dataset_audio_dir=DATASET_AUDIO_DIR,
                ground_truth_path=GROUND_TRUTH_PATH,
                recording_id=recording_id,
                user_label=user_label,
                user_corrected_risk=user_corrected_risk,
                language=language,
                notes=notes,
            )
            self._send_json({"ok": True, "entry": entry})
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _send_html(self, html: str) -> None:
        body = html.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Senti local desktop test UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8765, type=int)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), SentiUiHandler)
    print(f"Senti UI  →  http://{args.host}:{args.port}")
    server.serve_forever()
    return 0


def _field_value(form: cgi.FieldStorage, name: str, default: str) -> str:
    value = form.getfirst(name, default)
    return str(value) if value is not None else default


def _index_html() -> str:  # noqa: PLR0915
    return r'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Senti</title>
  <style>
    :root{
      --bg:#e8edf4;--phone:#fff;--ink:#0f172a;--muted:#64748b;--line:#cbd5e1;
      --blue:#0f3d73;--green:#166534;--yellow:#92400e;--red:#7f1d1d;
      --soft:#f8fafc;--accent:#1d4ed8;
    }
    *{box-sizing:border-box;margin:0;padding:0}
    body{min-height:100vh;background:linear-gradient(135deg,#dde3ef,#f0f4f9);
         font-family:Inter,system-ui,Segoe UI,Arial,sans-serif;color:var(--ink);
         display:grid;place-items:center;padding:20px}
    .phone{width:min(440px,100%);background:var(--phone);border:10px solid #111827;
           border-radius:44px;box-shadow:0 32px 96px rgba(15,23,42,.22);overflow:hidden}
    .top{padding:24px 22px 14px;border-bottom:1px solid var(--line)}
    .top h1{font-size:2rem;letter-spacing:-.04em}
    .top p{color:var(--muted);font-size:.9rem;margin-top:3px}
    .screen{padding:16px;display:grid;gap:12px}
    .card{border:1px solid var(--line);border-radius:18px;padding:14px;background:var(--soft)}

    /* tabs */
    .tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:4px;
          background:#e2e8f0;border-radius:14px}
    .tab{border:0;background:transparent;border-radius:11px;padding:10px;
         font:inherit;font-weight:700;cursor:pointer;transition:.15s;color:var(--muted)}
    .tab.active{background:white;color:var(--ink);box-shadow:0 1px 4px rgba(0,0,0,.12)}

    /* config panel */
    .config-toggle{display:flex;align-items:center;justify-content:space-between;
                   cursor:pointer;user-select:none;font-weight:700;font-size:.9rem}
    .config-body{display:grid;gap:8px;margin-top:10px}
    .row2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
    label{display:block;font-weight:700;font-size:.85rem;margin-bottom:4px;color:var(--ink)}
    select,input[type=text]{width:100%;border:1px solid var(--line);border-radius:10px;
           padding:9px 10px;font:inherit;background:#fff}
    .small{font-size:.82rem;color:var(--muted)}
    .chk{display:flex;align-items:center;gap:6px;font-size:.85rem;cursor:pointer}

    /* recording panel */
    .rec-panel{display:grid;place-items:center;gap:12px;padding:10px 0}
    .mic-btn{width:80px;height:80px;border-radius:50%;border:0;
             background:var(--accent);color:white;font-size:2rem;cursor:pointer;
             box-shadow:0 4px 16px rgba(29,78,216,.4);transition:.15s}
    .mic-btn:hover{transform:scale(1.06)}
    .mic-btn.recording{background:#dc2626;animation:pulse 1.2s infinite}
    @keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(220,38,38,.4)}50%{box-shadow:0 0 0 14px rgba(220,38,38,0)}}
    .timer{font-size:1.4rem;font-weight:800;letter-spacing:.04em;color:var(--ink)}
    .rec-hint{font-size:.82rem;color:var(--muted);text-align:center}
    .stop-btn{border:2px solid #dc2626;color:#dc2626;background:transparent;
              border-radius:12px;padding:9px 22px;font:inherit;font-weight:700;cursor:pointer}

    /* upload panel */
    .upload-panel{display:grid;gap:10px}
    .file-input{width:100%;border:2px dashed var(--line);border-radius:12px;padding:20px;
                text-align:center;cursor:pointer;font:inherit;font-size:.9rem;color:var(--muted)}
    .file-input:hover{border-color:var(--accent)}

    /* action */
    .btn{width:100%;border:0;border-radius:16px;background:var(--blue);color:white;
         padding:15px;font-size:1.05rem;font-weight:850;cursor:pointer}
    .btn:disabled{opacity:.5;cursor:not-allowed}
    .btn.danger-btn{background:#991b1b}

    /* loader */
    .loader-bar{height:6px;background:#dbeafe;border-radius:99px;overflow:hidden;margin-top:6px}
    .loader-bar span{display:block;height:100%;width:40%;background:var(--accent);animation:load 1.1s infinite alternate}
    @keyframes load{from{margin-left:0}to{margin-left:60%}}

    /* result */
    .risk{border-radius:16px;padding:16px;color:white;margin-bottom:2px}
    .risk.safe{background:#15803d}.risk.suspicious{background:#92400e}.risk.danger{background:#991b1b}.risk.none{background:#475569}
    .risk h2{font-size:1.4rem;letter-spacing:.04em}
    .risk p{margin-top:4px;font-size:.9rem;opacity:.9}
    .pill{display:inline-block;border:1.5px solid rgba(255,255,255,.7);border-radius:999px;
          padding:3px 9px;margin:3px 2px;font-size:.8rem;font-weight:700}
    .sig-pill{display:inline-block;border:1px solid #94a3b8;border-radius:999px;
              padding:2px 8px;margin:2px;font-size:.78rem;color:#334155}
    .seg{border-top:1px solid var(--line);padding:9px 0}
    .seg-hdr{font-weight:700;font-size:.88rem;margin-bottom:3px}
    .mono{font-family:Consolas,monospace;font-size:.8rem;word-break:break-word;
          color:var(--muted);margin-top:3px}

    /* feedback */
    .fb-saved{font-size:.85rem;color:#166534;font-weight:700;padding:4px 0}
    .dataset-btn{width:100%;border:2px solid #166534;color:#166534;background:transparent;
                 border-radius:12px;padding:10px;font:inherit;font-weight:700;cursor:pointer;margin-top:6px}
    .dataset-btn:hover{background:#f0fdf4}
    .dataset-ok{font-size:.85rem;color:#166534;font-weight:700;text-align:center;padding:4px}

    /* history */
    .hist-list{max-height:200px;overflow-y:auto;display:grid;gap:6px;margin-top:6px}
    .hist-item{font-size:.8rem;border-left:3px solid var(--line);padding:4px 8px}
    .hist-item.scam{border-color:#dc2626}.hist-item.legitimate{border-color:#15803d}

    .hide{display:none!important}
    .seg-list{display:grid;gap:0}
  </style>
</head>
<body>
<section class="phone">
  <div class="top"><h1>Senti</h1><p>Detecção local de chamadas golpe</p></div>
  <div class="screen">

    <!-- TABS -->
    <div class="tabs">
      <button class="tab active" id="tab-rec" onclick="switchTab('rec')">Gravar</button>
      <button class="tab" id="tab-upl" onclick="switchTab('upl')">Carregar</button>
    </div>

    <!-- RECORDING PANEL -->
    <div class="card" id="panel-rec">
      <div class="rec-panel">
        <button class="mic-btn" id="mic-btn" onclick="toggleRecording()">🎤</button>
        <div class="timer hide" id="timer">00:00</div>
        <div class="rec-hint" id="rec-hint">Pressione para gravar o áudio da chamada</div>
        <button class="stop-btn hide" id="stop-btn" onclick="stopRecording()">Parar e analisar</button>
      </div>
    </div>

    <!-- UPLOAD PANEL -->
    <div class="card hide" id="panel-upl">
      <div class="upload-panel">
        <label>Arquivo de áudio (WAV, MP3, WebM)</label>
        <input class="file-input" type="file" id="file-input" accept="audio/*">
        <button class="btn" id="upload-btn" onclick="analyzeUpload()" disabled>Analisar arquivo</button>
      </div>
    </div>

    <!-- CONFIG -->
    <div class="card" id="config-card">
      <div class="config-toggle" onclick="toggleConfig()">
        <span>Configurações</span><span id="config-arrow">▾</span>
      </div>
      <div class="config-body" id="config-body">
        <div class="row2">
          <div><label>Idioma</label>
            <select id="cfg-lang"><option value="pt-BR">pt-BR</option><option value="en-US">en-US</option><option value="es-419">es-419</option></select>
          </div>
          <div><label>Whisper</label>
            <select id="cfg-whisper"><option>tiny</option><option>small</option></select>
          </div>
        </div>
        <div><label>Modelo Ollama</label>
          <input type="text" id="cfg-model" value="gemma4:e2b">
        </div>
        <label class="chk">
          <input type="checkbox" id="cfg-fallback">
          Permitir fallback por sidecar transcript
        </label>
      </div>
    </div>

    <!-- LOADING -->
    <div class="card hide" id="loading">
      <strong>Analisando...</strong>
      <p class="small" style="margin-top:4px">Não feche esta janela. Em CPU pode demorar vários minutos.</p>
      <div class="loader-bar"><span></span></div>
    </div>

    <!-- RESULT -->
    <section class="hide" id="result"></section>

    <!-- FEEDBACK -->
    <div class="card hide" id="feedback-card">
      <label style="font-size:.95rem;font-weight:800;margin-bottom:10px;display:block">Confirmação humana</label>
      <label>A chamada era:</label>
      <select id="fb-label" style="margin-bottom:10px">
        <option value="scam">Era golpe</option>
        <option value="legitimate">Era legítima</option>
        <option value="uncertain">Não sei / incerto</option>
      </select>
      <label>Nível de risco correto:</label>
      <select id="fb-risk" style="margin-bottom:10px">
        <option value="safe">safe — sem sinais</option>
        <option value="suspicious">suspicious — suspeito</option>
        <option value="danger">danger — golpe provável</option>
      </select>
      <label>Notas (opcional):</label>
      <textarea id="fb-notes" rows="3"
        style="width:100%;border:1px solid var(--line);border-radius:10px;padding:9px;font:inherit;resize:vertical;margin-bottom:10px"
        placeholder="Ex: simulei banco pedindo código SMS"></textarea>
      <button class="btn" onclick="saveFeedback()">Salvar feedback</button>
      <div class="fb-saved hide" id="fb-saved">Feedback salvo ✓</div>
      <button class="dataset-btn hide" id="dataset-btn" onclick="addToDataset()">+ Adicionar ao dataset de avaliação</button>
      <div class="dataset-ok hide" id="dataset-ok">Adicionado ao dataset ✓</div>
    </div>

    <!-- HISTORY -->
    <div class="card">
      <strong style="font-size:.9rem">Histórico de feedback</strong>
      <div class="hist-list" id="history"><p class="small">Carregando...</p></div>
    </div>

  </div><!-- /screen -->
</section>

<script>
// ─── State ───────────────────────────────────────────────────────────────────
let current = null;        // last analyze response
let feedbackSaved = false;
let mediaRecorder = null;
let audioChunks = [];
let timerInterval = null;
let recSeconds = 0;

// ─── Tab switching ────────────────────────────────────────────────────────────
function switchTab(tab) {
  document.getElementById('tab-rec').classList.toggle('active', tab === 'rec');
  document.getElementById('tab-upl').classList.toggle('active', tab === 'upl');
  document.getElementById('panel-rec').classList.toggle('hide', tab !== 'rec');
  document.getElementById('panel-upl').classList.toggle('hide', tab === 'rec');
}

// ─── Config toggle ────────────────────────────────────────────────────────────
let configOpen = true;
function toggleConfig() {
  configOpen = !configOpen;
  document.getElementById('config-body').classList.toggle('hide', !configOpen);
  document.getElementById('config-arrow').textContent = configOpen ? '▾' : '▸';
}

// ─── Recording ────────────────────────────────────────────────────────────────
async function toggleRecording() {
  if (mediaRecorder && mediaRecorder.state === 'recording') {
    stopRecording(); return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({audio: true, video: false});
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];
    mediaRecorder.ondataavailable = e => { if (e.data.size > 0) audioChunks.push(e.data); };
    mediaRecorder.onstop = () => {
      stream.getTracks().forEach(t => t.stop());
      clearInterval(timerInterval);
      const blob = new Blob(audioChunks, {type: mediaRecorder.mimeType || 'audio/webm'});
      const ext = (mediaRecorder.mimeType || '').includes('wav') ? 'wav' : 'webm';
      const file = new File([blob], `recording.${ext}`, {type: blob.type});
      submitAnalysis(file);
    };
    mediaRecorder.start(500);
    recSeconds = 0;
    document.getElementById('mic-btn').classList.add('recording');
    document.getElementById('mic-btn').textContent = '⏹';
    document.getElementById('timer').classList.remove('hide');
    document.getElementById('stop-btn').classList.remove('hide');
    document.getElementById('rec-hint').textContent = 'Gravando... pressione Parar quando terminar.';
    timerInterval = setInterval(() => {
      recSeconds++;
      const m = String(Math.floor(recSeconds / 60)).padStart(2,'0');
      const s = String(recSeconds % 60).padStart(2,'0');
      document.getElementById('timer').textContent = `${m}:${s}`;
    }, 1000);
  } catch (err) {
    alert('Não foi possível acessar o microfone: ' + err.message);
  }
}

function stopRecording() {
  if (mediaRecorder && mediaRecorder.state === 'recording') {
    mediaRecorder.stop();
    document.getElementById('mic-btn').classList.remove('recording');
    document.getElementById('mic-btn').textContent = '🎤';
    document.getElementById('stop-btn').classList.add('hide');
    document.getElementById('timer').classList.add('hide');
    document.getElementById('rec-hint').textContent = 'Pressione para gravar o áudio da chamada';
  }
}

// ─── Upload ───────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const fi = document.getElementById('file-input');
  if (fi) fi.addEventListener('change', () => {
    document.getElementById('upload-btn').disabled = !fi.files.length;
  });
  loadHistory();
});

function analyzeUpload() {
  const fi = document.getElementById('file-input');
  if (!fi.files.length) return;
  submitAnalysis(fi.files[0]);
}

// ─── Submit to backend ────────────────────────────────────────────────────────
async function submitAnalysis(file) {
  current = null;
  feedbackSaved = false;
  document.getElementById('result').classList.add('hide');
  document.getElementById('feedback-card').classList.add('hide');
  document.getElementById('fb-saved').classList.add('hide');
  document.getElementById('dataset-btn').classList.add('hide');
  document.getElementById('dataset-ok').classList.add('hide');
  document.getElementById('loading').classList.remove('hide');

  const fd = new FormData();
  fd.append('audio', file);
  fd.append('language', document.getElementById('cfg-lang').value);
  fd.append('model', document.getElementById('cfg-model').value);
  fd.append('whisper_model', document.getElementById('cfg-whisper').value);
  fd.append('allow_transcript_fallback',
    document.getElementById('cfg-fallback').checked ? 'true' : 'false');

  try {
    const r = await fetch('/api/analyze', {method: 'POST', body: fd});
    const d = await r.json();
    current = d;
    showResult(d);
  } catch (err) {
    showError(String(err));
  } finally {
    document.getElementById('loading').classList.add('hide');
  }
}

// ─── Show result ──────────────────────────────────────────────────────────────
function showResult(d) {
  const el = document.getElementById('result');
  if (!d.ok) { showError(d.error || 'Falha na análise'); return; }
  const rep = d.report || {};
  const risk = rep.final_risk || 'none';
  const signals = (rep.top_signals || []);
  const segs = (rep.segments || []);

  const signalPills = signals.map(s => `<span class="pill">${esc(s)}</span>`).join('');
  const segHtml = segs.map((s,i) => `
    <div class="seg">
      <div class="seg-hdr">${i+1}. ${esc(s.risk_level)} &nbsp; conf=${esc(s.confidence)}</div>
      ${(s.signals_detected||[]).map(v=>`<span class="sig-pill">${esc(v)}</span>`).join('')}
      <div class="mono">${esc(s.transcript_excerpt)}</div>
      <div class="small" style="margin-top:4px">${esc(s.suggested_action_for_user)}</div>
    </div>`).join('');

  el.innerHTML = `
    <div class="risk ${esc(risk)}">
      <h2>${esc(risk.toUpperCase())}</h2>
      <p>${esc(rep.rationale_for_user)}</p>
      <div style="margin-top:8px">${signalPills}</div>
    </div>
    <div class="card" style="margin-top:0">
      <strong style="font-size:.88rem">Segmentos (${segs.length})</strong>
      <div class="seg-list">${segHtml || '<p class="small" style="padding:8px 0">Nenhum segmento classificado.</p>'}</div>
    </div>`;
  el.classList.remove('hide');

  // Pre-select feedback risk to match result
  const fbRisk = document.getElementById('fb-risk');
  if (fbRisk) fbRisk.value = risk !== 'none' ? risk : 'safe';
  document.getElementById('feedback-card').classList.remove('hide');
}

function showError(msg) {
  const el = document.getElementById('result');
  el.innerHTML = `<div class="card"><strong>Erro</strong><p class="small" style="margin-top:6px">${esc(msg)}</p></div>`;
  el.classList.remove('hide');
}

// ─── Feedback ─────────────────────────────────────────────────────────────────
async function saveFeedback() {
  if (!current) return;
  const payload = {
    recording_id: current.recording_id,
    summary: current.summary,
    user_label: document.getElementById('fb-label').value,
    user_corrected_risk: document.getElementById('fb-risk').value,
    user_notes: document.getElementById('fb-notes').value,
    predicted_risk: current.report?.final_risk,
    audio_suffix: current.audio_suffix,
  };
  try {
    const r = await fetch('/api/feedback', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    if (r.ok) {
      feedbackSaved = true;
      document.getElementById('fb-saved').classList.remove('hide');
      document.getElementById('dataset-btn').classList.remove('hide');
      await loadHistory();
    }
  } catch (err) { alert('Erro ao salvar feedback: ' + err); }
}

// ─── Add to dataset ───────────────────────────────────────────────────────────
async function addToDataset() {
  if (!current || !feedbackSaved) return;
  const payload = {
    recording_id: current.recording_id,
    user_label: document.getElementById('fb-label').value,
    user_corrected_risk: document.getElementById('fb-risk').value,
    language: document.getElementById('cfg-lang').value,
    notes: document.getElementById('fb-notes').value,
  };
  try {
    const r = await fetch('/api/add_to_dataset', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const d = await r.json();
    if (d.ok) {
      document.getElementById('dataset-btn').classList.add('hide');
      document.getElementById('dataset-ok').classList.remove('hide');
      document.getElementById('dataset-ok').textContent = `Adicionado ao dataset ✓  (${d.entry?.audio_file})`;
    } else {
      alert('Erro: ' + (d.error || 'desconhecido'));
    }
  } catch (err) { alert('Erro: ' + err); }
}

// ─── History ──────────────────────────────────────────────────────────────────
async function loadHistory() {
  try {
    const r = await fetch('/api/history');
    const d = await r.json();
    const items = d.items || [];
    const el = document.getElementById('history');
    if (!items.length) { el.innerHTML = '<p class="small">Nenhum feedback salvo ainda.</p>'; return; }
    el.innerHTML = items.map(x => `
      <div class="hist-item ${esc(x.user_label)}">
        <strong>${esc(x.user_label)}</strong> → <strong>${esc(x.user_corrected_risk)}</strong>
        (modelo: ${esc(x.predicted_risk || '?')})
        <div class="mono">${esc(x.recording_id)}</div>
        ${x.user_notes ? `<div class="small">${esc(x.user_notes)}</div>` : ''}
      </div>`).join('');
  } catch(_) { /* ignore */ }
}

// ─── Utils ────────────────────────────────────────────────────────────────────
function esc(s){ return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
</script>
</body></html>'''


if __name__ == "__main__":
    raise SystemExit(main())
