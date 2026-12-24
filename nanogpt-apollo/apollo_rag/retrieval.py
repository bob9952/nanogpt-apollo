"""Query Chroma cosine rankings and cite the original validated passages."""

import re
import threading
from pathlib import PurePosixPath
from time import perf_counter

from chromadb.errors import NotFoundError

from .bundle import load_bundle
from .chroma import chroma_errors, connect
from .index import check_collection, check_kind, collection_settings
from .ollama import ContextTooLong
from .pack import DomainPackConfig, load_pack
from .ranking import RANKERS, BM25Index, reciprocal_rank_fusion
from .rerank import rerank_scores, rubric_adjustment
from .text import fold_text, meaningful_terms, normalized_words, search_words, stem_tokens

_MANUAL_STUB = re.compile(r"^(?:sadr[zž]aj|contents|komentari|napomena|slika)\b[\d\s.:_-]*$", re.I)
_CAPTION_ONLY_RE = re.compile(
    r"^(?:prikaz\s+izve[šs]taja|po[čc]etni\s+izgled|krajnji\s+izgled|izgled\s+(?:date\s+)?forme|slika\s+\d+)\b",
    re.I,
)
_HM_STUB_BODY_RE = re.compile(
    r"^#+\s+.+?\*Putanja:[^*]+\*\s*(?:Osnovni\s+scenario\b(?!.*\b1\.)[^\n]{0,140})?$",
    re.I | re.S,
)

_INDEX_CACHE_LOCK = threading.Lock()
_ROUTED_INDEX_CACHE: dict[tuple, dict] = {}
_HYBRID_INDEX_CACHE: dict[tuple, BM25Index] = {}
_MAX_INDEX_CACHE = 8


def clear_retrieval_cache() -> None:
    """Clear in-memory BM25 / tokenization caches (useful in tests)."""
    with _INDEX_CACHE_LOCK:
        _ROUTED_INDEX_CACHE.clear()
        _HYBRID_INDEX_CACHE.clear()


def _pack_cache_key(cfg: DomainPackConfig) -> tuple:
    return (cfg.domain_id, cfg.version, cfg.retrieval.code_pattern)


def _get_routed_index(chunks: dict, cfg: DomainPackConfig, cache_key: tuple | None) -> dict:
    if cache_key is not None:
        with _INDEX_CACHE_LOCK:
            cached = _ROUTED_INDEX_CACHE.get(cache_key)
            if cached is not None:
                return cached

    documents = {
        identifier: route_terms(chunk["embedding_text"].removeprefix("passage: "), cfg)
        for identifier, chunk in chunks.items()
        if not manual_heading_only(chunk)
    }
    eligible = {identifier: chunks[identifier] for identifier in documents}
    bm25_index = BM25Index(documents)
    forms = containing_forms(chunks, cfg)
    header_words = {
        identifier: search_words(f"{chunk['path']} {chunk.get('section') or ''}")
        for identifier, chunk in eligible.items()
    }
    body_words = {identifier: search_words(chunk["text"]) for identifier, chunk in eligible.items()}
    built = {
        "documents": documents,
        "eligible": eligible,
        "bm25_index": bm25_index,
        "forms": forms,
        "header_words": header_words,
        "body_words": body_words,
    }
    if cache_key is not None:
        with _INDEX_CACHE_LOCK:
            if len(_ROUTED_INDEX_CACHE) >= _MAX_INDEX_CACHE:
                _ROUTED_INDEX_CACHE.pop(next(iter(_ROUTED_INDEX_CACHE)))
            _ROUTED_INDEX_CACHE[cache_key] = built
    return built


def manual_heading_only(chunk):
    if chunk["kind"] != "manual":
        return False
    compact = " ".join(chunk["text"].split())
    if not compact:
        return True
    section = chunk.get("section")
    if section and compact == " ".join(section.split()):
        return True
    if _MANUAL_STUB.fullmatch(compact):
        return True
    if len(compact) < 90 and _CAPTION_ONLY_RE.match(compact):
        return True
    if len(compact) < 220 and _HM_STUB_BODY_RE.fullmatch(compact):
        return True
    # Drop 1-word manual stubs (e.g. "Komentari") that carry no guidance.
    words = compact.split()
    return len(words) == 1 and len(compact) < 24


