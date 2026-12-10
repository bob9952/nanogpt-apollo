import json
import threading
from http.server import ThreadingHTTPServer
from types import SimpleNamespace

import httpx

from apollo_rag.web import make_handler


def start_test_server(tmp_path, ask_fn):
    config = {
        "corpus": tmp_path,
        "collection": "apollo-sw3-v8-bge-m3",
        "kind": "both",
        "ranker": "routed",
        "top_k": 5,
        "chroma_host": "127.0.0.1",
        "chroma_port": 8000,
        "ollama": SimpleNamespace(chat_model="qwen3.5:4b-q4_K_M"),
        "chat": SimpleNamespace(chat_model="gemini-3.5-flash-lite"),
        "feedback_log": tmp_path / "feedback.jsonl",
    }
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(config, ask_fn=ask_fn))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    return server, f"http://{host}:{port}", config["feedback_log"]


def test_web_ui_health_ask_and_feedback(tmp_path):
    def fake_ask(**kwargs):
        return {
            "text": "Koristite formu FCM012M001 [P1].",
            "sources": [
                {
                    "citation": "P1",
                    "path": "cela dokumentacija.txt",
                    "line_start": 4922,
                    "line_end": 4930,
                    "section": "7.2.1 FCM012M001",
                    "text": "Zatvaranje stavki",
                }
            ],
            "warnings": [],
            "error": None,
            "retrieval_seconds": 1.25,
            "first_token_seconds": 2.1,
            "total_seconds": 2.8,
        }

    server, base, fb_log = start_test_server(tmp_path, fake_ask)
    try:
        with httpx.Client(base_url=base, timeout=5, trust_env=False) as client:
            home = client.get("/")
            assert home.status_code == 200
            assert "Apollo ERP Asistent" in home.text
            assert "./app.js" in home.text
            assert client.get("/style.css").status_code == 200
            js = client.get("/app.js")
            assert js.status_code == 200
            assert "./api/ask" in js.text

            health = client.get("/api/health").json()
            assert health["ok"] is True
            assert health["model"] == "gemini-3.5-flash-lite"

            resp = client.post("/api/ask", json={"query": "Kako zatvoriti stavku?"})
            assert resp.status_code == 200
            body = resp.json()
            assert "FCM012M001" in body["answer"]
            assert body["sources"][0]["citation"] == "P1"

            bad = client.post("/api/feedback", json={"query": "x", "rating": "maybe"})
            assert bad.status_code == 400

            ok = client.post(
                "/api/feedback",
                json={
                    "query": "Kako zatvoriti stavku?",
                    "answer": body["answer"],
                    "rating": "up",
                    "note": "tačan odgovor",
                    "sources": body["sources"],
                },
            )
            assert ok.status_code == 200
            lines = fb_log.read_text(encoding="utf-8").splitlines()
            assert len(lines) == 1
            saved = json.loads(lines[0])
            assert saved["rating"] == "up"
            assert saved["note"] == "tačan odgovor"
    finally:
        server.shutdown()
        server.server_close()


def test_web_sw3_lookup_endpoint(tmp_path):
    import sqlite3

    db = tmp_path / "sw3_lookup.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute(
            "CREATE TABLE resolved_menus (form TEXT, menu TEXT, ver TEXT, lang TEXT, code1 TEXT, code2 TEXT, title TEXT, path TEXT)"
        )
        conn.execute(
            "INSERT INTO resolved_menus VALUES ('FCM012M001', 'FCM012', 'TEKO', 'SER', '!', '!', 'Zatvaranje stavki', 'FINANSIJE')"
        )
        conn.execute(
            "CREATE TABLE slc001 (frm TEXT, field TEXT, value TEXT, ttip TEXT, item_type TEXT, datatype TEXT, lov1 TEXT, ver TEXT, code1 TEXT, code2 TEXT, lang TEXT, attrib TEXT)"
        )
        conn.execute(
            "INSERT INTO slc001 VALUES ('wx_fcm012m001p1', 'KONTO', 'Konto:', '', 'TEXT ITEM', 'CHAR', '', 'BASE', '!', '!', 'SER', '')"
        )
        conn.execute("CREATE TABLE functions (form TEXT, schema TEXT, name TEXT, path TEXT, sql TEXT)")
        conn.execute(
            "INSERT INTO functions VALUES ('FCM012M001', 'p_wx_fcm012m001pf1', 'when_new_form_instance', 'p_wx_fcm012m001pf1/when_new_form_instance.sql', 'create function ...')"
        )

    config = {
        "corpus": tmp_path,
        "collection": "apollo-sw3-v9-bge-m3",
        "kind": "both",
        "ranker": "routed",
        "top_k": 5,
        "chroma_host": "127.0.0.1",
        "chroma_port": 8000,
        "ollama": SimpleNamespace(chat_model="qwen3.5:4b-q4_K_M"),
        "chat": SimpleNamespace(chat_model="gemini-3.5-flash-lite"),
        "feedback_log": tmp_path / "feedback.jsonl",
        "lookup_db": db,
    }
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(config, ask_fn=lambda **kw: {}))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        with httpx.Client(base_url=f"http://{host}:{port}", timeout=5, trust_env=False) as client:
            assert client.get("/api/health").json()["lookup_available"] is True
            data = client.get("/api/lookup", params={"q": "FCM012M001"}).json()
            assert data["available"] is True
            assert data["menus"][0]["title"] == "Zatvaranje stavki"
            assert data["fields"][0]["field"] == "KONTO"
            assert data["functions"][0]["name"] == "when_new_form_instance"
    finally:
        server.shutdown()
        server.server_close()
