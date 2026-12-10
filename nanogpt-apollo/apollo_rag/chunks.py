"""Passages with original line/column mappings and exact E5 input accounting."""

import hashlib
import json
import re

from .inputs import clean_manual, original_lines


def embedding_text(text: str, section: str | None) -> str:
    """Phase 2 must embed this exact string, including E5's passage prefix."""
    return "passage: " + (section + "\n\n" if section else "") + text


LIST_MARKER = re.compile(
    r"^(?:"
    r"(?:\d{1,3}|[a-zA-Z]|[ivxlcdmIVXLCDM]{1,6})\)\s+\S|"
    r"(?:[a-zA-Z]\d{0,2}|[ivxlcdmIVXLCDM]{1,6})\.\s*\S|"
    r"(?:[A-Z]{1,3}-\d+\.|\d{1,2}\s*[-–—])\s+\S|"
    r"[•▪◦*\-–—]\s+\S"
    r")"
)
LEGAL_HEADING = re.compile(
    r"^(?:(?:Član|Clan|Glava|Odeljak|Poglavlje)\s+(?:\d+|[IVXLCDM]+)\b|" r"Klasa\s+\d+\s*[:\-–—])",
    re.I,
)
SQL_HEADING = re.compile(
    r"^(?:create\s+(?:or\s+replace\s+)?(?:package|procedure|function|trigger|table|view)\b|"
    r"(?:procedure|function)\s+\w+)",
    re.I,
)
DOTTED_HEADING = re.compile(r"^(\d{1,2})(?:\.\d{1,3}){1,4}\.?\s+(\S.*)$")
CHAPTER_HEADING = re.compile(r"^(\d{1,2})(?:\.\s+|\s{2,})([A-ZČĆŽŠĐА-ЯЉЊЋЂЏ]\S.*)$")
SENTENCE_BREAK = re.compile(r"(?<!\bv\d)(?<!\bO\.J)(?<!\bd\.o\.o)\.\s+[A-ZČĆŽŠĐА-ЯЉЊЋЂЏa-zčćžšđ]")


