"""Lightweight CPU Stage-2 rubric reranker (section fit + domain-mismatch penalty)."""

import re

SERBIAN_FOLD = str.maketrans({"\u010d": "c", "\u0107": "c", "\u0161": "s", "\u017e": "z", "\u0111": "dj"})
CYRILLIC_FOLD = str.maketrans(dict(zip(
    "абвгдђежзијклљмнњопрстћуфхцчџш",
    "a b v g d dj e z z i j k l lj m n nj o p r s t c u f h c c dz s".split(),
    strict=True,
)))

LOREM_PATTERN = re.compile(
    r"\b(?:lorem\s+ipsum|dolor\s+sit\s+amet|consectetur\s+adipiscing|"
    r"sed\s+do\s+eiusmod|tempor\s+incididunt|ut\s+labore\s+et\s+dolore)\b",
    re.I,
)

# Narrow industry/submodule verticals that frequently cause cross-domain false positives
# when a general ERP question (e.g. invoice cancellation, stock count, item entry) does not mention them.
NICHE_DOMAINS = (
    ("insurance", re.compile(r"\b(?:polis[aeuoi]\w*|osiguranj\w*|kasko\w*|osiguranik\w*|stet[aeu]\b)", re.I)),
    ("dairy", re.compile(r"\b(?:mlek[aoeu]\w*|mlekar\w*|otkupn\w*\s+stanic\w*|masn\w*\s+jedinic\w*|proizvodjac\w*\s+mlek\w*)", re.I)),
    ("bom", re.compile(r"\b(?:sastavnic\w*|normativ\w*|alternativn\w*\s+artikl\w*)", re.I)),
    ("return", re.compile(r"\b(?:povracaj\w*|povrat\w*\s+(?:robe|dobavljac\w*|od\s+kupc\w*))", re.I)),
)

# Penalize unrequested niche verticals enough to rank general ERP passages first in RRF (~0.015-0.033).
DOMAIN_MISMATCH_PENALTY = 0.012
LOREM_PENALTY = 0.05
SECTION_TERM_BONUS = 0.003
MAX_SECTION_BONUS = 0.006


def fold_text(text: str) -> str:
    return text.casefold().translate(CYRILLIC_FOLD).translate(SERBIAN_FOLD)


def detect_domains(text: str) -> set[str]:
    folded = fold_text(text)
    found = {name for name, pattern in NICHE_DOMAINS if pattern.search(folded)}
    # Dairy settlement tables in Imlek manuals combine 'proizvodjac' with 'deduction'/'premium'.
    if "proizvodjac" in folded and ("deduction" in folded or "premium" in folded):
        found.add("dairy")
    return found


def rubric_adjustment(chunk: dict, query: str, query_terms: set[str], term_fn) -> float:
    """Return a deterministic Stage-2 score delta for a single candidate chunk."""
    body = f"{chunk.get('section') or ''} {chunk.get('text') or ''}"
    if LOREM_PATTERN.search(body):
        return -LOREM_PENALTY
    query_domains = detect_domains(query)
    chunk_domains = detect_domains(body)
    mismatches = chunk_domains - query_domains
    penalty = DOMAIN_MISMATCH_PENALTY * len(mismatches)

    section_text = chunk.get("section") or ""
    section_terms = {t for t in term_fn(section_text) if " " not in t and not t.startswith("#")}
    meaningful_query = {t for t in query_terms if " " not in t and not t.startswith("#")}
    section_hits = len(section_terms & meaningful_query)
    bonus = min(MAX_SECTION_BONUS, SECTION_TERM_BONUS * section_hits)
    return bonus - penalty


def rerank_scores(chunks: dict, query: str, scores: dict[str, float], term_fn, *, shortlist: int = 25) -> dict[str, float]:
    """Apply Stage-2 rubric adjustments to the top Stage-1 candidates."""
    if not scores:
        return scores
    query_terms = set(term_fn(query))
    top_ids = sorted(scores, key=lambda cid: (-scores[cid], cid))[:shortlist]
    adjusted = dict(scores)
    for cid in top_ids:
        chunk = chunks.get(cid)
        if chunk is not None:
            adjusted[cid] = adjusted[cid] + rubric_adjustment(chunk, query, query_terms, term_fn)
    return adjusted
