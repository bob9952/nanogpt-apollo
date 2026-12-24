"""Tests for LangGraph orchestration (memory, routing, 1-retry corrective RAG), glossary expansion, and FDC002 lookup."""

import sqlite3
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import httpx

from apollo_rag.graph import ThreadMemoryStore, ask_graph, extract_entities, grade_results, needs_followup_condense
from apollo_rag.lookup import lookup_evidence_passages, lookup_sw3
from apollo_rag.pack import load_pack
from apollo_rag.web import make_handler


class FakeChatClient:
    """Deterministic fake streaming chat client recording every call."""

    def __init__(self, responses: list[str], *, model: str = "fake-chat"):
        self.chat_model = model
        self.num_ctx = 8192
        self.num_predict = 512
        self._responses = list(responses)
        self.calls: list[tuple[str, str]] = []

    def generate(self, prompt: str, system: str):
        self.calls.append((prompt, system))
        reply = self._responses.pop(0) if self._responses else "Odgovor iz dokumentacije [P1]."
        yield {"response": reply, "done": False}
        yield {"response": "", "done": True, "done_reason": "stop"}


def _make_passage(pid: str, text: str, *, score: float = 0.04, vec: float = 0.72, path: str = "05-prodaja.md") -> dict:
    return {
        "id": pid,
        "kind": "manual",
        "path": path,
        "line_start": 1,
        "line_end": 12,
        "page_start": None,
        "page_end": None,
        "section": "Test sekcija",
        "scope": "zvanično uputstvo za Apollo G5",
        "text": text,
        "score": score,
        "vector_score": vec,
        "spans": [{"line_start": 1, "line_end": 12, "page": None, "text_start": 0, "text_end": len(text)}],
    }


def test_pack_glossary_expansion_and_g5_scopes():
    from apollo_rag.retrieval import _pack_cache_key

    pack = load_pack()
    assert _pack_cache_key(pack)[0] == pack.domain_id
    scopes = pack.normalized_manual_scopes()
    assert scopes["07-07-finansije-glavna-knjiga-i-osnovna-sredstva.md"] == "zvanično uputstvo za Apollo G5"
    assert scopes["10-10-resavanje-cestih-gresaka-i-poruka-sistema.md"] == "zvanično uputstvo za Apollo G5"

    expanded = pack.expand_query_terms("Kako se radi zbirna faktura i obračun kursnih razlika?")
    assert "IF4" in expanded
    assert "CDC007D002" in expanded
    assert "KR" in expanded
    # Codes already in the question must not be re-added
    expanded_existing = pack.expand_query_terms("Zbirna faktura IF4 u CDC007D002")
    assert "IF4" not in expanded_existing
    assert "CDC007D002" not in expanded_existing


def test_fdc002_and_uppercase_doc_lookup(tmp_path: Path):
    db = tmp_path / "sw3_lookup.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute(
            "CREATE TABLE doc_types (doc TEXT PRIMARY KEY, dsc TEXT, note TEXT, doctyp TEXT, fjrn TEXT, stat1 TEXT, stat2 TEXT, stat3 TEXT)"
        )
        conn.execute("INSERT INTO doc_types VALUES ('INV', 'INVESTICIJE', '', 'L', 'IMAG_2', '', '', '')")
        conn.execute("INSERT INTO doc_types VALUES ('AD', 'RASHODOVANJE OS', '', 'L', 'FIN', '', '', '')")
        conn.execute(
            """
            CREATE TABLE fdc002_rules (
                doc TEXT, docmode TEXT, dtpattern TEXT, posfin INTEGER,
                side TEXT, lacc TEXT, stif TEXT, stambase TEXT, stamcurr TEXT, sgnitem TEXT, note TEXT
            )
            """
        )
        # Older dtpattern should be ignored in favor of latest
        conn.execute(
            "INSERT INTO fdc002_rules VALUES ('INV', 'INV', '2001-01-01', 1, 'C', 'OLD', '1', '', ':OLD', 'YES', '')"
        )
        conn.execute(
            "INSERT INTO fdc002_rules VALUES ('INV', 'INV', '2014-12-31', 1, 'C', '', '1', '', ':CDC007.AMSTCHOME*:CDC007.QUANT', 'YES', '')"
        )
        conn.execute(
            "INSERT INTO fdc002_rules VALUES ('INV', 'INV', '2014-12-31', 2, 'D', '027310', '1', '', ':POSFIN.AMHOME.1', 'YES', '')"
        )
        # Disabled 1=0 row must be filtered out
        conn.execute(
            "INSERT INTO fdc002_rules VALUES ('INV', 'INV', '2014-12-31', 3, 'D', '999999', '1=0', '', '0', 'YES', '')"
        )
        conn.execute("CREATE TABLE messages (tp TEXT, mess TEXT, dsc TEXT, lang TEXT, ver TEXT)")
        conn.execute("INSERT INTO messages VALUES ('DMS', '0002', 'Dokument je nepromenljiv', 'SER', 'FIX')")

    res = lookup_sw3(db, "INV")
    assert len(res["doc_types"]) == 1
    f2 = res["doc_types"][0]["fdc002"]
    assert len(f2) == 2
    assert f2[1]["lacc"] == "027310"

    passages = lookup_evidence_passages(db, "Na koji konto knjiži dokument INV i šta znači DMS:0002?", max_passages=3)
    joined = "\n".join(p["text"] for p in passages)
    assert "027310" in joined
    assert "konto zaliha iz LIN003 / LIN001M001" in joined
    assert "DMS:0002" in joined


