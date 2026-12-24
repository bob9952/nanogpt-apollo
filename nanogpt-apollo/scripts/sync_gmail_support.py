"""Fetch solved Apollo support threads from Gmail (read-only), scrub PII locally, and build Q&A cards.

All outputs stay strictly inside gitignored data/private/emails/ unless explicitly copied.
Requires the `gmail` CLI (authenticated readonly). Never mutates Gmail state.

Usage:
  python scripts/sync_gmail_support.py --query "from:me sgolubovski" --max 100
  python scripts/sync_gmail_support.py --offline-only   # re-parse cached raw_gmail_threads.json
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apollo_rag.lookup import DOC_CODE_IGNORE, DOC_CODE_RE, ERR_CODE_RE, FORM_CODE_RE, TABLE_CODE_RE  # noqa: E402
from apollo_rag.text import fold_text  # noqa: E402

# ---------------------------------------------------------------------------
# PII & secret scrubbing patterns (strict local redaction before any export)
# ---------------------------------------------------------------------------
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
URL_RE = re.compile(r"https?://\S+", re.I)
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
PHONE_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:\+\d{2,3}[\s\-./]?\(?\d{1,3}\)?[\s\-./]?|\(0\)\d{2}[\s\-./]?|0[1-9]\d[\s\-./])\d{2,4}[\s\-./]?\d{3,4}\b"
)
BANK_ACC_RE = re.compile(r"\b\d{3}-\d{10,13}-\d{2}\b")
PIB_RE = re.compile(r"\b(PIB\s*[:#]?\s*)\d{8,9}\b", re.I)
MB_RE = re.compile(r"\b(MB|Mati[cč]ni\s+broj)\s*[:#]?\s*\d{8}\b", re.I)
JMBG_RE = re.compile(r"\b\d{13}\b")
SECRET_RE = re.compile(
    r"(?i)\b(lozink[aeu]|šifr[aeu]\s+za\s+pristup|sifra\s+za\s+pristup|password|"
    r"pass(?:\s+mu\s+je|\s+je)?|token|api[_\s-]?key)\s*[:=]?\s*\S+"
)

HTML_TAG_RE = re.compile(r"<[^>]+>")
FWD_MARKER_RE = re.compile(
    r"^-{4,}\s*(?:Forwarded\s+Message|Prosle[dđ]ena\s+poruka|Original\s+Message)\s*-{4,}\s*$",
    re.I,
)
FWD_HEADER_LINE_RE = re.compile(
    r"^(?:From|Od|To|Za|Cc|Bcc|Date|Datum|Subject|Tema|Reply-To|Organization|Sent|Poslato)\s*:",
    re.I,
)
REPLY_QUOTE_START_RE = re.compile(
    r"^(?:On\s+.+wrote:|Dana\s+.+(?:je\s+napisao|napisao/la)|_{5,}|From:\s+.+@|Od:\s+.+@)",
    re.I,
)
SIG_START_RE = re.compile(
    r"^(?:--\s*$|Srda[cč]an\s+pozdrav|Lep\s+pozdrav|Veliki\s+pozdrav|Pozdrav[.,!\s]*$|"
    r"Best\s+regards|Kind\s+regards|Regards[.,!\s]*$|Hvala\s+unapred|"
    r"U\s+ime\s+tima|Nikola\s+Suboti[cć]|Slobodan\s+Golubovski|"
    r"Sreten\s+Radulovi[cć]|Dra[sš]ko\s+[CĆ]ulafi[cć]|Dragan\s+Ili[cć]|"
    r"JPT\*\*|Direktor\s+Slu[zž]be|Stru[cč]ni\s+saradnik|Sam\.\s*stru[cč]ni)",
    re.I,
)
GREETING_LINE_RE = re.compile(
    r"^\s*(?:cao|zdravo|zdrapv|podrav|postovan[iae]?|postovanje|dobar\s+dan|dobro\s+jutro|"
    r"dobro\s+vece|pozdrav|hi|hello|dear)\b[^.?!\n]{0,45}[,!\-:]?\s*$",
    re.I,
)
SHORT_ACK_RE = re.compile(
    r"^(?:hvala(?:\s+puno)?|ok|vazi|va[zž]i|primljeno|sad\s+radi|radi|super|odli[cč]no|"
    r"u\s+redu|dogovoreno|proveri[cć]emo|javljam|ispravljamo|zdrav+o+)[\s!.,:)\-]*$",
    re.I,
)

# Noise filter: operational/infra/password-reset threads that should NOT become ERP knowledge cards
NOISE_SUBJECT_RE = re.compile(
    r"\b(?:lozink|password|reset\s+pass|pristup\s+vpn|radi\s+vpn|openvpn|anydesk|teamviewer|"
    r"disk\s+space|storage\s+/u0|restart\s+server|nestanak\s+struje|godi[sš]nji\s+odmor|"
    r"bolovanje|sastanak\s+link|zoom\s+link|faktura\s+za\s+odr[zž]avanje|apollola)\b",
    re.I,
)
NOISE_BODY_RE = re.compile(
    r"\b(?:pass\s+mu\s+je|novi\s+password|nova\s+lozinka|resetova\w*\s+lozink|"
    r"na\s+storage-u\s+/u0|ostalo\s+je\s+[\d.]+\s*[GM]B?\s+slobodnog)\b",
    re.I,
)
ERP_SIGNAL_RE = re.compile(
    r"\b(?:forma|formi|formu|tabela|tabeli|tabelu|izve[sš]taj|report|knji[zž]|konto|konta|"
    r"nalog|faktura|otpremnic|prijemnic|popis|magacin|artikal|artikl|stanje|zalih|storno|"
    r"odobrenj|avans|pdv|dokument|meni|lov|trigger|funkcij|procedur|baza|upit|sql|"
    r"osnovn\w*\s+sredstv|amortizacij|proizvodnj|sastavnic|radni\s+nalog|partner|"
    r"otvoren\w*\s+stavk|zatvaranj|kursn|blagajn|izvod|duplikat|gre[sš]k|poruk|status|"
    r"cdc\d{3}|fcm\d{3}|fdc\d{3}|lit\d{3}|lin\d{3}|ccm\d{3}|scm\d{3}|slc\d{3}|"
    r"fas\d{3}|dms\d{3}|crm\d{3}|uka\d{3}|sal\d{3}|jcdc\d+|jfcm\d+|apl:\d+|alr:)\b",
    re.I,
)

# Client/sensitive identifiers & domains we NEVER want in generic ERP cards
EXCLUDED_DOMAINS = ("lo.co.me", "lovcenauto", "lovcen-osiguranje", "lovcenbanka", "apollola")
CLIENT_SKIP_RE = re.compile(
    r"\b(?:lov[cć]en|lo\.co\.me|osiguranj|prijav\w*\s+stet|predmet\w*\s+stet|modul\w*\s+stet|"
    r"polisa|polise|polisi|polisu|regres|ostecenik|tarifacij|likvidator|bonovi|"
    r"udaljeni\s+ogled|osporenj\w*\s+reklamacij|auto\s+odgovornost|kasko)\b",
    re.I,
)


def normalize_subject(subject: str) -> str:
    s = re.sub(r"^(?:(?:re|fwd|fw|odg|prosle[dđ]eno)\s*:\s*)+", "", (subject or "").strip(), flags=re.I)
    return re.sub(r"\s+", " ", s).strip()


def _part_charset(part: dict) -> str:
    for h in part.get("headers") or []:
        if (h.get("name") or "").lower() == "content-type":
            m = re.search(r'charset="?([A-Za-z0-9._-]+)"?', str(h.get("value") or ""), re.I)
            if m:
                return m.group(1)
    return "utf-8"


def decode_gmail_body(payload: dict) -> str:
    """Extract best plain-text body from a Gmail API message payload."""
    plain_parts: list[str] = []
    html_parts: list[str] = []

    def walk(part: dict):
        if not isinstance(part, dict):
            return
        fname = part.get("filename") or ""
        if fname:
            return
        mime = (part.get("mimeType") or "").lower()
        body_data = (part.get("body") or {}).get("data")
        if body_data and mime in {"text/plain", "text/html"}:
            padded = body_data + "=" * (-len(body_data) % 4)
            charset = _part_charset(part)
            try:
                raw_bytes = base64.urlsafe_b64decode(padded)
                try:
                    decoded = raw_bytes.decode(charset, errors="strict")
                except (LookupError, UnicodeDecodeError):
                    decoded = raw_bytes.decode("utf-8", errors="replace")
            except Exception:
                decoded = ""
            if decoded:
                if mime == "text/plain":
                    plain_parts.append(decoded)
                else:
                    text = re.sub(r"<(?:br|p|div|li|tr)\b[^>]*>", "\n", decoded, flags=re.I)
                    text = HTML_TAG_RE.sub(" ", text)
                    html_parts.append(html.unescape(text))
        for sub in part.get("parts") or []:
            walk(sub)

    walk(payload)
    return "\n".join(plain_parts or html_parts)


def clean_message_body(raw_text: str, *, unwrap_forwarded: bool = False) -> str:
    """Strip reply quotes, greetings, signatures, and redact all PII/secrets."""
    text = (
        (raw_text or "")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\xa0", " ")
        .replace("\u200b", "")
        .replace("\ufeff", "")
        .replace("\xad", "")
    )
    lines = text.splitlines()

    # If a message is a forward (e.g. Slobodan forwarding a client question to Nikola),
    # unwrap the forwarded section and skip its header block instead of truncating at it.
    if unwrap_forwarded:
        fwd_idx = None
        for i, line in enumerate(lines):
            if FWD_MARKER_RE.match(line.strip()):
                fwd_idx = i
                break
        if fwd_idx is not None:
            intro_lines = [ln.strip() for ln in lines[:fwd_idx] if ln.strip()]
            rest = lines[fwd_idx + 1 :]
            # Skip forwarded RFC header lines right after the marker
            k = 0
            while k < len(rest):
                st = rest[k].strip()
                if not st or FWD_HEADER_LINE_RE.match(st):
                    k += 1
                    continue
                break
            lines = (intro_lines + [""] + rest[k:]) if intro_lines else rest[k:]

    out_lines: list[str] = []
    for raw in lines:
        stripped = raw.strip()
        if not stripped:
            if out_lines and out_lines[-1] != "":
                out_lines.append("")
            continue
        if stripped.startswith(">"):
            continue
        if FWD_MARKER_RE.match(stripped) or REPLY_QUOTE_START_RE.match(stripped):
            break
        folded = fold_text(stripped)
        if SIG_START_RE.match(folded):
            break
        # Drop pure greeting lines at the top of the message
        if not out_lines and GREETING_LINE_RE.match(folded):
            continue
        # Drop inline greeting prefix on first content line ("Poštovani, proverio sam...")
        if not out_lines:
            m = re.match(
                r"^(?:cao|zdravo|zdrapv|podrav|postovan[iae]?|postovanje|dobar\s+dan|dobro\s+jutro)\b(?:\s+\S+){0,2}\s*[,!]\s+",
                folded,
                re.I,
            )
            if m:
                stripped = stripped[m.end() :].strip()
                if not stripped:
                    continue
        # Stop if a nested reply quote starts via Serbian "Poštovani," after we already have content
        # and there were 2+ blank lines (classic Outlook unquoted reply chain)
        out_lines.append(stripped)

    cleaned = "\n".join(out_lines)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

    # Local PII & credential redaction
    cleaned = SECRET_RE.sub(r"\1 <SECRET>", cleaned)
    cleaned = EMAIL_RE.sub("<EMAIL>", cleaned)
    cleaned = URL_RE.sub("<URL>", cleaned)
    cleaned = IPV4_RE.sub("<IP>", cleaned)
    cleaned = BANK_ACC_RE.sub("<BANK_ACCOUNT>", cleaned)
    cleaned = PIB_RE.sub(r"\1<PIB>", cleaned)
    cleaned = MB_RE.sub(r"\1: <MB>", cleaned)
    cleaned = JMBG_RE.sub("<JMBG>", cleaned)
    cleaned = PHONE_RE.sub("<PHONE>", cleaned)
    return cleaned.strip()


def extract_apollo_entities(text: str) -> dict[str, list[str]]:
    forms = sorted({m.upper() for m in FORM_CODE_RE.findall(text)})
    errors = sorted({f"{tp.upper()}:{mess.upper()}" for tp, mess in ERR_CODE_RE.findall(text)})
    tables = sorted({t.upper() for t in TABLE_CODE_RE.findall(text) if not any(f.startswith(t.upper()) for f in forms)})
    docs = sorted(
        {
            d.upper()
            for d in DOC_CODE_RE.findall(text)
            if d.upper() not in DOC_CODE_IGNORE and d.upper() not in forms and d.upper() not in tables
        }
    )
    reports = sorted({m.upper() for m in re.findall(r"\bJ[A-Z]{2,4}\d{6,10}\b", text, re.I)})
    return {"forms": forms, "errors": errors, "tables": tables, "docs": docs, "reports": reports}


def _header(msg: dict, name: str) -> str:
    low = name.lower()
    for h in (msg.get("payload") or {}).get("headers") or []:
        if (h.get("name") or "").lower() == low:
            return str(h.get("value") or "")
    return ""


def fetch_gmail_threads(query: str, max_threads: int, cache_path: Path, *, delay: float = 0.4) -> list[dict]:
    gmail_bin = shutil.which("gmail")
    if not gmail_bin:
        raise RuntimeError("`gmail` CLI not found on PATH.")

    existing_by_id: dict[str, dict] = {}
    if cache_path.is_file():
        try:
            for item in json.loads(cache_path.read_text(encoding="utf-8")):
                if isinstance(item, dict) and item.get("id"):
                    existing_by_id[item["id"]] = item
        except Exception:
            pass

    list_res = subprocess.run(
        [gmail_bin, "readonly", "threads", query, "--max", str(max_threads), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if list_res.returncode != 0:
        raise RuntimeError(f"gmail readonly threads failed: {list_res.stderr.strip() or list_res.stdout.strip()}")

    listed = json.loads(list_res.stdout or "[]")
    thread_ids = [t["id"] for t in listed if isinstance(t, dict) and t.get("id")]
    print(f"Gmail matched {len(thread_ids)} threads for query={query!r} (max={max_threads})")

    fetched = 0
    ordered: list[dict] = []
    for idx, tid in enumerate(thread_ids, 1):
        if tid in existing_by_id:
            ordered.append(existing_by_id[tid])
            continue
        res = None
        for attempt in range(4):
            res = subprocess.run(
                [gmail_bin, "readonly", "get-thread", tid, "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if res.returncode == 0:
                break
            err = res.stderr.strip()
            if "Quota exceeded" in err and attempt < 3:
                wait_s = 25 + 20 * attempt
                print(f"  [RATE LIMIT] pausing {wait_s}s before retry on thread {tid}...", flush=True)
                time.sleep(wait_s)
                continue
            break
        if res is None or res.returncode != 0:
            print(f"  [WARN] skipped thread {tid}: {(res.stderr if res else '').strip()[:120]}", file=sys.stderr)
            continue
        raw_thread = json.loads(res.stdout)
        compact_msgs = []
        for m in raw_thread.get("messages") or []:
            compact_msgs.append(
                {
                    "id": m.get("id", ""),
                    "from": _header(m, "From"),
                    "to": _header(m, "To"),
                    "cc": _header(m, "Cc"),
                    "date": _header(m, "Date"),
                    "subject": _header(m, "Subject"),
                    "body": decode_gmail_body(m.get("payload") or {}),
                }
            )
        subject = ""
        for cm in compact_msgs:
            if cm["subject"]:
                subject = cm["subject"]
                break
        record = {"id": tid, "subject": subject, "messages": compact_msgs}
        existing_by_id[tid] = record
        ordered.append(record)
        fetched += 1
        if delay > 0:
            time.sleep(delay)
        if fetched % 20 == 0 or idx == len(thread_ids):
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(
                json.dumps(list(existing_by_id.values()), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"  Fetched {fetched} new threads ({idx}/{len(thread_ids)} total, checkpoint saved)...", flush=True)

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(list(existing_by_id.values()), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Cached {len(existing_by_id)} threads total in {cache_path}")
    return list(existing_by_id.values())


def _is_me(sender: str, my_addresses: tuple[str, ...]) -> bool:
    low = sender.lower()
    return any(addr.lower() in low for addr in my_addresses)


def _is_internal(sender: str, internal_domains: tuple[str, ...]) -> bool:
    low = sender.lower()
    return any(dom.lower() in low for dom in internal_domains)


def split_single_reply_with_quote(raw_text: str) -> tuple[str, str]:
    """Split a single CC'd reply message into (reply_top, quoted_question_below)."""
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.splitlines()
    split_idx = None
    for i, raw in enumerate(lines):
        st = raw.strip()
        if i > 0 and (
            REPLY_QUOTE_START_RE.match(st)
            or FWD_MARKER_RE.match(st)
            or (st.startswith(">") and any(ln.strip() and not ln.strip().startswith(">") for ln in lines[:i]))
        ):
            split_idx = i
            break
    if split_idx is None:
        return "", ""
    top_raw = "\n".join(lines[:split_idx])
    rest = lines[split_idx:]
    # Strip leading quote marker line(s) and quoted RFC headers
    if rest and (REPLY_QUOTE_START_RE.match(rest[0].strip()) or FWD_MARKER_RE.match(rest[0].strip())):
        rest = rest[1:]
    unquoted = []
    header_zone = True
    for raw in rest:
        st = re.sub(r"^(?:>\s*)+", "", raw).strip()
        if header_zone:
            if not st or FWD_HEADER_LINE_RE.match(st):
                continue
            header_zone = False
        unquoted.append(st)
    reply_clean = clean_message_body(top_raw, unwrap_forwarded=False)
    quote_clean = clean_message_body("\n".join(unquoted), unwrap_forwarded=False)
    return reply_clean, quote_clean


