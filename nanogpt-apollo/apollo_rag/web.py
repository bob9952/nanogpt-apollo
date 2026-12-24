"""Lightweight HTTP server and single-page UI for Apollo RAG (zero extra dependencies).

Designed to run on 127.0.0.1:8787 behind Apache2 reverse proxy (e.g. /apollo-ai/)
using strictly relative API paths (./api/ask, ./api/feedback, ./api/health).
"""

import json
import threading
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .answers import ask
from .graph import ask_graph
from .lookup import list_menu_versions, lookup_sw3

MAX_BODY_BYTES = 65536
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8", "no-cache, no-store, must-revalidate"),
    "/index.html": ("index.html", "text/html; charset=utf-8", "no-cache, no-store, must-revalidate"),
    "/style.css": ("style.css", "text/css; charset=utf-8", "no-cache"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8", "no-cache"),
}


def append_feedback(log_path, record, lock):
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"timestamp": datetime.now(UTC).isoformat(), **record}
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with lock:
        with path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line)


def make_handler(config, *, ask_fn=None):
    lock = threading.Lock()
    engine = config.get("engine", "single")
    active_ask_fn = ask_fn if ask_fn is not None else (ask_graph if engine == "langgraph" else ask)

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
            if path in STATIC_FILES:
                filename, content_type, cache = STATIC_FILES[path]
                body = (STATIC_DIR / filename).read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Cache-Control", cache)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/health":
                lookup_db = config.get("lookup_db")
                has_lookup = bool(lookup_db and Path(lookup_db).is_file())
                self.send_json(
                    200,
                    {
                        "ok": True,
                        "collection": config["collection"],
                        "ranker": config["ranker"],
                        "kind": config["kind"],
                        "model": config["chat"].chat_model if config.get("chat") else config["ollama"].chat_model,
                        "fast_model": config["fast_chat"].chat_model if config.get("fast_chat") else None,
                        "engine": engine,
                        "lookup_available": has_lookup,
                        "versions": list_menu_versions(lookup_db) if has_lookup else [],
                    },
                )
                return
            if path == "/api/lookup":
                qs = parse_qs(urlsplit(self.path).query)
                query = (qs.get("q") or [""])[0].strip()
                ver = (qs.get("ver") or [""])[0].strip() or None
                lookup_db = config.get("lookup_db")
                if not lookup_db or not Path(lookup_db).is_file():
                    self.send_json(
                        200, {"available": False, "query": query, "menus": [], "fields": [], "functions": []}
                    )
                    return
                try:
                    self.send_json(200, lookup_sw3(Path(lookup_db), query, ver=ver))
                except Exception as error:
                    self.send_json(500, {"error": str(error)})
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
                ver = str(body.get("ver") or "").strip() or None
                thread_id = str(body.get("thread_id") or "").strip() or None
                if not query:
                    self.send_json(400, {"error": "Query is required"})
                    return
                try:
                    ask_kwargs = dict(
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
                        pack=config.get("pack"),
                        lookup_db=config.get("lookup_db"),
                    )
                    if ver:
                        ask_kwargs["ver"] = ver
                    if engine == "langgraph" and ask_fn is None:
                        ask_kwargs["thread_id"] = thread_id
                        ask_kwargs["fast_chat"] = config.get("fast_chat")
                        ask_kwargs["memory_store"] = config.get("memory_store")
                    status = active_ask_fn(**ask_kwargs)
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
                self.send_json(
                    200,
                    {
                        "query": query,
                        "standalone_query": status.get("standalone_query"),
                        "thread_id": status.get("thread_id"),
                        "engine": status.get("engine", engine),
                        "route": status.get("route"),
                        "retries": status.get("retries", 0),
                        "llm_calls": status.get("llm_calls"),
                        "trace": status.get("trace", []),
                        "answer": status.get("text", ""),
                        "sources": sources,
                        "warnings": status.get("warnings", []),
                        "error": status.get("error"),
                        "timings": {
                            "retrieval_seconds": status.get("retrieval_seconds"),
                            "first_text_seconds": status.get("first_text_seconds"),
                            "total_seconds": status.get("total_seconds"),
                        },
                    },
                )
                return

            if path == "/api/thread/clear":
                thread_id = str(body.get("thread_id") or "").strip()
                mem_store = config.get("memory_store")
                cleared = mem_store.clear_thread(thread_id) if (mem_store and thread_id) else 0
                self.send_json(200, {"ok": True, "cleared": cleared})
                return

            if path == "/api/feedback":
                query = str(body.get("query") or "").strip()
                rating = str(body.get("rating") or "").strip().lower()
                if not query or rating not in {"up", "down"}:
                    self.send_json(400, {"error": "Require non-empty query and rating ('up' or 'down')"})
                    return
                append_feedback(
                    config["feedback_log"],
                    {
                        "query": query,
                        "answer": str(body.get("answer") or ""),
                        "rating": rating,
                        "note": str(body.get("note") or ""),
                        "sources": body.get("sources") if isinstance(body.get("sources"), list) else [],
                        "model": str(body.get("model") or ""),
                        "collection": str(body.get("collection") or ""),
                    },
                    lock,
                )
                self.send_json(200, {"ok": True})
                return

            self.send_json(404, {"error": "Not found"})

    return Handler


def serve(host, port, config, *, ask_fn=None):
    server = ThreadingHTTPServer((host, port), make_handler(config, ask_fn=ask_fn))
    print(
        f"Apollo RAG web UI listening on http://{host}:{port}/ "
        f"(collection={config['collection']}, engine={config.get('engine', 'single')}, feedback={config['feedback_log']})",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
