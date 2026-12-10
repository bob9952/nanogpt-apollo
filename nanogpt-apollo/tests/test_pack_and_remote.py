import json

import httpx
import numpy as np
import pytest
from pydantic import ValidationError

from apollo_rag.pack import DomainPackConfig, empty_pack, load_pack
from apollo_rag.remote import OpenAIEmbedder
from apollo_rag.rerank import detect_domains, rubric_adjustment
from apollo_rag.retrieval import lexical_terms


def test_apollo_pack_loads_and_empty_pack_has_no_apollo_rules():
    apollo = load_pack()
    assert apollo.domain_id == "apollo-erp"
    assert "insurance" in apollo.retrieval.niche_domains
    assert "konto" in apollo.flat_word_aliases()
    assert "insurance" in detect_domains("Storno polise osiguranja", apollo)

    generic = load_pack("none")
    assert generic.domain_id == "generic"
    assert detect_domains("Storno polise osiguranja", generic) == set()
    assert "konto" in lexical_terms("konto zaliha", generic)
    assert "account" not in lexical_terms("konto zaliha", generic)


def test_pack_rejects_unknown_keys(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("domain_id: bad\nunknown_field: 123\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        load_pack(bad)


def test_rubric_adjustment_uses_pack_penalties():
    chunk = {"section": "Polise", "text": "Storno polise osiguranja"}
    delta_apollo = rubric_adjustment(chunk, "Storno fakture", {"fakture"}, lambda t: lexical_terms(t), load_pack())
    delta_generic = rubric_adjustment(
        chunk, "Storno fakture", {"fakture"}, lambda t: lexical_terms(t, empty_pack()), empty_pack()
    )
    assert delta_apollo < 0
    assert delta_generic == 0.0


def test_openai_embedder_normalizes_and_retries_429(monkeypatch):
    monkeypatch.setattr("apollo_rag.remote.time.sleep", lambda _: None)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        assert request.url.path.endswith("/embeddings")
        assert request.headers.get("authorization") == "Bearer test-key"
        if calls["n"] == 1:
            return httpx.Response(429, headers={"Retry-After": "1"}, text="rate limited")
        body = json.loads(request.content)
        assert body["model"] == "gemini-embedding-001"
        assert body["dimensions"] == 64
        vec = [3.0, 4.0] + [0.0] * 62
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": vec}]})

    transport = httpx.MockTransport(handler)
    with OpenAIEmbedder(
        "https://generativelanguage.googleapis.com/v1beta/openai",
        embed_model="gemini-embedding-001",
        dimension=64,
        embed_prefix="none",
        api_key="test-key",
        transport=transport,
    ) as embedder:
        assert embedder.embedding_digest() == "remote:gemini-embedding-001:64"
        vectors = embedder.embed(["hello"])
        assert calls["n"] == 2
        assert len(vectors) == 1
        assert np.isclose(np.linalg.norm(vectors[0]), 1.0)
        assert np.isclose(vectors[0][0], 0.6)
        assert np.isclose(vectors[0][1], 0.8)


def test_domain_pack_config_defaults():
    cfg = DomainPackConfig()
    assert cfg.domain_id == "generic"
    assert cfg.prompts.system


def test_source_without_code_penalty_prefers_manual_on_howto_queries():
    apollo = load_pack()
    src = {"kind": "source", "section": "Blok", "text": "CENTR_SRC prenos magacin"}
    man = {"kind": "manual", "section": "Prenos", "text": "Prenos robe izmedju magacina I01"}
    d_src_no_code = rubric_adjustment(
        src, "Kako uraditi prenos robe?", {"prenos"}, lambda t: lexical_terms(t), apollo, query_has_code=False
    )
    d_src_with_code = rubric_adjustment(
        src, "Polje CENTR_SRC na wx_cdc006m004p1", {"prenos"}, lambda t: lexical_terms(t), apollo, query_has_code=True
    )
    d_man = rubric_adjustment(
        man, "Kako uraditi prenos robe?", {"prenos"}, lambda t: lexical_terms(t), apollo, query_has_code=False
    )
    assert d_src_no_code < d_src_with_code
    assert d_man > d_src_no_code


def test_near_duplicate_deduplicates_copied_manual_paragraphs():
    from apollo_rag.retrieval import _is_near_duplicate
    from apollo_rag.text import search_words

    p1 = "Na bloku Stavke dokumenta unosi se konto partner i iznos uplate kupca za vise faktura."
    p2 = "Na bloku Stavke dokumenta unosi se konto partner i iznos uplate kupca za vise faktura!"
    p3 = "Forma LIN003D001 prikazuje stanje artikala po magacinima i robnu karticu."
    seen = [search_words(p1)]
    assert _is_near_duplicate(p2, seen) is True
    assert _is_near_duplicate(p3, seen) is False


def test_llm_query_rewriter_and_manual_stub_filter():
    from apollo_rag.answers import rewrite_query, should_rewrite_query
    from apollo_rag.retrieval import manual_heading_only

    assert should_rewrite_query("Kako uraditi prenos robe?") is False
    raw_email = "Poštovani Slobodane,\nzamolila bih vas da nam otvorite nove grupe za artikle.\nHvala unapred"
    assert should_rewrite_query(raw_email) is True

    class FakeChat:
        def generate(self, prompt, system):
            yield {"response": "otvaranje novih grupa artikala", "done": True}

    assert rewrite_query(raw_email, FakeChat()) == "otvaranje novih grupa artikala"
    assert rewrite_query("Kratko pitanje", FakeChat()) == "Kratko pitanje"

    assert manual_heading_only({"kind": "manual", "text": "Komentari", "section": "DODAJ"}) is True
    assert manual_heading_only({"kind": "manual", "text": "Sadržaj                   9", "section": None}) is True
    assert (
        manual_heading_only({"kind": "manual", "text": "Konto zaliha u formi LIN001M001.", "section": "1.2"}) is False
    )
