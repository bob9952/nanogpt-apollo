"""Lightweight CPU Stage-2 rubric reranker driven by DomainPackConfig."""

from .pack import DomainPackConfig, load_pack
from .text import LOREM_PATTERN, fold_text, meaningful_terms


def detect_domains(text: str, pack: DomainPackConfig | None = None) -> set[str]:
    cfg = pack or load_pack()
    folded = fold_text(text)
    found = {name for name, pattern in cfg.compiled_niche_domains() if pattern.search(folded)}
    for rule in cfg.retrieval.domain_cooccurrence_rules:
        if rule.require_term in folded and any(term in folded for term in rule.any_of):
            found.add(rule.domain)
    return found


def rubric_adjustment(
    chunk: dict,
    query: str,
    query_terms: set[str],
    term_fn,
    pack: DomainPackConfig | None = None,
    *,
    query_has_code: bool = False,
) -> float:
    """Return a deterministic Stage-2 score delta for a single candidate chunk."""
    cfg = pack or load_pack()
    ret = cfg.retrieval
    body = f"{chunk.get('section') or ''} {chunk.get('text') or ''}"
    if LOREM_PATTERN.search(body):
        return -ret.lorem_penalty
    query_domains = detect_domains(query, cfg)
    chunk_domains = detect_domains(body, cfg)
    mismatches = chunk_domains - query_domains
    penalty = ret.domain_mismatch_penalty * len(mismatches)
    if chunk.get("kind") == "source" and not query_has_code:
        penalty += ret.source_without_code_penalty

    section_text = chunk.get("section") or ""
    section_terms = meaningful_terms(term_fn(section_text))
    meaningful_query = meaningful_terms(query_terms)
    section_hits = len(section_terms & meaningful_query)
    bonus = min(ret.max_section_bonus, ret.section_term_bonus * section_hits)
    return bonus - penalty


def rerank_scores(
    chunks: dict,
    query: str,
    scores: dict[str, float],
    term_fn,
    *,
    shortlist: int = 25,
    pack: DomainPackConfig | None = None,
    query_has_code: bool = False,
) -> dict[str, float]:
    """Apply Stage-2 rubric adjustments to the top Stage-1 candidates."""
    if not scores:
        return scores
    cfg = pack or load_pack()
    query_terms = set(term_fn(query))
    top_ids = sorted(scores, key=lambda cid: (-scores[cid], cid))[:shortlist]
    adjusted = dict(scores)
    for cid in top_ids:
        chunk = chunks.get(cid)
        if chunk is not None:
            adjusted[cid] = adjusted[cid] + rubric_adjustment(
                chunk, query, query_terms, term_fn, pack=cfg, query_has_code=query_has_code
            )
    return adjusted
