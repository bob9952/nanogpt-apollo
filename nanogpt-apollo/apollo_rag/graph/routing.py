"""Deterministic entity extraction, follow-up detection, routing, and evidence grading.

Zero LLM calls happen in this module so standard questions stay fast and preserve quota.
"""

import re

from ..lookup import DOC_CODE_IGNORE, DOC_CODE_RE, DOC_UPPER_RE, ERR_CODE_RE, ERROR_HINT_RE, FORM_CODE_RE, TABLE_CODE_RE
from ..text import fold_text

FOLLOWUP_CUE_RE = re.compile(
    r"(?:^\s*(?:a\s+|ali\s+|i\s+|pa\s+|dobro[,\s]+|ok[,\s]+|hvala[,\s]+))|"
    r"\b(?:taj|ta|to|tog|tom|toj|tih|tim|ovaj|ova|ovo|ovog|ovom|ovoj|"
    r"isti|ista|isto|istog|istom|njega|njemu|nju|njoj|njih|"
    r"pomenut\w*|naveden\w*|prethodn\w*|stornir\w*\s+ga|zatvor\w*\s+ga)\b",
    re.I,
)

EMAIL_GREETING_LINE_RE = re.compile(
    r"^\s*(?:cao|zdravo|postovani|postovanje|dobar\s+dan|dobro\s+jutro|dobro\s+vece|"
    r"pozdrav|hi|hello|dear)\b[^.?!\n]{0,40}[,!\-:]?\s*$",
    re.I,
)
EMAIL_GREETING_PREFIX_RE = re.compile(
    r"^\s*(?:cao|zdravo|postovani|postovanje|dobar\s+dan|dobro\s+jutro|dobro\s+vece|"
    r"hi|hello|dear)\b(?:\s+\S+){0,3}\s*[,!]\s+",
    re.I,
)
EMAIL_SIGNOFF_LINE_RE = re.compile(
    r"^\s*(?:--\s*$|pozdrav[.,!\s]*$|srdacan\s+pozdrav|lep\s+pozdrav|veliki\s+pozdrav|"
    r"hvala\s+unapred|best\s+regards|kind\s+regards|regards[.,!\s]*$|"
    r"mozemo\s+(?:jos\s+)?da\s+se\s+cujemo)",
    re.I,
)


def clean_pasted_email_query(query: str) -> str:
    """Strip email greetings/sign-offs so pasted support emails don't spawn bogus search topics."""
    raw = (query or "").strip()
    if not raw:
        return raw
    kept: list[str] = []
    for line in raw.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        folded = fold_text(stripped)
        if not kept and EMAIL_GREETING_LINE_RE.match(folded):
            continue
        if kept and EMAIL_SIGNOFF_LINE_RE.match(folded):
            break
        kept.append(stripped)
    cleaned = " ".join(kept).strip()
    # Also strip inline greeting prefix when email was pasted on one line
    if cleaned:
        m = EMAIL_GREETING_PREFIX_RE.match(fold_text(cleaned))
        if m:
            cleaned = cleaned[m.end() :].strip()
    # Strip trailing standalone sign-off sentence if pasted on one line
    cleaned = re.sub(
        r"\s*(?:Pozdrav|Srda[cč]an\s+pozdrav|Lep\s+pozdrav|Hvala\s+unapred)[.,!\s]*$",
        "",
        cleaned,
        flags=re.I,
    ).strip()
    return cleaned if len(cleaned) >= 10 else raw


def _dedup_upper(items) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        u = item.upper()
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def extract_entities(query: str) -> dict[str, list[str]]:
    """Extract explicit Apollo G5 form codes, error codes, table codes, and document codes."""
    text = (query or "").strip()
    if not text:
        return {"forms": [], "errors": [], "tables": [], "docs": []}

    forms = _dedup_upper(FORM_CODE_RE.findall(text))
    errors = _dedup_upper(f"{tp}:{mess}" for tp, mess in ERR_CODE_RE.findall(text))
    tables = [t for t in _dedup_upper(TABLE_CODE_RE.findall(text)) if not any(f.startswith(t) for f in forms)]
    raw_docs = [*DOC_CODE_RE.findall(text), *DOC_UPPER_RE.findall(text)]
    err_parts = {part for code in errors for part in code.split(":")}
    docs = [
        d
        for d in _dedup_upper(raw_docs)
        if d not in DOC_CODE_IGNORE
        and d not in forms
        and d not in tables
        and d not in err_parts
        and len(d) <= 12
    ]
    return {
        "forms": forms,
        "errors": errors,
        "tables": tables,
        "docs": docs,
    }


def needs_followup_condense(query: str, history: list[dict[str, str]]) -> bool:
    """Return True only when prior turns exist AND the new query relies on prior context."""
    if not history:
        return False
    clean = (query or "").strip()
    if not clean:
        return False
    folded = fold_text(clean)
    if FOLLOWUP_CUE_RE.search(folded):
        return True
    words = clean.split()
    entities = extract_entities(clean)
    has_own_anchor = bool(entities["forms"] or errors_or_tables(entities))
    # Short elliptic follow-up like "Kako se stornira?" or "Koji konto ide?" after an active turn
    if len(words) <= 7 and not has_own_anchor:
        return True
    return False


def errors_or_tables(entities: dict[str, list[str]]) -> bool:
    return bool(entities.get("errors") or entities.get("tables"))


def choose_route(
    query: str,
    entities: dict[str, list[str]],
    *,
    lookup_available: bool,
    ver: str | None = None,
) -> str:
    """Choose deterministic retrieval route: 'both' (SW3 SQLite + hybrid) or 'hybrid'."""
    if not lookup_available:
        return "hybrid"
    if (
        ver
        or entities.get("forms")
        or entities.get("errors")
        or entities.get("tables")
        or entities.get("docs")
        or ERROR_HINT_RE.search(query or "")
    ):
        return "both"
    return "hybrid"


def grade_results(
    query: str,
    entities: dict[str, list[str]],
    results: list[dict],
) -> tuple[str, str]:
    """Deterministically grade retrieved evidence before deciding whether to retry once.

    Returns `(grade, reason)` where `grade` is `'ok'` or `'weak'`.
    """
    if not results:
        return "weak", "empty_results"

    combined_blob = "\n".join(
        f"{r.get('id', '')} {r.get('path', '')} {r.get('section', '')} {r.get('text', '')}" for r in results
    ).upper()

    # If the user explicitly named a form or error code, at least one retrieved passage should mention it
    requested_anchors = [*entities.get("forms", ()), *entities.get("errors", ())]
    if requested_anchors:
        matched_any = False
        for anchor in requested_anchors:
            anchor_u = anchor.upper()
            bare = anchor_u.split(":", 1)[-1]
            if anchor_u in combined_blob or (len(bare) >= 4 and bare in combined_blob):
                matched_any = True
                break
        if not matched_any:
            return "weak", f"missing_anchor:{requested_anchors[0]}"

    has_lookup_hit = any(str(r.get("id", "")).startswith("sw3_lookup:") for r in results)
    if has_lookup_hit:
        return "ok", "lookup_grounded"

    top_score = max((float(r.get("score") or 0.0) for r in results), default=0.0)
    top_vec = max(
        (float(r["vector_score"]) for r in results if r.get("vector_score") is not None),
        default=None,
    )
    if top_score < 0.006 and (top_vec is None or top_vec < 0.38):
        return "weak", "low_retrieval_score"

    return "ok", "sufficient_evidence"