def lexical_terms(text, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    ignored = cfg.ignored_word_set()
    aliases = cfg.flat_word_aliases()
    raw_words = [word for word in normalized_words(text) if word not in ignored]
    terms = [aliases.get(word, word) for word in raw_words]
    pairs = [" ".join(sorted((left, right))) for left, right in zip(terms, terms[1:], strict=False)]
    stems = stem_tokens(word for word in raw_words if word not in aliases)
    return terms + pairs + stems


def canonical_form_code(code: str, pack: DomainPackConfig | None = None) -> str | None:
    cfg = pack or load_pack()
    stripped = code.lower()
    if cfg.retrieval.code_prefix_strip:
        stripped = re.sub(cfg.retrieval.code_prefix_strip, "", stripped)
    if cfg.retrieval.code_suffix_strip:
        stripped = re.sub(cfg.retrieval.code_suffix_strip, "", stripped)
    return stripped if cfg.code_regex().fullmatch(stripped) and stripped != code.lower() else None


def relaxed_form_codes(codes, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    code_re = cfg.code_regex()
    relaxed = set()
    for code in codes:
        if base := canonical_form_code(code, cfg):
            relaxed.add(base)
        target = base or code
        if code_re.fullmatch(target) and len(target) >= 6:
            relaxed.add(target[:6])
    return relaxed - set(codes)


def form_codes(text, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    code_re = cfg.code_regex()
    return {word for word in normalized_words(text) if code_re.fullmatch(word) or "_" in word}


def exact_matches(chunks, query, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    code_re = cfg.code_regex()
    keys = {word for word in search_words(query) if "_" in word or code_re.fullmatch(word)}
    if not keys:
        return {}
    relaxed = {base for key in keys if (base := canonical_form_code(key, cfg))} - keys
    scored = {}
    for identifier, chunk in chunks.items():
        words = search_words(f"{chunk['path']} {chunk['section'] or ''} {chunk['text']}")
        score = 2 * len(keys & words) + len(relaxed & words)
        if score:
            scored[identifier] = score
    return scored


def passage_scope(passage, pack: DomainPackConfig | None = None):
    if passage["kind"] == "source":
        return "izvorni kod iz korpusa; primena u instalaciji nije potvrđena"
    cfg = pack or load_pack()
    name = PurePosixPath(passage["path"]).name.casefold()
    return cfg.normalized_manual_scopes().get(name, "obuhvat uputstva nije potvrđen")


def route_terms(text, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    stopwords = cfg.routing_stopword_set()
    word_aliases = cfg.flat_word_aliases()
    routing_aliases = cfg.flat_routing_aliases()
    raw_words = [word for word in normalized_words(text) if word not in stopwords]
    words = [routing_aliases.get(word, word_aliases.get(word, word)) for word in raw_words]
    pairs = [" ".join(sorted((left, right))) for left, right in zip(words, words[1:], strict=False)]
    stems = stem_tokens(word for word in raw_words if word not in routing_aliases and word not in word_aliases)
    return words + pairs + stems


def query_topics(query, pack: DomainPackConfig | None = None):
    cfg = pack or load_pack()
    topics = []
    for sentence in re.split(r"[!?;]+|\.(?!\d)(?=\s|$)|,\s+", query):
        words = list(re.finditer(r"\w+", sentence))
        start = 0
        comparison = False
        for left, right in zip(words, words[1:], strict=False):
            current, following = (fold_text(word[0]) for word in (left, right))
            if current == "izmedju":
                comparison = True
                start = right.start()
            if (
                (comparison and current in {"i", "ili"})
                or (current == "i" and following in {"sistem", "nije", "nisu", "ne"})
                or (current in {"i", "a"} and following in {"gde", "gdje", "kako", "sta", "koji", "koje", "zasto"})
            ):
                topics.append(sentence[start : left.start()].strip())
                start = right.start()
                comparison = False
        topics.append(sentence[start:].strip())
    specific = {}
    for topic in topics:
        terms = frozenset(meaningful_terms(route_terms(topic, cfg)) - {"system", "document", "post"})
        if terms:
            specific.setdefault(terms, topic)
    if len(specific) < 3 and any({"stock", "account", "item"} <= terms for terms in specific):
        original = set(route_terms(query, cfg))
        if "default" not in original and ({"balance", "post", "blank"} & original):
            specific[frozenset({"default", "stock", "account"})] = (
                "Podrazumevani konto zaliha po magacinu i tipu artikla"
            )
    return tuple(specific.values())[:3] or (query,)


def containing_forms(chunks, pack: DomainPackConfig | None = None):
    """Carry a numbered form heading into its subsections."""
    cfg = pack or load_pack()
    active_path, active_depth, active_codes = None, 0, set()
    forms = {}
    for identifier, chunk in chunks.items():
        if chunk["path"] != active_path:
            active_path, active_depth, active_codes = chunk["path"], 0, set()
        section = (chunk.get("section") or "").split(" — ")[-1]
        heading = re.match(r"^(\d+(?:\.\d+)+)\.?\s+(.+)$", section)
        if heading and "..." not in heading[2]:
            depth = heading[1].count(".") + 1
            codes = form_codes(heading[2], cfg)
            if codes or depth <= active_depth:
                active_depth, active_codes = depth, codes
        forms[identifier] = active_codes
    return forms


def topic_terms(topic, pack: DomainPackConfig | None = None):
    terms = set(route_terms(topic, pack))
    if {"document", "balance"} <= terms:
        terms.update({"debit", "credit", "financial", "balance financial", "credit debit"})
    if {"stock", "account"} <= terms and "default" not in terms:
        terms.update({"rule", "blank", "state", "partner", "expiration"})
    return terms


def matching_facts(terms, body):
    if {"document", "balance"} <= terms and {"debit", "credit"} <= body:
        return len({"debit", "credit", "balance"} & body)
    if {"stock", "account"} <= terms and {"stock", "account"} <= body:
        if "default" in terms:
            return len({"default", "warehouse", "type"} & body)
        return 2 * ("blank" in body) + len({"rule", "state"} & body)
    if {"account", "blank"} <= terms and {"account", "blank"} <= body:
        return 2
    return 0


def _shortlist_ids(scored, limit):
    return sorted(scored, key=lambda identifier: (-scored[identifier], identifier))[:limit]


def _is_near_duplicate(text: str, seen_sets: list[set[str]], threshold: float = 0.72) -> bool:
    tokens = search_words(text)
    if len(tokens) < 8:
        return False
    for prev in seen_sets:
        union = len(tokens | prev)
        if union and (len(tokens & prev) / union) >= threshold:
            return True
    return False


def routed_candidates(
    chunks,
    forms,
    topic,
    dense,
    lexical,
    limit,
    pack: DomainPackConfig | None = None,
    *,
    header_words_map=None,
    body_words_map=None,
):
    """Rank the supplied topic, using exact codes first with bounded filter relaxation."""
    cfg = pack or load_pack()
    codes = form_codes(topic, cfg)
    terms = topic_terms(topic, cfg)
    scores = reciprocal_rank_fusion(_shortlist_ids(dense, limit), _shortlist_ids(lexical, limit))
    exact = {}
    if codes:
        for candidate_codes in (codes, relaxed_form_codes(codes, cfg)):
            if not candidate_codes:
                continue
            for identifier, chunk in chunks.items():
                header_words = (
                    header_words_map[identifier]
                    if header_words_map is not None
                    else search_words(f"{chunk['path']} {chunk.get('section') or ''}")
                )
                body_words = (
                    body_words_map[identifier] if body_words_map is not None else search_words(chunk["text"])
                )
                section_matches = candidate_codes & (header_words | forms.get(identifier, set()))
                matches = section_matches | (candidate_codes & body_words)
                if matches:
                    exact[identifier] = (len(matches), len(section_matches))
                    scores.setdefault(identifier, 0.0)
            if exact:
                break
        if exact:
            scores = {identifier: scores[identifier] for identifier in exact}

    def term_fn(text):
        return route_terms(text, cfg)

    def order(identifier):
        chunk = chunks[identifier]
        body = set(route_terms(chunk["text"], cfg))
        delta = rubric_adjustment(chunk, topic, terms, term_fn, pack=cfg, query_has_code=bool(codes))
        return (
            *(-count for count in exact.get(identifier, (0, 0))),
            -matching_facts(terms, body),
            -(scores[identifier] + delta),
            identifier,
        )

    return sorted(scores, key=order), scores, set(exact)


def routed_results(chunks, queries, vector_lists, *, top_k, pack: DomainPackConfig | None = None, cache_key=None):
    cfg = pack or load_pack()
    idx = _get_routed_index(chunks, cfg, cache_key)
    eligible = idx["eligible"]
    bm25_index = idx["bm25_index"]
    forms = idx["forms"] if any(form_codes(topic, cfg) for topic in queries) else {}
    header_words_map = idx["header_words"]
    body_words_map = idx["body_words"]
    shortlist = max(20, top_k)
    lists, scores, focuses = [], {}, {}
    for topic, vectors in zip(queries, vector_lists, strict=True):
        terms = topic_terms(topic, cfg)
        lexical = bm25_index.score(terms)
        ranked, topic_scores, code_matched = routed_candidates(
            eligible,
            forms,
            topic,
            vectors,
            lexical,
            shortlist,
            pack=cfg,
            header_words_map=header_words_map,
            body_words_map=body_words_map,
        )
        lists.append(ranked)
        for identifier, score in topic_scores.items():
            scores[identifier] = max(scores.get(identifier, 0.0), score)
        meaningful = meaningful_terms(route_terms(topic, cfg)) - {"system", "document", "post"}
        required = min(2, len(meaningful))
        best = next(
            (
                identifier
                for identifier in ranked
                if identifier in code_matched
                or matching_facts(terms, bm25_index.doc_term_sets.get(identifier, frozenset())) >= 2
                or (required and len(meaningful.intersection(bm25_index.doc_term_sets.get(identifier, frozenset()))) >= required)
            ),
            None,
        )
        if best is not None:
            focuses.setdefault(best, []).append(topic)

    remaining = lists[0]
    if len(lists) > 1:
        fused = reciprocal_rank_fusion(*(ranked[:shortlist] for ranked in lists))
        remaining = sorted(fused, key=lambda key: (-fused[key], key))
    ordered = list(dict.fromkeys((*focuses, *remaining)))
    results = []
    seen_texts = []
    for identifier in ordered:
        if len(results) >= top_k:
            break
        chunk = chunks[identifier]
        dup_threshold = 0.85 if identifier in focuses else 0.72
        if _is_near_duplicate(chunk["text"], seen_texts, threshold=dup_threshold):
            continue
        seen_texts.append(search_words(chunk["text"]))
        result = {
            **chunk,
            "score": scores[identifier],
            "vector_score": max(
                (vectors[identifier] for vectors in vector_lists if identifier in vectors), default=None
            ),
            "scope": passage_scope(chunk, cfg),
        }
        if identifier in focuses:
            result["search_focus"] = focuses[identifier]
        results.append(result)
    covered = {topic for result in results for topic in result.get("search_focus", ())}
    return results, [topic for topic in queries if topic not in covered]


def dense_candidates(target, query, ollama, digest, chunks, kind, limit):
    try:
        vector = ollama.embed([ollama.query_input(query)])[0]
    except ContextTooLong:
        raise ValueError(
            "Query exceeds the embedding context limit; shorten the query; truncation is disabled"
        ) from None
    if ollama.embedding_digest() != digest:
        raise ValueError("Embedding digest changed during search; retry with a stable model")
    candidate_count = min(max(100, limit * 20), len(chunks))
    while True:
        ranking = target.query(
            query_embeddings=[vector.tolist()],
            where={"kind": kind} if kind != "both" else None,
            n_results=candidate_count,
            include=["distances"],
        )
        scores = {}
        for identifier, distance in zip(ranking["ids"][0], ranking["distances"][0], strict=True):
            if identifier not in chunks:
                raise ValueError("Chroma returned an unexpected passage; index with a new --collection name")
            if not manual_heading_only(chunks[identifier]):
                scores[identifier] = 1.0 - distance
        if len(scores) >= limit or candidate_count == len(chunks):
            return scores
        candidate_count = min(candidate_count * 2, len(chunks))


def search(
    corpus,
    collection,
    query,
    ollama,
    *,
    top_k=3,
    kind="both",
    chroma_host="127.0.0.1",
    chroma_port=8000,
    ranker="routed",
    subqueries=(),
    pack: DomainPackConfig | None = None,
):
    started = perf_counter()
    cfg = pack or load_pack()
    check_kind(kind)
    if ranker not in RANKERS:
        raise ValueError(f"Unknown ranker; use {', '.join(RANKERS)}")
    if subqueries and (ranker != "hybrid" or len(subqueries) > 3):
        raise ValueError("Supply up to three separate searches with --ranker hybrid")
    for phrase in (query, *subqueries):
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError("Supply a nonempty search query")
        if len(phrase) > 8192:
            raise ValueError("Search query is too long; shorten it to one focused question")
    queries = query_topics(query, cfg) if ranker == "routed" else tuple(dict.fromkeys((query, *subqueries)))
    if not isinstance(top_k, int) or not 1 <= top_k <= 100:
        raise ValueError("--top-k must be between 1 and 100")
    manifest, chunks = load_bundle(corpus)
    digest = ollama.embedding_digest()
    with chroma_errors():
        client = connect(chroma_host, chroma_port)
        try:
            target = client.get_collection(collection, embedding_function=None)
        except NotFoundError:
            raise ValueError("Chroma collection is missing; run index with this --collection name first") from None
        info = target.metadata or {}
        scope = info.get("kind")
        if scope not in {"manual", "source", "both"}:
            raise ValueError("Chroma collection scope is incompatible; index with a new --collection name")
        expected = {chunk["id"]: chunk for chunk in chunks if scope == "both" or chunk["kind"] == scope}
        check_collection(
            target,
            collection_settings(
                manifest,
                digest,
                scope,
                len(expected),
                embed_model=ollama.embed_model,
                dimension=ollama.dimension,
                embed_prefix=ollama.embed_prefix,
            ),
        )
        if info.get("complete") is not True or target.count() != len(expected):
            raise ValueError(
                "Chroma collection is incomplete; rerun index with the same corpus, kind, and --collection to resume"
            )
        if scope != "both" and kind != scope:
            raise ValueError(
                "Search --kind exceeds this collection scope; use its kind or index a new collection with --kind both"
            )
        selected = {
            identifier: chunk for identifier, chunk in expected.items() if kind == "both" or chunk["kind"] == kind
        }
        results = []
        if selected:
            vector_lists = [
                dense_candidates(
                    target, phrase, ollama, digest, selected, kind, max(top_k, 20) if ranker == "routed" else top_k
                )
                for phrase in queries
            ]
            if ranker == "routed":
                routed_cache_key = (manifest["corpus_fingerprint"], kind, _pack_cache_key(cfg))
                results, uncovered = routed_results(
                    selected, queries, vector_lists, top_k=top_k, pack=cfg, cache_key=routed_cache_key
                )
                return {
                    "query": query,
                    "kind": kind,
                    "ranker": ranker,
                    "results": results,
                    "search_focuses": list(queries),
                    "uncovered_topics": uncovered,
                    "elapsed_seconds": perf_counter() - started,
                    "corpus_fingerprint": manifest["corpus_fingerprint"],
                    "embedding_model": ollama.embed_model,
                    "embedding_digest": digest,
                    "embedding_dimension": ollama.dimension,
                    "embedding_prefix": ollama.embed_prefix,
                }
            vector_scores = vector_lists[0] if vector_lists else {}
            exact = {}
            if ranker == "dense":
                scores = vector_scores
            else:
                hybrid_key = (manifest["corpus_fingerprint"], kind, _pack_cache_key(cfg))
                with _INDEX_CACHE_LOCK:
                    hybrid_idx = _HYBRID_INDEX_CACHE.get(hybrid_key)
                if hybrid_idx is None:
                    documents = {
                        identifier: lexical_terms(chunk["embedding_text"].removeprefix("passage: "), cfg)
                        for identifier, chunk in selected.items()
                        if not manual_heading_only(chunk)
                    }
                    hybrid_idx = BM25Index(documents)
                    with _INDEX_CACHE_LOCK:
                        if len(_HYBRID_INDEX_CACHE) >= _MAX_INDEX_CACHE:
                            _HYBRID_INDEX_CACHE.pop(next(iter(_HYBRID_INDEX_CACHE)))
                        _HYBRID_INDEX_CACHE[hybrid_key] = hybrid_idx
                lexical_lists = [hybrid_idx.score(set(lexical_terms(phrase, cfg))) for phrase in queries]
                exact = exact_matches(
                    {identifier: selected[identifier] for identifier in hybrid_idx.doc_term_sets}, query, cfg
                )
                shortlist = max(20, top_k)
                dense_ranks = [_shortlist_ids(scored, shortlist) for scored in vector_lists]
                lexical_ranks = [_shortlist_ids(scored, shortlist) for scored in lexical_lists]
                scores = reciprocal_rank_fusion(*dense_ranks, *lexical_ranks)
                scores = rerank_scores(
                    selected,
                    query,
                    scores,
                    lambda t: route_terms(t, cfg),
                    shortlist=shortlist,
                    pack=cfg,
                    query_has_code=bool(form_codes(query, cfg)),
                )
                for identifier, matches in exact.items():
                    if matches:
                        scores.setdefault(identifier, 0.0)
            ranked = sorted(scores, key=lambda identifier: (-exact.get(identifier, 0), -scores[identifier], identifier))
            seen_texts = []
            for identifier in ranked:
                if len(results) >= top_k:
                    break
                chunk = selected[identifier]
                if _is_near_duplicate(chunk["text"], seen_texts):
                    continue
                seen_texts.append(search_words(chunk["text"]))
                results.append(
                    {
                        **chunk,
                        "score": scores.get(identifier, 0.0),
                        "vector_score": vector_scores.get(identifier),
                    }
                )
        return {
            "query": query,
            "kind": kind,
            "ranker": ranker,
            "results": results,
            "search_focuses": [],
            "elapsed_seconds": perf_counter() - started,
            "corpus_fingerprint": manifest["corpus_fingerprint"],
            "embedding_model": ollama.embed_model,
            "embedding_digest": digest,
            "embedding_dimension": ollama.dimension,
            "embedding_prefix": ollama.embed_prefix,
        }