def build_qa_pairs(
    threads: list[dict],
    *,
    my_addresses: tuple[str, ...],
    internal_domains: tuple[str, ...],
) -> tuple[list[dict], Counter]:
    pairs: list[dict] = []
    skipped = Counter()
    seen_qa_keys: set[tuple[str, str]] = set()

    for thread in threads:
        raw_subject = thread.get("subject") or ""
        subject = clean_message_body(normalize_subject(raw_subject))
        messages = thread.get("messages") or []
        if not messages:
            skipped["empty"] += 1
            continue

        if NOISE_SUBJECT_RE.search(fold_text(subject)):
            skipped["noise_subject"] += 1
            continue

        # Hard-exclude any thread where ANY sender/recipient/header or raw body mentions Lovcen / @lo.co.me
        thread_meta_blob = " ".join(
            f"{m.get('from', '')} {m.get('to', '')} {m.get('cc', '')} {m.get('subject', '')}" for m in messages
        ).lower()
        if any(dom in thread_meta_blob for dom in EXCLUDED_DOMAINS):
            skipped["excluded_client"] += 1
            continue
        if any(dom in (m.get("body") or "").lower() for m in messages for dom in EXCLUDED_DOMAINS):
            skipped["excluded_client"] += 1
            continue

        question_parts: list[str] = []
        answer_parts: list[str] = []

        if len(messages) == 1:
            msg = messages[0]
            sender = str(msg.get("from") or "")
            if _is_internal(sender, internal_domains) or _is_me(sender, my_addresses):
                rep, q = split_single_reply_with_quote(str(msg.get("body") or ""))
                if len(rep) >= 35 and len(q) >= 20:
                    question_parts.append(q)
                    answer_parts.append(rep)
            if not question_parts or not answer_parts:
                skipped["single_message"] += 1
                continue
        else:
            saw_support_reply = False
            for m_idx, msg in enumerate(messages):
                sender = str(msg.get("from") or "")
                msg_subj = str(msg.get("subject") or "")
                raw_body = str(msg.get("body") or "")
                is_fwd = bool(
                    re.match(r"^(?:fwd|fw|prosle[dđ]eno)\s*:", msg_subj.strip(), re.I)
                    or FWD_MARKER_RE.search(raw_body)
                )
                cleaned = clean_message_body(raw_body, unwrap_forwarded=is_fwd)
                if len(cleaned) < 20 or SHORT_ACK_RE.match(fold_text(cleaned)):
                    continue

                is_me = _is_me(sender, my_addresses)
                is_int = _is_internal(sender, internal_domains)

                if not question_parts:
                    if not is_int or is_fwd or m_idx == 0:
                        question_parts.append(cleaned)
                        continue

                if is_me or is_int:
                    saw_support_reply = True
                    answer_parts.append(cleaned)
                elif not saw_support_reply:
                    question_parts.append(cleaned)

        if not question_parts or not answer_parts:
            skipped["no_qa_pair"] += 1
            continue

        q_text = "\n\n".join(question_parts[:2]).strip()
        a_text = "\n\n".join(answer_parts[:2]).strip()
        combined = f"{subject}\n{q_text}\n{a_text}"
        folded_combined = fold_text(combined)

        if NOISE_BODY_RE.search(folded_combined):
            skipped["noise_body"] += 1
            continue
        if CLIENT_SKIP_RE.search(folded_combined):
            skipped["excluded_client"] += 1
            continue
        if len(a_text) < 45:
            skipped["too_short_answer"] += 1
            continue
        if not ERP_SIGNAL_RE.search(folded_combined):
            skipped["no_erp_signal"] += 1
            continue

        entities = extract_apollo_entities(combined)
        dedup_key = (fold_text(subject)[:80], fold_text(a_text)[:160])
        if dedup_key in seen_qa_keys:
            skipped["duplicate"] += 1
            continue
        seen_qa_keys.add(dedup_key)

        idx = len(pairs) + 1
        pairs.append(
            {
                "id": f"EMAIL-{idx:04d}",
                "thread_id": thread.get("id", ""),
                "subject": subject[:160],
                "question": q_text[:1500],
                "support_reply": a_text[:2200],
                "forms": entities["forms"],
                "tables": entities["tables"],
                "docs": entities["docs"],
                "errors": entities["errors"],
                "reports": entities["reports"],
            }
        )

    return pairs, skipped


