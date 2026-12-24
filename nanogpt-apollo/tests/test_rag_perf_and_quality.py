"""Focused tests for RAM caching, BM25Index equivalence, refusal handling, stub filters, and ver menu-first lookup."""

import sqlite3
from pathlib import Path

from apollo_rag.answers import answer_from_results, is_refusal_answer
from apollo_rag.bundle import clear_bundle_cache, load_bundle
from apollo_rag.lookup import list_menu_versions, lookup_evidence_passages
from apollo_rag.prepare import prepare
from apollo_rag.ranking import BM25Index, bm25
from apollo_rag.retrieval import manual_heading_only


def test_bm25_index_matches_functional_bm25():
    docs = {
        "d1": ["faktura", "zbirna", "otpremnica", "kupac"],
        "d2": ["popis", "magacin", "razlika", "zalihe"],
        "d3": ["faktura", "storno", "odobrenje", "kupac"],
    }
    query = {"faktura", "kupac"}
    idx = BM25Index(docs)
    assert idx.score(query) == bm25(docs, query)


def test_load_bundle_cache_and_invalidation(tmp_path: Path):
    clear_bundle_cache()
    manual = tmp_path / "manual.md"
    manual.write_text("# Zbirna faktura\n\nOtvoriti formu IF4 i kliknuti Pretrazi.\n", encoding="utf-8")
    out = tmp_path / "corpus"
    prepare([manual], None, out)

    m1, c1 = load_bundle(out)
    m2, c2 = load_bundle(out)
    # Same cached object returned when files are untouched
    assert m1 is m2
    assert c1 is c2

    # Corrupting chunks.jsonl invalidates stat cache and raises ValueError
    chunks_path = out / "chunks.jsonl"
    chunks_path.write_text(chunks_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    try:
        load_bundle(out)
        raise AssertionError("Expected ValueError after corrupting chunks.jsonl")
    except ValueError:
        pass
    clear_bundle_cache()


def test_manual_heading_only_filters_captions_and_empty_hm_stubs():
    assert manual_heading_only({"kind": "manual", "text": "Prikaz izveštaja 'Zbirna izlazna faktura'"})
    assert manual_heading_only({"kind": "manual", "text": "Početni izgled date forme je:"})
    assert manual_heading_only(
        {
            "kind": "manual",
            "text": "## Popis: dokumenta manjka -IG *Putanja: Magacin -> Popis | Obuhvat: `ALL`* Osnovni scenario - Popis: kreiranje dokumenta manjka",
        }
    )
    assert not manual_heading_only(
        {
            "kind": "manual",
            "text": "1. Otvoriti formu CDC006M004. 2. Uneti otpremni magacin CENTR_SRC i prijemni magacin CENTR_DEST.",
        }
    )


def test_refusal_suppresses_missing_citation_warning():
    assert is_refusal_answer(
        "Za temu WhatsApp kroz formu CDC999M999 nema pronađenih dokaza u dostavljenoj dokumentaciji."
    )

    class FakeLLM:
        num_predict = 256
        num_ctx = 4096

        def generate(self, prompt, system):
            yield {
                "response": "Za formu CDC999M999 nema pronađenih dokaza u dostavljenoj dokumentaciji.",
                "done": True,
                "done_reason": "stop",
            }

    res = answer_from_results(
        "Kako kroz CDC999M999?",
        [
            {
                "id": "c1",
                "kind": "manual",
                "path": "a.md",
                "line_start": 1,
                "line_end": 2,
                "page_start": 1,
                "page_end": 1,
                "text": "Neki nepovezan tekst o fakturama.",
                "scope": "opste",
            }
        ],
        FakeLLM(),
        routed=True,
    )
    assert not any("nema vazecu oznaku odlomka" in w for w in res["warnings"])


def test_storno_does_not_inject_random_errors_and_ver_menu_first(tmp_path: Path):
    db = tmp_path / "mini.sqlite"
    con = sqlite3.connect(str(db))
    con.executescript(
        """
        CREATE TABLE resolved_menus (form TEXT, menu TEXT, ver TEXT, lang TEXT, code1 TEXT, code2 TEXT, title TEXT, path TEXT, roles TEXT);
        CREATE TABLE messages (tp TEXT, mess TEXT, dsc TEXT, lang TEXT, ver TEXT);
        CREATE TABLE function_messages (form TEXT, schema TEXT, function_name TEXT, tp TEXT, mess TEXT, resolved_dsc TEXT);
        CREATE VIRTUAL TABLE sw3_fts USING fts5(entity_type, entity_id, scope, title, body);
        INSERT INTO resolved_menus VALUES
          ('CDC007D002', 'M_STORNO_CO', 'TEKO', 'SER', 'CO', '!', 'Unos knjižnog odobrenja CO', 'ROOT0 [nepoznat roditelj] -> Prodaja -> Knjižna odobrenja', ''),
          ('CDC006M004', 'M_BASE_DOC', 'BASE', 'SER', '!', '!', 'Dokument', 'Glavni meni -> Dokumenti', '');
        INSERT INTO messages VALUES
          ('ALR', 'LTR034M001_1', 'Vozilo je vec zavedeno u radionici storno', 'SER', 'BASE');
        INSERT INTO sw3_fts VALUES
          ('message', 'ALR:LTR034M001_1', 's3', 'ALR:LTR034M001_1', 'Vozilo je vec zavedeno u radionici storno');
        """
    )
    con.commit()
    con.close()

    vers = list_menu_versions(db)
    assert [v["ver"] for v in vers] == ["BASE", "TEKO"]

    # Without ver, ordinary "storniranje" query should NOT inject unrelated vehicle alert
    hits_plain = lookup_evidence_passages(db, "Kako se radi storniranje fakture ili knjižno odobrenje?")
    assert not any("LTR034M001_1" in p["text"] for p in hits_plain)

    # With ver='TEKO', company active menu comes FIRST
    hits_teko = lookup_evidence_passages(db, "Kako se radi knjižno odobrenje?", ver="TEKO")
    assert hits_teko
    assert hits_teko[0]["scope"] == "sw3_menu:TEKO"
    assert "CDC007D002" in hits_teko[0]["text"]
    assert "ROOT0 [nepoznat roditelj]" not in hits_teko[0]["text"]