def test_routing_entities_followup_and_grading():
    from apollo_rag.graph.routing import clean_pasted_email_query

    pasted = (
        "Cao Slobo,\n\n"
        "Potrebno je da u dokument menadzeru kad formiramo I06 formira popisne liste "
        "za vanbilansna osnovna sredstva 0091.\n\n"
        "Mozemo jos da se cujemo ako treba dopuna.\n\n"
        "Pozdrav."
    )
    cleaned = clean_pasted_email_query(pasted)
    assert "Cao Slobo" not in cleaned
    assert "Pozdrav" not in cleaned
    assert "Mozemo jos" not in cleaned
    assert "I06" in cleaned and "0091" in cleaned

    ent = extract_entities("Greška APL:00005 na formi FCM008M004 za dokument IF4 i tabelu FDC002")
    assert ent["forms"] == ["FCM008M004"]
    assert ent["errors"] == ["APL:00005"]
    assert "FDC002" in ent["tables"]
    assert "IF4" in ent["docs"]

    assert needs_followup_condense("Kako se radi zbirna faktura?", []) is False
    hist = [{"query": "Kako se kreira PR03?", "standalone_query": "Kako se kreira PR03?", "answer": "U CDC007D002..."}]
    assert needs_followup_condense("A kako ga storniram?", hist) is True
    assert needs_followup_condense("Kako se unosi novi partner u formi CCM001M001 sa PIB-om?", hist) is False

    # Missing explicitly requested form triggers weak grade
    g_weak, reason = grade_results("Gde je forma LIT013M001?", {"forms": ["LIT013M001"]}, [_make_passage("c1", "Opšti tekst")])
    assert g_weak == "weak"
    assert "LIT013M001" in reason

    g_ok, _ = grade_results("Gde je forma LIT013M001?", {"forms": ["LIT013M001"]}, [_make_passage("c1", "Ambalaža u LIT013M001")])
    assert g_ok == "ok"


def test_langgraph_single_turn_uses_one_llm_call(monkeypatch, tmp_path: Path):
    seen_opts: list[dict] = []

    def fake_search(corpus, collection, query, ollama, **opts):
        seen_opts.append(opts)
        # Mirror retrieval.search()'s real subqueries guard
        if opts.get("subqueries") and (opts.get("ranker") != "hybrid" or len(opts["subqueries"]) > 3):
            raise ValueError("Supply up to three separate searches with --ranker hybrid")
        return {
            "results": [_make_passage("c1", "Zbirna faktura IF4 kreira se u formi CDC007D002 izborom otpremnica.")],
            "search_focuses": (),
            "elapsed_seconds": 0.12,
        }

    monkeypatch.setattr("apollo_rag.graph.engine.search", fake_search)
    chat = FakeChatClient(["Zbirna faktura IF4 kreira se u formi CDC007D002 [P1]."])
    fast = FakeChatClient([])

    status = ask_graph(
        tmp_path,
        "apollo-sw3-v13-bge-m3",
        "Kako se kreira zbirna faktura?",
        ollama=chat,
        chat=chat,
        fast_chat=fast,
    )
    assert status["engine"] == "langgraph"
    assert status["llm_calls"] == 1
    assert status["retries"] == 0
    assert len(chat.calls) == 1
    assert len(fast.calls) == 0
    assert "CDC007D002" in status["text"]
    assert status["warnings"] == []
    # Default ranker is routed: must NOT pass subqueries even when glossary matched
    assert seen_opts[0]["ranker"] == "routed"
    assert seen_opts[0]["subqueries"] == ()

    # With ranker="hybrid", glossary expansion IS passed as a subquery (capped at 3)
    chat_h = FakeChatClient(["Zbirna faktura IF4 kreira se u formi CDC007D002 [P1]."])
    status_h = ask_graph(
        tmp_path,
        "apollo-sw3-v13-bge-m3",
        "Kako se kreira zbirna faktura?",
        ollama=chat_h,
        chat=chat_h,
        fast_chat=fast,
        ranker="hybrid",
    )
    assert status_h["engine"] == "langgraph"
    assert seen_opts[1]["ranker"] == "hybrid"
    assert 1 <= len(seen_opts[1]["subqueries"]) <= 3


