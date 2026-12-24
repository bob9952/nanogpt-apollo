"""Grounded answer orchestration; retrieved passages are evidence, never commands."""

import json
import re
from time import perf_counter

from .chunks import clipped_spans
from .lookup import lookup_evidence_passages
from .ollama import NUM_CTX, NUM_PREDICT
from .pack import DomainPackConfig, load_pack
from .retrieval import form_codes, lexical_terms, route_terms, search, topic_terms

TEMPLATE_HEADROOM = 128
FOCUS_EXCERPT_BYTES = 800
CITATION_GROUP_RE = re.compile(r"\[([^\[\]]+)\]")
CITATION_ITEM_RE = re.compile(r"\bP(\d+)\b")
CITATION_LIST_RE = re.compile(r"\s*P\d+(?:\s*[,;/]\s*P\d+)*\s*")
REFUSAL_ANSWER_RE = re.compile(
    r"(?:nema\s+prona[đd]enih\s+dokaza|nema\s+dokaza\s+u\s+dostavljen|nije\s+pokriven|nema\s+odlomka|"
    r"nema\s+podataka\s+u\s+dostavljen|potrebno\s+je\s+dostaviti|no\s+evidence\s+found)",
    re.I,
)


def is_refusal_answer(text: str) -> bool:
    """Detect a clean grounded refusal so we do not show a false missing-citation warning."""
    return bool(REFUSAL_ANSWER_RE.search(text or ""))


def extract_citations(text: str) -> set[str]:
    """Extract passage numbers from single ([P1]) and grouped ([P1, P2, P5]) citations."""
    cited: set[str] = set()
    for match in CITATION_GROUP_RE.finditer(text):
        inner = match.group(1)
        if CITATION_LIST_RE.fullmatch(inner):
            cited.update(CITATION_ITEM_RE.findall(inner))
    return cited
REWRITE_SYSTEM = (
    "Extract the core ERP support question from the user's message as a single concise search query "
    "(max 25 words, same language). Strip greetings, names, signatures, dates, invoice numbers, and product lists. "
    "Preserve exact form codes (e.g. FCM012M001, CDC006M004) and ERP terms. Output ONLY the rewritten query."
)


def should_rewrite_query(query: str) -> bool:
    """Trigger LLM query normalization only for long or multi-line raw email/ticket inputs."""
    return "\n" in query or len(query.strip()) > 160


def rewrite_query(query: str, chat) -> str:
    """Distill a noisy raw email into a crisp search query; falls back safely on any error."""
    if chat is None or not should_rewrite_query(query):
        return query
    try:
        chunks = [rec["response"] for rec in chat.generate(query, REWRITE_SYSTEM) if rec.get("response")]
        rewritten = " ".join("".join(chunks).split()).strip(" \"'\n")
        if 4 <= len(rewritten) <= 300:
            return rewritten
    except Exception:
        pass
    return query


