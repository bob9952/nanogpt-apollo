"""LangGraph StateGraph engine wrapping Apollo RAG's hybrid search, SW3 SQLite lookup, and citation guard."""

import json
import re
from pathlib import Path
from time import perf_counter

from langgraph.graph import END, START, StateGraph

from ..answers import REWRITE_SYSTEM, answer_from_results, should_rewrite_query
from ..lookup import lookup_evidence_passages
from ..pack import DomainPackConfig, load_pack
from ..retrieval import search
from .memory import ThreadMemoryStore
from .routing import choose_route, clean_pasted_email_query, extract_entities, grade_results, needs_followup_condense
from .state import ApolloGraphState

CONDENSE_SYSTEM = (
    "Prepiši poslednje pitanje korisnika u jedno samostalno, precizno pitanje za pretragu Apollo G5 ERP dokumentacije "
    "(najviše 28 reči, srpski latinica). Zadrži sve tačne šifre formi (npr. CDC006M004, FCM008M004), šifre dokumenata "
    "(npr. P03, P05, IF4, CO, PR03, JE) i šifre grešaka (npr. APL:00005) iz prethodnog konteksta na koje se pitanje odnosi. "
    "Ispiši SAMO preoblikovano pitanje bez objašnjenja."
)

CORRECTIVE_REWRITE_SYSTEM = (
    "Prva pretraga Apollo G5 ERP baze znanja nije našla dovoljno dobar dokaz za ovo pitanje. "
    "Preoblikuj pitanje u kratak upit za pretragu (najviše 22 reči, srpski latinica) koristeći standardne Apollo ERP "
    "termine (npr. Dokument menadžer CDC006M004, Izbor stavki CDC007D002, Finansijski nalozi FCM008M004, "
    "Model formiranja FDC001M001, Stanje artikala LIN003D001, Zatvaranje stavki FCM012M001). "
    "Ne izmišljaj nepostojeće šifre. Ispiši SAMO novi upit."
)


def _call_short_text(client, prompt: str, system: str) -> str | None:
    """Run a single short helper generation (condense or corrective rewrite); return None on failure."""
    if client is None:
        return None
    try:
        pieces = [rec["response"] for rec in client.generate(prompt, system) if rec.get("response")]
        text = " ".join("".join(pieces).split()).strip(" \"'\n")
        if 4 <= len(text) <= 320:
            return text
    except Exception:
        return None
    return None