def test_langgraph_multiturn_memory_and_clear(monkeypatch, tmp_path: Path):
    seen_queries: list[str] = []

    def fake_search(corpus, collection, query, ollama, **opts):
        seen_queries.append(query)
        return {
            "results": [_make_passage("c1", f"Uputstvo za PR03 radni nalog u proizvodnji ({query}).")],
            "search_focuses": (),
            "elapsed_seconds": 0.08,
        }

    monkeypatch.setattr("apollo_rag.graph.engine.search", fake_search)
    mem = ThreadMemoryStore(tmp_path / "threads.sqlite")
    chat = FakeChatClient(
        [
            "Radni nalog PR03 kreira se preuzimanjem stavki iz PR02 u CDC007D002 [P1].",
            "Storniranje radnog naloga PR03 vrši se kroz storno formu u CDC007D002 [P1].",
        ]
    )
    fast = FakeChatClient(["Kako se stornira radni nalog PR03 u proizvodnji?"])

    s1 = ask_graph(
        tmp_path,
        "apollo-sw3-v13-bge-m3",
        "Kako se kreira radni nalog PR03?",
        ollama=chat,
        chat=chat,
        fast_chat=fast,
        thread_id="t-100",
        memory_store=mem,
    )
    assert s1["llm_calls"] == 1
    assert len(mem.recent_turns("t-100")) == 1

    s2 = ask_graph(
        tmp_path,
        "apollo-sw3-v13-bge-m3",
        "A kako ga storniram?",
        ollama=chat,
        chat=chat,
        fast_chat=fast,
        thread_id="t-100",
        memory_store=mem,
    )
    assert s2["llm_calls"] == 2
    assert "PR03" in s2["standalone_query"]
    assert len(fast.calls) == 1
    assert len(chat.calls) == 2
    assert "PR03" in seen_queries[-1]

    assert mem.clear_thread("t-100") == 2
    assert mem.recent_turns("t-100") == []


def test_langgraph_corrective_retry_on_weak_evidence(monkeypatch, tmp_path: Path):
    call_num = {"n": 0}

    def fake_search(corpus, collection, query, ollama, **opts):
        call_num["n"] += 1
        if call_num["n"] == 1:
            # First search misses explicitly requested form LIT013M001
            return {
                "results": [_make_passage("c_bad", "Opšti opis sistema bez tražene forme.", score=0.002, vec=0.25)],
                "search_focuses": (),
                "elapsed_seconds": 0.1,
            }
        return {
            "results": [_make_passage("c_good", "Šifarnik povratne ambalaže vodi se u formi LIT013M001.")],
            "search_focuses": (),
            "elapsed_seconds": 0.1,
        }

    monkeypatch.setattr("apollo_rag.graph.engine.search", fake_search)
    fast = FakeChatClient(["Šifarnik povratne ambalaže forma LIT013M001"])
    chat = FakeChatClient(["Povratna ambalaža se definiše u formi LIT013M001 [P1]."])

    status = ask_graph(
        tmp_path,
        "apollo-sw3-v13-bge-m3",
        "Čemu služi forma LIT013M001?",
        ollama=chat,
        chat=chat,
        fast_chat=fast,
    )
    assert call_num["n"] == 2
    assert status["retries"] == 1
    assert status["llm_calls"] == 2
    assert "corrective_rewrite" in status["trace"]
    assert "LIT013M001" in status["text"]


def test_web_langgraph_endpoint_and_thread_clear(monkeypatch, tmp_path: Path):
    def fake_search(corpus, collection, query, ollama, **opts):
        return {
            "results": [_make_passage("c1", "Kredit kontrola kupaca vodi se u formi LPK001D002.")],
            "search_focuses": (),
            "elapsed_seconds": 0.05,
        }

    monkeypatch.setattr("apollo_rag.graph.engine.search", fake_search)
    mem = ThreadMemoryStore(tmp_path / "threads.sqlite")
    chat = FakeChatClient(["Kredit kontrola se otvara u LPK001D002 [P1]."])
    config = {
        "corpus": tmp_path,
        "collection": "apollo-sw3-v13-bge-m3",
        "kind": "both",
        "ranker": "routed",
        "top_k": 5,
        "chroma_host": "127.0.0.1",
        "chroma_port": 8000,
        "engine": "langgraph",
        "ollama": chat,
        "chat": chat,
        "fast_chat": SimpleNamespace(chat_model="gemma-3-27b-it"),
        "memory_store": mem,
        "feedback_log": tmp_path / "feedback.jsonl",
    }
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(config))
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    host, port = server.server_address
    try:
        with httpx.Client(base_url=f"http://{host}:{port}", timeout=5, trust_env=False) as client:
            health = client.get("/api/health").json()
            assert health["engine"] == "langgraph"
            assert health["fast_model"] == "gemma-3-27b-it"

            resp = client.post("/api/ask", json={"query": "Gde je kredit kontrola?", "thread_id": "web-t1"}).json()
            assert resp["engine"] == "langgraph"
            assert resp["thread_id"] == "web-t1"
            assert resp["llm_calls"] == 1
            assert "LPK001D002" in resp["answer"]
            assert len(mem.recent_turns("web-t1")) == 1

            clr = client.post("/api/thread/clear", json={"thread_id": "web-t1"}).json()
            assert clr == {"ok": True, "cleared": 1}
            assert mem.recent_turns("web-t1") == []
    finally:
        server.shutdown()
        server.server_close()