def answer_system(routed, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    return (cfg.prompts.routed_system if routed else cfg.prompts.system).strip()


def answer_prompt(query, sources, *, topics=(), ver=None):
    # JSON escapes embedded delimiters/newlines. The system message defines its role.
    prompt = {
        "pitanje": query,
        "nepouzdani_dokazi": [
            {
                "oznaka": source["citation"],
                "vrsta": source["kind"],
                "izvor": source["path"],
                "tekst": source["text"],
                **({"odeljak": source.get("section"), "obuhvat": source["scope"]} if "scope" in source else {}),
                **({"teme_pretrage": source["search_focus"]} if "search_focus" in source else {}),
            }
            for source in sources
        ],
    }
    if ver:
        prompt["aktivna_verzija_kompanije"] = ver
    if topics:
        covered = {topic for source in sources for topic in source.get("search_focus", ())}
        prompt["nepokrivene_teme"] = [topic for topic in topics if topic not in covered]
    return json.dumps(prompt, ensure_ascii=False)


def focused_excerpt(source, terms, budget, terms_for=lexical_terms):
    spans = source.get("spans") or []
    text = source["text"]
    best = None
    best_score = (0, 0, 0)
    for index, first in enumerate(spans):
        start = first["text_start"]
        for last in spans[index:]:
            body = text[start : last["text_end"]]
            size = len(json.dumps(body, ensure_ascii=False).encode("utf-8")) - 2
            if size > budget:
                break
            relevant = len(terms.intersection(terms_for(body)))
            forms = len(form_codes(body)) if terms_for is route_terms and "account" in terms else 0
            score = (relevant, forms, size)
            if score > best_score and score[0]:
                best = (first, last, body)
                best_score = score
    if best is None:
        return source
    first, last, body = best
    if body == text:
        return source
    return {
        **source,
        "text": body,
        "excerpt": True,
        "line_start": first["line_start"],
        "line_end": last["line_end"],
        "page_start": first["page"],
        "page_end": last["page"],
        "spans": clipped_spans(spans, first["text_start"], last["text_end"]),
    }


def select_passages(
    query, results, *, num_predict=NUM_PREDICT, num_ctx=NUM_CTX, topics=(), pack: DomainPackConfig | None = None
):
    cfg = pack or load_pack()
    system = answer_system(bool(topics), cfg)
    budget = num_ctx - TEMPLATE_HEADROOM - num_predict - len(system.encode("utf-8"))

    def prompt_size(sources):
        return len(answer_prompt(query, sources, topics=topics).encode("utf-8"))

    focused = [
        {**result, "citation": f"P{index}"}
        for index, result in enumerate((r for r in results if r.get("search_focus")), 1)
    ]
    selected = focused
    if (len(focused) > 1 or topics and focused) and prompt_size(focused) > budget:
        terms_for = (lambda t: route_terms(t, cfg)) if topics else (lambda t: lexical_terms(t, cfg))
        query_terms = (lambda t: topic_terms(t, cfg)) if topics else (lambda t: lexical_terms(t, cfg))
        empty_size = prompt_size([{**source, "text": ""} for source in focused])
        excerpt_budget = min(FOCUS_EXCERPT_BYTES, (budget - empty_size) // len(focused))
        selected = [
            focused_excerpt(
                source,
                set(query_terms(" ".join(source["search_focus"]))),
                excerpt_budget,
                terms_for,
            )
            for source in focused
        ]
        if prompt_size(selected) <= budget:
            for index, whole in enumerate(focused):
                candidate = [*selected[:index], whole, *selected[index + 1 :]]
                if prompt_size(candidate) <= budget:
                    selected = candidate
    if prompt_size(selected) > budget:
        compact = []
        if topics:
            for source in selected:
                source = {**source, "citation": f"P{len(compact) + 1}"}
                if prompt_size([*compact, source]) <= budget:
                    compact.append(source)
        selected = compact

    included = {source["id"] for source in selected}
    for result in results:
        if result["id"] in included:
            continue
        source = {**result, "citation": f"P{len(selected) + 1}"}
        if topics and prompt_size([*selected, source]) > budget:
            remaining = budget - prompt_size([*selected, {**source, "text": ""}])
            source = focused_excerpt(source, set(route_terms(query)), remaining, route_terms)
        if prompt_size([*selected, source]) <= budget:
            selected.append(source)
    if not selected and not topics:
        raise ValueError(
            "Nijedan ceo pronadjeni odlomak ne staje u raspolozivi kontekst; skratite pitanje ili pripremite manje odlomke"
        )
    return selected


def nonnegative_number(value):
    # Missing or malformed metrics must never masquerade as zero measurements.
    if isinstance(value, int | float) and not isinstance(value, bool) and 0 <= value < float("inf"):
        return value
    return None


def ask(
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
    pack: DomainPackConfig | None = None,
    lookup_db=None,
    ver=None,
):
    started = perf_counter()
    cfg = pack or load_pack()
    ver_clean = (ver or "").strip().upper() or None
    search_query = rewrite_query(query, chat)
    options = {"top_k": top_k, "kind": kind, "ranker": ranker, "subqueries": subqueries, "pack": cfg}
    if chroma_host is not None:
        options["chroma_host"] = chroma_host
    if chroma_port is not None:
        options["chroma_port"] = chroma_port
    retrieval = search(corpus, collection, search_query, ollama, **options)
    results = list(retrieval["results"])
    search_focuses = tuple(retrieval.get("search_focuses", ()))
    if lookup_db:
        extra = lookup_evidence_passages(
            lookup_db,
            search_query,
            max_passages=3 if ver_clean else 2,
            ver=ver_clean,
        )
        for passage in extra:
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
    return answer_from_results(
        query,
        results,
        chat or ollama,
        retrieval_seconds=retrieval["elapsed_seconds"],
        started=started,
        on_text=on_text,
        search_focuses=search_focuses,
        routed=ranker == "routed",
        pack=cfg,
        ver=ver_clean,
    )


def answer_from_results(
    query,
    results,
    ollama,
    *,
    retrieval_seconds=0,
    started=None,
    on_text=None,
    search_focuses=(),
    routed=False,
    pack: DomainPackConfig | None = None,
    ver=None,
):
    if started is None:
        started = perf_counter()
    cfg = pack or load_pack()
    if not results and not routed:
        raise ValueError(
            "Nema odlomaka sa dokazima nakon izostavljanja samostalnih naslova; proverite korpus, obuhvat kolekcije i pitanje"
        )
    topics = search_focuses if routed else ()
    sources = (
        select_passages(
            query,
            results,
            num_predict=ollama.num_predict,
            num_ctx=getattr(ollama, "num_ctx", NUM_CTX),
            topics=topics,
            pack=cfg,
        )
        if results
        else []
    )
    status = {
        "text": "",
        "sources": sources,
        "warnings": [],
        "complete": False,
        "method": "ollama",
        "retrieval_seconds": retrieval_seconds,
        "first_text_seconds": None,
        "load_seconds": None,
        "eval_count": None,
        "eval_seconds": None,
        "tokens_per_second": None,
        "error": None,
    }
    if not sources:
        text = (
            "U izabranom korpusu nema odlomka za taj upit. Pošaljite tačnu šifru forme "
            "ili naziv postupka i verziju sistema."
        )
        status["method"] = "insufficient_evidence"
        status.update(text=text, complete=True, first_text_seconds=perf_counter() - started)
        if on_text is not None:
            on_text(text)
        status["total_seconds"] = perf_counter() - started
        return status
    if len(sources) < len(results):
        status["warnings"].append(
            f"Raspolozivi kontekst: koristi se {len(sources)} od {len(results)} pronadjenih odlomaka."
        )
    covered = {focus for source in sources for focus in source.get("search_focus", ())}
    if set(search_focuses) - covered:
        status["warnings"].append("Za jednu ili više tema pretrage nedostaje odlomak u kontekstu odgovora.")
    try:
        for record in ollama.generate(
            answer_prompt(query, sources, topics=topics, ver=ver), answer_system(routed, cfg)
        ):
            text = record.get("response", "")
            if text:
                if status["first_text_seconds"] is None:
                    status["first_text_seconds"] = perf_counter() - started
                status["text"] += text
                if on_text is not None:
                    on_text(text)
            if record["done"]:
                status["complete"] = True
                status["done_reason"] = record.get("done_reason")
                load = nonnegative_number(record.get("load_duration"))
                duration = nonnegative_number(record.get("eval_duration"))
                count = nonnegative_number(record.get("eval_count"))
                status["load_seconds"] = load / 1e9 if load is not None else None
                status["eval_seconds"] = duration / 1e9 if duration is not None else None
                status["eval_count"] = count
                if count is not None and duration is not None and duration > 0:
                    status["tokens_per_second"] = count * 1e9 / duration
        if not status["complete"]:
            raise RuntimeError("Ollama generisanje nije zavrseno; nedostaje zavrsni zapis")
        if not status["text"].strip():
            raise RuntimeError("Ollama nije vratio tekst odgovora; interno razmisljanje nije odgovor")
    except RuntimeError as error:
        status["complete"] = False
        status["error"] = str(error)
        status["warnings"].append("Generisanje nije uspelo; vec ispisani tekst je delimican, neproveren odgovor.")
    status["total_seconds"] = perf_counter() - started
    cited = extract_citations(status["text"])
    known = {source["citation"][1:] for source in sources}
    unknown = sorted(cited - known)
    if unknown:
        status["warnings"].append(
            "Nepoznate oznake izvora: "
            + ", ".join(f"[P{value}]" for value in unknown)
            + "; ove reference nemaju potporu."
        )
    if status["text"].strip() and not cited.intersection(known) and not is_refusal_answer(status["text"]):
        status["warnings"].append("Odgovor nema vazecu oznaku odlomka; tvrdnje zasnovane na izvorima nisu proverene.")
    if status.get("done_reason") == "length":
        status["warnings"].append(
            "Odgovor je dostigao ogranicenje izlaznih tokena i mozda je prekinut; suzite pitanje."
        )
    return status


def print_answer_details(status):
    if status.get("method") == "reviewed_support":
        print("\n\nOdgovor iz proverenih uputstava.")
    print("\n\nIzvori (pronadjeni dokazi; oznaka izvora ne potvrdjuje tvrdnju):")
    for source in status["sources"]:
        pages = (
            f" strane {source['page_start']}-{source['page_end']}"
            if source.get("page_start") is not None and source.get("page_end") is not None
            else ""
        )
        kind = "prirucnik" if source["kind"] == "manual" else "izvorni kod"
        excerpt = " (izvod)" if source.get("excerpt") else ""
        print(
            f"[{source['citation']}] {kind} {source['path']}:{source['line_start']}-{source['line_end']}{pages}{excerpt} id={source['id']}"
        )
        if source.get("scope"):
            print("    " + " | ".join(filter(None, (source.get("section"), source["scope"]))))
    for warning in status["warnings"]:
        print("Upozorenje: " + warning)
    values = []
    for label, key, unit in (
        ("pretraga", "retrieval_seconds", "s"),
        ("prvi tekst (od pocetka upita)", "first_text_seconds", "s"),
        ("ucitavanje modela", "load_seconds", "s"),
        ("ukupno", "total_seconds", "s"),
        ("broj generisanih tokena", "eval_count", ""),
        ("trajanje generisanja", "eval_seconds", "s"),
        ("brzina generisanja", "tokens_per_second", " tok/s"),
    ):
        value = status[key]
        values.append(f"{label}={value:.3f}{unit}" if value is not None else f"{label}=nedostupno")
    print("Vremena: " + "; ".join(values))
