from apollo_rag.retrieval import (
    canonical_form_code,
    exact_matches,
    lexical_terms,
    relaxed_form_codes,
    routed_results,
)


def make_chunk(cid, text, section=None, path="guide.txt"):
    prefix = f"{section}\n\n" if section else ""
    return {
        "id": cid,
        "kind": "manual",
        "path": path,
        "section": section,
        "text": text,
        "embedding_text": f"passage: {prefix}{text}",
    }


def test_g5_wx_form_codes_bridge_to_g4_manual_codes():
    assert canonical_form_code("wx_cdc006m004p1") == "cdc006m004"
    assert canonical_form_code("p_wx_lin001m001pf1") == "lin001m001"
    assert canonical_form_code("wx_lit002m001p1_lacc2") == "lit002m001"
    assert "fdc001" in relaxed_form_codes({"fdc001m001"})

    chunks = {
        "c1": make_chunk("c1", "Dokumenta se unose u formi CDC006M004."),
        "c2": make_chunk("c2", "Drugi odlomak bez sifre."),
    }
    matched = exact_matches(chunks, "Kako radi wx_cdc006m004p1 pri unosu?")
    assert "c1" in matched and "c2" not in matched


def test_routed_candidates_relax_unindexed_form_code_instead_of_returning_empty():
    chunks = {
        "lovcen": make_chunk(
            "lovcen",
            "Ako se polje konto izostavi (ostavi prazno), sistem koristi konto zaliha sa stanja artikla.",
            section="5.4 Pravila formiranja finansijske stavke (fdc001)",
        ),
        "other": make_chunk("other", "Unos novog partnera i adrese kupca.", section="2.1 Partneri"),
    }
    # FDC001M001 is not verbatim in the text, but table prefix fdc001 and terms match 'lovcen'.
    results, uncovered = routed_results(
        chunks,
        ("Šta se dešava kad u FDC001M001 ostavim konto prazno?",),
        [{"lovcen": 0.82, "other": 0.40}],
        top_k=3,
    )
    assert results and results[0]["id"] == "lovcen"
    assert not uncovered

    # Even a completely unknown form code falls back to lexical+dense instead of returning [].
    results2, _ = routed_results(
        chunks,
        ("Šta kad u ZZZ999M999 ostavim konto zaliha prazno?",),
        [{"lovcen": 0.85, "other": 0.20}],
        top_k=3,
    )
    assert results2 and results2[0]["id"] == "lovcen"


def test_serbian_aliases_and_inflection_stems_connect_cases():
    q_terms = set(lexical_terms("kupac mi nije platio otvorenu fakturu"))
    doc_terms = set(lexical_terms("Pregled otvorenih stavki kupaca i zatvaranje faktura uplatom."))
    assert {"customer", "payment", "invoice", "#otvor"} <= (q_terms & doc_terms)


def test_query_topics_ignores_generic_filler_followups():
    from apollo_rag.retrieval import query_topics

    assert query_topics("Dokument mi nije u ravnotezi za 0.01 din gde da trazim gresku? Sta da radim ?") == (
        "Dokument mi nije u ravnotezi za 0.01 din gde da trazim gresku",
    )
    assert query_topics(
        "Sta ako imam na jednoj fakturi artikle koji pripdaju razlitioj poreskoj grupi? Koji dokument pravim ? Koje su mi opcije ?"
    ) == ("Sta ako imam na jednoj fakturi artikle koji pripdaju razlitioj poreskoj grupi",)


def test_stage2_rubric_reranker_demotes_unrequested_niche_domains_and_lorem():
    from apollo_rag.rerank import rerank_scores
    from apollo_rag.retrieval import route_terms

    chunks = {
        "insurance": make_chunk(
            "insurance", "Dugme Storniraj stornira polisu auto osiguranja posle štampe.", section="Storniranje polise"
        ),
        "invoice": make_chunk(
            "invoice", "Storno fakture poništava izdatu fakturu novim storno dokumentom.", section="Storno fakture"
        ),
        "dairy": make_chunk(
            "dairy",
            "Obračun otkupa mleka po otkupnim stanicama i proizvođačima DEDUCTION PREMIUM.",
            section="Otkup mleka",
        ),
        "popis": make_chunk(
            "popis", "Na popisu se upoređuje stvarno i knjigovodstveno stanje zaliha.", section="Popis zaliha"
        ),
        "lorem": make_chunk(
            "lorem", "Lorem ipsum dolor sit amet, consectetur adipiscing elit.", section="2.1.2 SLC001M001"
        ),
    }
    # Even if Stage-1 RRF slightly favored insurance/dairy/lorem, Stage-2 demotes them for general ERP queries.
    storno_scores = rerank_scores(
        chunks, "sta znaci storno fakture?", {"insurance": 0.030, "invoice": 0.025, "lorem": 0.032}, route_terms
    )
    assert storno_scores["invoice"] > storno_scores["insurance"] > storno_scores["lorem"]

    popis_scores = rerank_scores(
        chunks, "na popisu imam jedan komad vise", {"dairy": 0.030, "popis": 0.025}, route_terms
    )
    assert popis_scores["popis"] > popis_scores["dairy"]

    # When the user DOES ask about insurance policy cancellation, no penalty is applied.
    polisa_scores = rerank_scores(
        chunks, "kako da storniram polisu osiguranja?", {"insurance": 0.030, "invoice": 0.025}, route_terms
    )
    assert polisa_scores["insurance"] > polisa_scores["invoice"]