def export_cards_and_eval(
    pairs: list[dict],
    *,
    cards_dir: Path,
    eval_out: Path,
    eval_ratio: float = 0.2,
) -> tuple[int, int]:
    cards_dir.mkdir(parents=True, exist_ok=True)
    # Remove old generated EMAIL-*.md files so reruns stay clean
    for old in cards_dir.glob("email-*.md"):
        old.unlink()

    eval_stride = max(2, int(round(1.0 / eval_ratio))) if eval_ratio > 0 else 0
    card_count = 0
    eval_cases: list[dict] = []

    for i, p in enumerate(pairs):
        is_eval = bool(eval_stride and (i % eval_stride == eval_stride - 1))
        tags = p["forms"] + p["tables"] + p["docs"] + p["reports"] + p["errors"]
        primary_tag = tags[0] if tags else "OPSTE"
        slug = re.sub(r"[^a-z0-9]+", "-", fold_text(p["subject"] or p["id"])).strip("-")[:45] or p["id"].lower()

        if is_eval:
            eval_cases.append(
                {
                    "id": p["id"],
                    "query": (f"{p['subject']}. {p['question']}" if p["subject"] else p["question"])[:500],
                    "domain": "real-email",
                    "expected_entities": tags[:8],
                    "reference_answer": p["support_reply"][:1000],
                }
            )
            continue

        meta_parts = []
        if p["forms"]:
            meta_parts.append(f"Forme: `{'`, `'.join(p['forms'][:8])}`")
        if p["tables"]:
            meta_parts.append(f"Tabele: `{'`, `'.join(p['tables'][:8])}`")
        if p["docs"]:
            meta_parts.append(f"Dokumenti: `{'`, `'.join(p['docs'][:8])}`")
        if p["reports"]:
            meta_parts.append(f"Izveštaji: `{'`, `'.join(p['reports'][:6])}`")
        if p["errors"]:
            meta_parts.append(f"Poruke/greške: `{'`, `'.join(p['errors'][:6])}`")
        meta_block = ("\n" + " | ".join(meta_parts) + "\n") if meta_parts else "\n"

        card_md = (
            f"# {p['subject'] or p['id']} ({primary_tag})\n"
            f"{meta_block}\n"
            f"## Pitanje iz podrške\n\n"
            f"{p['question']}\n\n"
            f"## Rešenje i provera\n\n"
            f"{p['support_reply']}\n\n"
            f"*Izvor: anonimizovani slučaj podrške ({p['id']})*\n"
        )
        (cards_dir / f"{p['id'].lower()}-{slug}.md").write_text(card_md, encoding="utf-8", newline="\n")
        card_count += 1

    eval_out.parent.mkdir(parents=True, exist_ok=True)
    eval_out.write_text(json.dumps(eval_cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return card_count, len(eval_cases)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sync solved Apollo Gmail support threads -> scrubbed Q&A cards")
    parser.add_argument(
        "--query",
        default=(
            "(from:apollo.rs OR from:apollog4.com) "
            "-lo.co.me -lovcen -steta -stete -osiguranje -polisa -polise -regres -apollola "
            "-from:noreply -from:no-reply -from:mailer-daemon -category:promotions -category:social"
        ),
        help="Gmail search query",
    )
    parser.add_argument("--max", type=int, default=500, dest="max_threads", help="Max threads to fetch")
    parser.add_argument("--delay", type=float, default=0.85, help="Delay seconds between get-thread calls")
    parser.add_argument("--offline-only", action="store_true", help="Re-process cached raw_gmail_threads.json only")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "data" / "private" / "emails",
        help="Private output directory (gitignored)",
    )
    parser.add_argument("--my-address", action="append", default=["nsubotic@"])
    parser.add_argument(
        "--internal-domain",
        action="append",
        default=["apollog4.com", "apollo.rs", "idir@", "mdjurkovic@", "nbanicevic@", "sgolubovski@"],
    )
    parser.add_argument("--eval-ratio", type=float, default=0.2, help="Fraction held out for eval JSON (0 = all cards)")
    args = parser.parse_args(argv)

    cache_path = args.out_dir / "raw_gmail_threads.json"
    jsonl_path = args.out_dir / "qa_scrubbed.jsonl"
    cards_dir = args.out_dir / "qa-cards"
    eval_out = args.out_dir / "real-email-cases.json"

    if args.offline_only:
        if not cache_path.is_file():
            raise SystemExit(f"Cache file not found: {cache_path}")
        threads = json.loads(cache_path.read_text(encoding="utf-8"))
    else:
        threads = fetch_gmail_threads(args.query, args.max_threads, cache_path, delay=args.delay)

    pairs, skipped = build_qa_pairs(
        threads,
        my_addresses=tuple(args.my_address),
        internal_domains=tuple(args.internal_domain),
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as fh:
        for pair in pairs:
            fh.write(json.dumps(pair, ensure_ascii=False) + "\n")

    card_count, eval_count = export_cards_and_eval(
        pairs, cards_dir=cards_dir, eval_out=eval_out, eval_ratio=args.eval_ratio
    )

    print(f"\nProcessed {len(threads)} threads -> {len(pairs)} clean ERP Q&A pairs")
    print(f"Skipped breakdown: {dict(skipped)}")
    print(f"Exported: {card_count} Markdown Q&A cards -> {cards_dir}")
    print(f"Exported: {eval_count} held-out eval cases -> {eval_out}")

    form_counts = Counter(f for p in pairs for f in p["forms"])
    table_counts = Counter(t for p in pairs for t in p["tables"])
    if form_counts:
        print("Top forms:", form_counts.most_common(10))
    if table_counts:
        print("Top tables:", table_counts.most_common(10))


if __name__ == "__main__":
    main()