def build_apollo_graph(
    *,
    corpus,
    collection: str,
    ollama,
    chat=None,
    fast_chat=None,
    pack: DomainPackConfig | None = None,
    lookup_db: Path | str | None = None,
    top_k: int = 5,
    kind: str = "both",
    ranker: str = "routed",
    subqueries: tuple[str, ...] = (),
    chroma_host: str | None = None,
    chroma_port: int | None = None,
    on_text=None,
    memory_store: ThreadMemoryStore | None = None,
    started: float | None = None,
):
    """Compile a configured LangGraph StateGraph for one `ask_graph` invocation."""
    cfg = pack or load_pack()
    answer_client = chat or ollama
    helper_client = fast_chat or chat or ollama
    has_lookup = bool(lookup_db and Path(lookup_db).is_file())
    t0 = started if started is not None else perf_counter()

    def condense_node(state: ApolloGraphState) -> dict:
        raw_q = state["query"].strip()
        history = state.get("history") or []
        llm_calls = state.get("llm_calls", 0)
        trace = list(state.get("trace") or [])

        if needs_followup_condense(raw_q, history):
            payload = json.dumps(
                {
                    "prethodni_razgovor": [
                        {
                            "pitanje": turn.get("standalone_query") or turn.get("query", ""),
                            "odgovor": (turn.get("answer") or "")[:500],
                        }
                        for turn in history[-2:]
                    ],
                    "novo_pitanje": raw_q,
                },
                ensure_ascii=False,
            )
            condensed = _call_short_text(helper_client, payload, CONDENSE_SYSTEM)
            if condensed:
                llm_calls += 1
                trace.append("condense_followup")
                return {
                    "standalone_query": condensed,
                    "llm_calls": llm_calls,
                    "trace": trace,
                }

        if should_rewrite_query(raw_q):
            distilled = _call_short_text(helper_client, raw_q, REWRITE_SYSTEM)
            if distilled:
                llm_calls += 1
                trace.append("distill_ticket")
                return {
                    "standalone_query": distilled,
                    "llm_calls": llm_calls,
                    "trace": trace,
                }

        return {
            "standalone_query": raw_q,
            "llm_calls": llm_calls,
            "trace": trace,
        }

    def analyze_node(state: ApolloGraphState) -> dict:
        raw_q = (state.get("search_query") or state.get("standalone_query") or state["query"]).strip()
        base_q = clean_pasted_email_query(raw_q)
        entities = extract_entities(base_q)
        expanded = cfg.expand_query_terms(base_q)
        merged_entities = extract_entities(f"{base_q} {' '.join(expanded)}") if expanded else entities
        route = choose_route(base_q, merged_entities, lookup_available=has_lookup, ver=state.get("ver"))

        # Only attach glossary expansion as a subquery when using --ranker hybrid
        # (retrieval.search enforces subqueries only with ranker=="hybrid" and len<=3).
        # In routed mode, expanded_terms still feed sw3_lookup.sqlite evidence injection.
        if ranker == "hybrid":
            dyn_subqueries = list(subqueries)
            if expanded:
                expansion_subq = " ".join(expanded[:6])
                if expansion_subq not in dyn_subqueries:
                    dyn_subqueries.append(expansion_subq)
            effective_subqueries = tuple(dyn_subqueries[:3])
        else:
            effective_subqueries = ()

        trace = list(state.get("trace") or [])
        trace.append(f"route={route}")
        if expanded:
            trace.append(f"glossary(+{len(expanded)})")

        return {
            "search_query": base_q,
            "expanded_terms": expanded,
            "subqueries": effective_subqueries,
            "entities": merged_entities,
            "route": route,
            "trace": trace,
        }

    def retrieve_node(state: ApolloGraphState) -> dict:
        s_query = state["search_query"]
        ver_clean = state.get("ver")
        expanded = state.get("expanded_terms") or []
        prev_ret_sec = float(state.get("retrieval_seconds") or 0.0)

        options: dict = {
            "top_k": top_k,
            "kind": kind,
            "ranker": ranker,
            "subqueries": tuple(state.get("subqueries") or ())[:3] if ranker == "hybrid" else (),
            "pack": cfg,
        }
        if chroma_host is not None:
            options["chroma_host"] = chroma_host
        if chroma_port is not None:
            options["chroma_port"] = chroma_port

        ret = search(corpus, collection, s_query, ollama, **options)
        results = list(ret["results"])
        search_focuses = tuple(ret.get("search_focuses", ()))

        if has_lookup and state.get("route") == "both":
            lookup_q = f"{s_query} {' '.join(expanded[:6])}".strip() if expanded else s_query
            extra = lookup_evidence_passages(
                lookup_db,
                lookup_q,
                max_passages=3 if ver_clean else 2,
                ver=ver_clean,
            )
            seen_ids = {r.get("id") for r in results}
            for passage in extra:
                if passage.get("id") in seen_ids:
                    continue
                seen_ids.add(passage.get("id"))
                codes = passage.pop("_matched_codes", ())
                matched_focuses = [
                    focus
                    for focus in search_focuses
                    if any(re.search(rf"\b{re.escape(code)}\b", focus, re.I) for code in codes)
                ]
                if matched_focuses:
                    passage["search_focus"] = matched_focuses
                if passage.get("scope", "").startswith("sw3_menu:"):
                    results.insert(0, passage)
                else:
                    results.append(passage)

        return {
            "results": results,
            "search_focuses": search_focuses,
            "retrieval_seconds": prev_ret_sec + float(ret.get("elapsed_seconds") or 0.0),
        }

    def grade_node(state: ApolloGraphState) -> dict:
        grade, reason = grade_results(
            state["search_query"],
            state.get("entities") or {},
            state.get("results") or [],
        )
        trace = list(state.get("trace") or [])
        trace.append(f"grade={grade}({reason})")
        return {"grade": grade, "grade_reason": reason, "trace": trace}

    def after_grade(state: ApolloGraphState) -> str:
        if state.get("grade") == "weak" and int(state.get("retries") or 0) < 1 and helper_client is not None:
            return "rewrite"
        return "generate"

    def rewrite_node(state: ApolloGraphState) -> dict:
        prev_q = state["search_query"]
        retries = int(state.get("retries") or 0) + 1
        llm_calls = int(state.get("llm_calls") or 0)
        trace = list(state.get("trace") or [])

        rewritten = _call_short_text(helper_client, prev_q, CORRECTIVE_REWRITE_SYSTEM)
        if rewritten and rewritten.lower() != prev_q.lower():
            llm_calls += 1
            trace.append("corrective_rewrite")
            return {
                "search_query": rewritten,
                "retries": retries,
                "llm_calls": llm_calls,
                "trace": trace,
            }
        trace.append("rewrite_skipped")
        return {"retries": retries, "llm_calls": llm_calls, "trace": trace}

    def generate_node(state: ApolloGraphState) -> dict:
        effective_q = state.get("standalone_query") or state["query"]
        results = state.get("results") or []
        llm_calls = int(state.get("llm_calls") or 0)
        trace = list(state.get("trace") or [])

        status = answer_from_results(
            effective_q,
            results,
            answer_client,
            retrieval_seconds=state.get("retrieval_seconds") or 0.0,
            started=t0,
            on_text=on_text,
            search_focuses=state.get("search_focuses") or (),
            routed=(ranker == "routed"),
            pack=cfg,
            ver=state.get("ver"),
        )
        if status.get("method") != "insufficient_evidence":
            llm_calls += 1
        trace.append("generate_answer")

        tid = (state.get("thread_id") or "").strip() or None
        if tid and memory_store is not None and status.get("complete") and not status.get("error"):
            memory_store.append_turn(
                tid,
                query=state["query"],
                standalone_query=effective_q,
                answer=status.get("text") or "",
                ver=state.get("ver"),
            )

        status["engine"] = "langgraph"
        status["thread_id"] = tid
        status["standalone_query"] = effective_q
        status["route"] = state.get("route", "hybrid")
        status["retries"] = int(state.get("retries") or 0)
        status["llm_calls"] = llm_calls
        status["trace"] = trace
        return {"llm_calls": llm_calls, "trace": trace, "status": status}

    graph = StateGraph(ApolloGraphState)
    graph.add_node("condense", condense_node)
    graph.add_node("analyze", analyze_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("grade", grade_node)
    graph.add_node("rewrite", rewrite_node)
    graph.add_node("generate", generate_node)

    graph.add_edge(START, "condense")
    graph.add_edge("condense", "analyze")
    graph.add_edge("analyze", "retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", after_grade, {"rewrite": "rewrite", "generate": "generate"})
    graph.add_edge("rewrite", "analyze")
    graph.add_edge("generate", END)

    return graph.compile()


def ask_graph(
    corpus,
    collection,
    query,
    ollama,
    *,
    top_k=3,
    kind="both",
    on_text=None,
    chroma_host=None,
    chroma_port=None,
    ranker="routed",
    subqueries=(),
    chat=None,
    fast_chat=None,
    pack: DomainPackConfig | None = None,
    lookup_db=None,
    ver=None,
    thread_id: str | None = None,
    memory_store: ThreadMemoryStore | None = None,
):
    """Drop-in LangGraph replacement for `answers.ask` with multi-turn memory and 1-retry corrective RAG."""
    started = perf_counter()
    ver_clean = (ver or "").strip().upper() or None
    tid = (thread_id or "").strip() or None
    history = memory_store.recent_turns(tid, limit=3) if (tid and memory_store is not None) else []

    compiled = build_apollo_graph(
        corpus=corpus,
        collection=collection,
        ollama=ollama,
        chat=chat,
        fast_chat=fast_chat,
        pack=pack,
        lookup_db=lookup_db,
        top_k=top_k,
        kind=kind,
        ranker=ranker,
        subqueries=tuple(subqueries),
        chroma_host=chroma_host,
        chroma_port=chroma_port,
        on_text=on_text,
        memory_store=memory_store,
        started=started,
    )
    final_state = compiled.invoke(
        {
            "query": query,
            "ver": ver_clean,
            "thread_id": tid,
            "history": history,
            "retries": 0,
            "llm_calls": 0,
            "retrieval_seconds": 0.0,
            "trace": [],
        }
    )
    return final_state["status"]