def list_item(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    if LIST_MARKER.match(stripped):
        return True
    # Single-number lines that are not concise chapter titles are procedural steps.
    return bool(re.match(r"^\d{1,3}\.\s+\S", stripped) and not heading(stripped))


def heading(text: str) -> bool:
    stripped = text.strip()
    if not stripped or len(stripped) > 160 or re.search(r"\.{3,}\s*\d+\s*$", stripped):
        return False
    if re.match(r"^#{1,6}\s+\S", stripped) or SQL_HEADING.match(stripped) or LEGAL_HEADING.match(stripped):
        return True
    if LIST_MARKER.match(stripped):
        return False
    if (
        4 <= len(stripped) <= 120
        and stripped.isupper()
        and any(char.isalpha() for char in stripped)
        and not stripped.endswith(".")
    ):
        return True
    if dotted := DOTTED_HEADING.match(stripped):
        chapter, title = int(dotted.group(1)), dotted.group(2).strip()
        return (
            1 <= chapter <= 20
            and len(stripped) <= 120
            and not title.endswith((".", ",", ";", ":", "?", "!"))
            and not SENTENCE_BREAK.search(title)
        )
    if chapter_match := CHAPTER_HEADING.match(stripped):
        chapter, title = int(chapter_match.group(1)), chapter_match.group(2).strip()
        return (
            1 <= chapter <= 20
            and len(stripped) <= 75
            and len(title.split()) <= 8
            and not title.endswith((".", ",", ";", ":", "?", "!"))
            and ". " not in title
        )
    return False


def paragraphs(document):
    lines = original_lines(document)
    removed = []
    if document.kind == "manual":
        lines, removed = clean_manual(lines)
    result, pending = [], []
    section = None

    next_nonempty = [None] * len(lines)
    upcoming = None
    for idx in range(len(lines) - 1, -1, -1):
        next_nonempty[idx] = upcoming
        if lines[idx].text.strip():
            upcoming = lines[idx]

    def pending_only_headings():
        return document.kind == "manual" and bool(pending) and all(heading(item.text) for item in pending)

    def pending_char_count():
        return sum(len(item.text.strip()) + 1 for item in pending)

    def keep_list_together(next_line):
        if document.kind != "manual" or not pending or next_line is None:
            return False
        if pending_char_count() >= 1200:
            return False
        next_text = next_line.text.strip()
        # A true multi-level, legal, or markdown heading always starts a new section.
        if heading(next_text) and not CHAPTER_HEADING.match(next_text):
            return False
        last_text = pending[-1].text.strip()
        if last_text.endswith(":"):
            return True
        in_structured_list = any(item.text.strip().endswith(":") for item in pending) or any(
            list_item(item.text) for item in pending
        )
        return in_structured_list and (list_item(next_text) or bool(CHAPTER_HEADING.match(next_text)))

    def flush():
        if not pending:
            return
        text, spans = "", []
        for line in pending:
            part = line.text.strip() if document.kind == "manual" else line.text
            column_start = line.column_start + (line.text.find(part) if part else 0)
            if text:
                text += " " if document.kind == "manual" else "\n"
            start = len(text)
            text += part
            spans.append(
                {
                    "text_start": start,
                    "text_end": len(text),
                    "line_start": line.number,
                    "line_end": line.number,
                    "column_start": column_start,
                    "column_end": column_start + len(part),
                    "page": line.page,
                }
            )
        result.append((text, spans, section))
        pending.clear()

    for idx, line in enumerate(lines):
        # Keep manual headings with following subheadings/body across blank or page breaks,
        # and keep multi-step lists attached to their colon lead-in across screenshot/page gaps.
        pending_heading = pending_only_headings()
        upcoming_line = next_nonempty[idx]
        if not line.text.strip():
            if not pending_heading and not keep_list_together(upcoming_line):
                flush()
            continue
        if pending and line.page != pending[-1].page and not pending_heading and not keep_list_together(line):
            flush()
        is_heading = heading(line.text)
        if is_heading and CHAPTER_HEADING.match(line.text.strip()) and keep_list_together(line):
            # Inside an active colon/list block, '1. Short item' is a list entry, not a chapter.
            is_heading = False
        if is_heading:
            if pending_heading and len(pending) < 3:
                parent = pending[0].text.strip()
                section = f"{parent} — {line.text.strip()}"
            else:
                flush()
                section = line.text.strip()
        pending.append(line)
    flush()
    return result, removed


def safe_section(section, tokenizer, max_tokens):
    if section is None:
        return None
    # Reserve at least half the budget for body text, measured by the real tokenizer.
    while section and tokenizer.count(embedding_text("", section)) > max_tokens // 2:
        section = section[: len(section) // 2]
    return section or None


def passage_windows(text, section, tokenizer, max_tokens=384, overlap_tokens=32):
    """Keep all characters; overlap uses true tokenizer counts, never estimates."""
    start = 0
    while start < len(text):
        low, high = start + 1, min(len(text), start + max_tokens * 32)
        best = start
        while low <= high:
            mid = (low + high) // 2
            if tokenizer.count(embedding_text(text[start:mid], section)) <= max_tokens:
                best = mid
                low = mid + 1
            else:
                high = mid - 1
        if best == start:
            raise ValueError("Token budget cannot fit a source character plus the passage prefix and section")
        end = best
        if end < len(text):
            boundary = max(text.rfind(" ", start, end), text.rfind("\n", start, end))
            if boundary > start + (end - start) // 2:
                end = boundary + 1
        yield start, end
        if end == len(text):
            break
        if not overlap_tokens:
            start = end
            continue
        low, high, overlap_start = start + 1, end, end
        while low <= high:
            mid = (low + high) // 2
            if tokenizer.count(text[mid:end]) <= overlap_tokens:
                overlap_start = mid
                high = mid - 1
            else:
                low = mid + 1
        start = max(start + 1, overlap_start)


def clipped_spans(spans, start, end):
    result = []
    for span in spans:
        left, right = max(start, span["text_start"]), min(end, span["text_end"])
        if left >= right:
            continue
        result.append(
            {
                **span,
                "text_start": left - start,
                "text_end": right - start,
                "column_start": span["column_start"] + left - span["text_start"],
                "column_end": span["column_start"] + right - span["text_start"],
            }
        )
    return result


def document_chunks(document, tokenizer, svn, max_tokens=384, overlap_tokens=32):
    passages, removed = paragraphs(document)
    chunks = []
    for paragraph_index, (text, spans, original_section) in enumerate(passages):
        section = safe_section(original_section, tokenizer, max_tokens)
        for start, end in passage_windows(text, section, tokenizer, max_tokens, overlap_tokens):
            body = text[start:end]
            mapped = clipped_spans(spans, start, end)
            if not mapped:
                continue
            embedding = embedding_text(body, section)
            count = tokenizer.count(embedding)
            if count > max_tokens:
                raise ValueError("Tokenizer produced a passage over the configured token limit")
            chunk = {
                "kind": document.kind,
                "path": document.path,
                "source_hash": document.source_hash,
                "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "line_start": mapped[0]["line_start"],
                "line_end": mapped[-1]["line_end"],
                "page_start": mapped[0]["page"],
                "page_end": mapped[-1]["page"],
                "section": original_section,
                "embedding_section": section,
                "paragraph_index": paragraph_index,
                "passage_start": start,
                "passage_end": end,
                "text": body,
                "embedding_text": embedding,
                "token_count": count,
                "spans": mapped,
                "svn": svn,
            }
            identity = [document.kind, document.path, document.source_hash, paragraph_index, start, end, embedding]
            chunk["id"] = hashlib.sha256(json.dumps(identity, ensure_ascii=False).encode("utf-8")).hexdigest()
            chunks.append(chunk)
    return chunks, removed
