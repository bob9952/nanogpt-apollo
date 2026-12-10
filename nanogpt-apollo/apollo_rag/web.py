"""Lightweight HTTP server and single-page UI for Apollo RAG (zero extra dependencies).

Designed to run on 127.0.0.1:8787 behind Apache2 reverse proxy (e.g. /apollo-ai/)
using strictly relative API paths (./api/ask, ./api/feedback, ./api/health).
"""

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading

from .answers import ask

MAX_BODY_BYTES = 65536

INDEX_HTML = """<!doctype html>
<html lang="sr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Apollo ERP Asistent</title>
<style>
  :root {
    --bg: #0f1419; --panel: #18202a; --panel-2: #1f2a37; --border: #2b3848;
    --text: #e6edf3; --muted: #93a4b8; --accent: #3b82f6; --accent-2: #2563eb;
    --ok: #22c55e; --bad: #ef4444; --warn: #f59e0b;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
         background: var(--bg); color: var(--text); line-height: 1.5; }
  .wrap { max-width: 900px; margin: 0 auto; padding: 20px 16px 48px; }
  header { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap;
           gap: 8px; border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 18px; }
  header h1 { margin: 0; font-size: 1.25rem; font-weight: 600; }
  .meta { font-size: 0.82rem; color: var(--muted); }
  .examples { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .chip { background: var(--panel); border: 1px solid var(--border); color: var(--muted);
          border-radius: 999px; padding: 5px 12px; font-size: 0.82rem; cursor: pointer; }
  .chip:hover { color: var(--text); border-color: var(--accent); }
  form { display: flex; gap: 10px; margin-bottom: 20px; }
  textarea { flex: 1; min-height: 54px; max-height: 180px; resize: vertical; padding: 12px;
             border-radius: 10px; border: 1px solid var(--border); background: var(--panel);
             color: var(--text); font: inherit; }
  textarea:focus { outline: none; border-color: var(--accent); }
  button.primary { background: var(--accent); color: #fff; border: 0; border-radius: 10px;
                   padding: 0 20px; font: inherit; font-weight: 600; cursor: pointer; }
  button.primary:hover { background: var(--accent-2); }
  button.primary:disabled { opacity: 0.55; cursor: wait; }
  .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
          padding: 16px 18px; margin-bottom: 16px; }
  .q { font-weight: 600; margin-bottom: 10px; color: #c7d9ee; }
  .ans { white-space: pre-wrap; margin-bottom: 12px; }
  .warn { color: var(--warn); font-size: 0.85rem; margin-bottom: 8px; }
  .err { color: var(--bad); font-size: 0.9rem; }
  .timing { font-size: 0.8rem; color: var(--muted); margin-bottom: 10px; }
  details { background: var(--panel-2); border: 1px solid var(--border); border-radius: 8px;
            padding: 8px 12px; margin-top: 8px; }
  summary { cursor: pointer; font-size: 0.88rem; color: #c7d9ee; }
  .src-item { border-top: 1px solid var(--border); padding-top: 8px; margin-top: 8px; font-size: 0.84rem; }
  .src-item:first-of-type { border-top: 0; margin-top: 6px; }
  .src-head { font-weight: 600; color: #93c5fd; }
  .src-text { white-space: pre-wrap; color: var(--muted); margin-top: 4px; max-height: 180px; overflow: auto; }
  .fb { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 12px;
        padding-top: 10px; border-top: 1px solid var(--border); }
  .fb button { background: var(--panel-2); color: var(--text); border: 1px solid var(--border);
               border-radius: 8px; padding: 5px 12px; cursor: pointer; font-size: 0.85rem; }
  .fb button.up:hover { border-color: var(--ok); color: var(--ok); }
  .fb button.down:hover { border-color: var(--bad); color: var(--bad); }
  .fb input { flex: 1; min-width: 180px; padding: 6px 10px; border-radius: 8px;
              border: 1px solid var(--border); background: var(--bg); color: var(--text); font: inherit; font-size: 0.85rem; }
  .fb-done { font-size: 0.84rem; color: var(--ok); }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Apollo ERP Asistent</h1>
    <div id="status" class="meta">Učitavanje...</div>
  </header>

  <div class="examples">
    <button type="button" class="chip" data-q="Zašto ne mogu da knjižim dokument? Dokument nije u ravnoteži i sistem nije našao konto zaliha za artikal 56. Šta da proverim?">Knjiženje + konto zaliha</button>
    <button type="button" class="chip" data-q="Kupac je uplatio fakturu, ali stavka i dalje stoji kao otvorena. Gde u programu povezujem uplatu i fakturu i šta treba da proverim?">Otvorene stavke (FCM012M001)</button>
    <button type="button" class="chip" data-q="Kako da uradim prenos robe između magacina i proverim stanje zaliha po artiklu?">Prenos robe + stanje zaliha</button>
  </div>

  <form id="askForm">
    <textarea id="query" placeholder="Postavite pitanje o Apollo ERP-u (Ctrl+Enter za slanje)..." required></textarea>
    <button id="sendBtn" class="primary" type="submit">Pitaj</button>
  </form>

  <div id="history"></div>
</div>

<script>
const statusEl = document.getElementById('status');
const formEl = document.getElementById('askForm');
const queryEl = document.getElementById('query');
const sendBtn = document.getElementById('sendBtn');
const historyEl = document.getElementById('history');
let appMeta = {};

fetch('./api/health').then(r => r.json()).then(d => {
  appMeta = d;
  statusEl.textContent = `${d.model} · ${d.collection} · ${d.ranker}`;
}).catch(() => { statusEl.textContent = 'Veza sa serverom nije dostupna'; });

document.querySelectorAll('.chip').forEach(btn => {
  btn.addEventListener('click', () => { queryEl.value = btn.dataset.q; queryEl.focus(); });
});

queryEl.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); formEl.requestSubmit(); }
});

function esc(s) {
  return String(s || '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

formEl.addEventListener('submit', async e => {
  e.preventDefault();
  const q = queryEl.value.trim();
  if (!q) return;
  sendBtn.disabled = true;
  sendBtn.textContent = 'Tražim...';

  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML = `<div class="q">${esc(q)}</div><div class="meta">Pretraga i generisanje odgovora...</div>`;
  historyEl.prepend(card);

  try {
    const res = await fetch('./api/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({query: q})
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || ('HTTP ' + res.status));

    const warnings = (data.warnings || []).map(w => `<div class="warn">⚠ ${esc(w)}</div>`).join('');
    const err = data.error ? `<div class="err">Greška: ${esc(data.error)}</div>` : '';
    const t = data.timings || {};
    const timing = `Pretraga: ${(t.retrieval_seconds || 0).toFixed(2)}s · Ukupno: ${(t.total_seconds || 0).toFixed(2)}s`;
    const srcs = (data.sources || []).map(s => `
      <div class="src-item">
        <div class="src-head">[${esc(s.citation)}] ${esc(s.path)}:${esc(s.line_start)}-${esc(s.line_end)} ${s.section ? '· ' + esc(s.section) : ''}</div>
        <div class="src-text">${esc(s.text)}</div>
      </div>`).join('');

    card.innerHTML = `
      <div class="q">${esc(q)}</div>
      <div class="ans">${esc(data.answer || '(nema odgovora)')}</div>
      ${warnings}${err}
      <div class="timing">${timing}</div>
      ${srcs ? `<details><summary>Izvori (${data.sources.length})</summary>${srcs}</details>` : ''}
      <div class="fb">
        <button type="button" class="up" data-r="up">👍 Korisno</button>
        <button type="button" class="down" data-r="down">👎 Netačno / fali info</button>
        <input type="text" placeholder="Opciona napomena (npr. tačna forma ili korak)...">
      </div>`;

    const fbBox = card.querySelector('.fb');
    const noteEl = fbBox.querySelector('input');
    fbBox.querySelectorAll('button').forEach(b => {
      b.addEventListener('click', async () => {
        const rating = b.dataset.r;
        const payload = {
          query: q, answer: data.answer || '', rating,
          note: noteEl.value.trim(),
          sources: (data.sources || []).map(s => ({
            citation: s.citation, path: s.path, line_start: s.line_start, line_end: s.line_end
          })),
          model: appMeta.model || '', collection: appMeta.collection || ''
        };
        const r = await fetch('./api/feedback', {
          method: 'POST', headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload)
        });
        if (r.ok) fbBox.innerHTML = `<span class="fb-done">Sačuvano (${rating === 'up' ? '👍' : '👎'}). Hvala!</span>`;
      });
    });
  } catch (err) {
    card.innerHTML = `<div class="q">${esc(q)}</div><div class="err">Greška: ${esc(err.message)}</div>`;
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = 'Pitaj';
  }
});
</script>
</body>
</html>
"""


def append_feedback(log_path, record, lock):
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(), **record}
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with lock:
        with path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line)


def make_handler(config, *, ask_fn=ask):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def send_json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def read_json(self):
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError("Invalid JSON request size")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object")
            return data

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                body = INDEX_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/health":
                self.send_json(200, {
                    "ok": True,
                    "collection": config["collection"],
                    "ranker": config["ranker"],
                    "kind": config["kind"],
                    "model": config["chat"].chat_model if config.get("chat") else config["ollama"].chat_model,
                })
                return
            self.send_json(404, {"error": "Not found"})

        def do_POST(self):
            path = self.path.split("?", 1)[0]
            try:
                body = self.read_json()
            except (ValueError, UnicodeDecodeError) as error:
                self.send_json(400, {"error": str(error)})
                return

            if path == "/api/ask":
                query = str(body.get("query") or "").strip()
                if not query:
                    self.send_json(400, {"error": "Query is required"})
                    return
                try:
                    status = ask_fn(
                        corpus=config["corpus"],
                        collection=config["collection"],
                        query=query,
                        ollama=config["ollama"],
                        chat=config.get("chat"),
                        kind=config["kind"],
                        ranker=config["ranker"],
                        top_k=config["top_k"],
                        chroma_host=config["chroma_host"],
                        chroma_port=config["chroma_port"],
                    )
                except Exception as error:
                    self.send_json(500, {"error": str(error)})
                    return
                sources = [
                    {
                        "citation": s.get("citation", ""),
                        "path": s.get("path", ""),
                        "line_start": s.get("line_start"),
                        "line_end": s.get("line_end"),
                        "section": s.get("section", ""),
                        "text": s.get("text", ""),
                    }
                    for s in status.get("sources", [])
                ]
                self.send_json(200, {
                    "query": query,
                    "answer": status.get("text", ""),
                    "sources": sources,
                    "warnings": status.get("warnings", []),
                    "error": status.get("error"),
                    "timings": {
                        "retrieval_seconds": status.get("retrieval_seconds"),
                        "first_token_seconds": status.get("first_token_seconds"),
                        "total_seconds": status.get("total_seconds"),
                    },
                })
                return

            if path == "/api/feedback":
                query = str(body.get("query") or "").strip()
                rating = str(body.get("rating") or "").strip().lower()
                if not query or rating not in {"up", "down"}:
                    self.send_json(400, {"error": "Require non-empty query and rating ('up' or 'down')"})
                    return
                append_feedback(config["feedback_log"], {
                    "query": query,
                    "answer": str(body.get("answer") or ""),
                    "rating": rating,
                    "note": str(body.get("note") or ""),
                    "sources": body.get("sources") if isinstance(body.get("sources"), list) else [],
                    "model": str(body.get("model") or ""),
                    "collection": str(body.get("collection") or ""),
                }, lock)
                self.send_json(200, {"ok": True})
                return

            self.send_json(404, {"error": "Not found"})

    return Handler


def serve(host, port, config, *, ask_fn=ask):
    server = ThreadingHTTPServer((host, port), make_handler(config, ask_fn=ask_fn))
    print(f"Apollo RAG web UI listening on http://{host}:{port}/ "
          f"(collection={config['collection']}, feedback={config['feedback_log']})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
