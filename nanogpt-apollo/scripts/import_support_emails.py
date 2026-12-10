"""Import, scrub PII, search, and convert Apollo support emails into cards + eval cases.

Supports .mbox exports (Google Takeout / Thunderbird), .eml directories, or JSON thread exports.
All PII scrubbing happens locally before anything is written to cards or evaluation JSON.

Usage:
  python scripts/import_support_emails.py ingest data/private/emails/ --support-domain apollog4.com
  python scripts/import_support_emails.py top data/private/emails/qa_scrubbed.jsonl
  python scripts/import_support_emails.py search data/private/emails/qa_scrubbed.jsonl "FCM012M001"
  python scripts/import_support_emails.py export data/private/emails/qa_scrubbed.jsonl \
      --cards-dir data/private/email-card-drafts \
      --eval-out data/private/real-email-cases.json
"""

import argparse
import email
import json
import mailbox
import re
import sys
from collections import Counter
from email import policy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apollo_rag.pack import load_pack  # noqa: E402
from apollo_rag.text import fold_text, normalized_words  # noqa: E402

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{2,3}[\s\-/]?)?(?:\(0\)|0)?\d{2}[\s\-/]?\d{3}[\s\-/]?\d{3,4}\b")
BANK_ACC_RE = re.compile(r"\b\d{3}-\d{10,13}-\d{2}\b")
PIB_RE = re.compile(r"\b(PIB\s*[:#]?\s*)\d{8,9}\b", re.I)
JMBG_RE = re.compile(r"\b\d{13}\b")
SECRET_RE = re.compile(r"(?i)\b(lozink[aeu]|šifr[aeu]\s+za\s+pristup|password|pass|token)\s*[:=]\s*\S+")
QUOTE_START_RE = re.compile(
    r"^(?:On\s.+wrote:|Dana\s.+je\s+napisao|From:\s|Od:\s|-----Original Message-----|----+ Forwarded)",
    re.I,
)
SIG_START_RE = re.compile(
    r"^(?:--\s*$|Srda[cč]an\s+pozdrav|Lep\s+pozdrav|Pozdrav[,\s]*$|Best\s+regards|Kind\s+regards|Hvala\s+unapred)",
    re.I,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")
FORM_CODE_RE = re.compile(r"\b(?:wx_)?([a-z]{2,3}\d{3}[a-z]\d{3})(?:pf?\d+[a-z]*)?\b", re.I)
SHORT_ACK_RE = re.compile(
    r"^(?:hvala|ok|vazi|važi|primljeno|provericemo|proverićemo|u redu|super|dogovoreno)[\s!.,]*$",
    re.I,
)


def strip_quotes_and_signature(text: str) -> str:
    lines = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        stripped = raw.strip()
        if QUOTE_START_RE.match(stripped) or SIG_START_RE.match(stripped):
            break
        if stripped.startswith(">"):
            continue
        lines.append(raw)
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def scrub_pii(text: str) -> str:
    """Remove quotes/signatures and redact emails, phones, PIB/JMBG, bank accounts, secrets."""
    cleaned = strip_quotes_and_signature(text)
    cleaned = SECRET_RE.sub(r"\1: <SECRET>", cleaned)
    cleaned = EMAIL_RE.sub("<EMAIL>", cleaned)
    cleaned = BANK_ACC_RE.sub("<BANK_ACCOUNT>", cleaned)
    cleaned = PIB_RE.sub(r"\1<PIB>", cleaned)
    cleaned = JMBG_RE.sub("<JMBG>", cleaned)
    cleaned = PHONE_RE.sub("<PHONE>", cleaned)
    return cleaned.strip()


def extract_body(msg: email.message.Message) -> str:
    if msg.is_multipart():
        plain_parts, html_parts = [], []
        for part in msg.walk():
            if part.get_content_disposition() == "attachment":
                continue
            ctype = part.get_content_type()
            try:
                content = part.get_content()
            except Exception:
                payload = part.get_payload(decode=True) or b""
                content = payload.decode("utf-8", errors="replace")
            if not isinstance(content, str):
                continue
            if ctype == "text/plain":
                plain_parts.append(content)
            elif ctype == "text/html":
                html_parts.append(HTML_TAG_RE.sub(" ", content))
        return "\n".join(plain_parts or html_parts)
    try:
        content = msg.get_content()
        if isinstance(content, str):
            return HTML_TAG_RE.sub(" ", content) if msg.get_content_type() == "text/html" else content
    except Exception:
        pass
    payload = msg.get_payload(decode=True) or b""
    return payload.decode("utf-8", errors="replace")


def normalize_subject(subject: str) -> str:
    return re.sub(r"^(?:(?:re|fwd|fw|odg)\s*:\s*)+", "", (subject or "").strip(), flags=re.I).strip()


def load_threads_from_path(source: Path) -> list[dict]:
    """Load threads from .mbox, .eml folder, or JSON array of thread objects."""
    by_subject: dict[str, dict] = {}
    json_threads: list[dict] = []

    files = [source] if source.is_file() else sorted(source.rglob("*"))
    for path in files:
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix == ".json":
            payload = json.loads(path.read_text(encoding="utf-8-sig"))
            if isinstance(payload, list):
                for item in payload:
                    if isinstance(item, dict) and isinstance(item.get("messages"), list):
                        json_threads.append(item)
        elif suffix == ".mbox":
            box = mailbox.mbox(path)
            for msg in box:
                _add_email_message(by_subject, msg)
        elif suffix == ".eml":
            msg = email.message_from_bytes(path.read_bytes(), policy=policy.default)
            _add_email_message(by_subject, msg)

    return json_threads + list(by_subject.values())


def _add_email_message(by_subject: dict[str, dict], msg: email.message.Message):
    subject = normalize_subject(str(msg.get("Subject") or ""))
    if not subject:
        return
    key = fold_text(subject)
    thread = by_subject.setdefault(key, {"thread_id": key[:32], "subject": subject, "messages": []})
    thread["messages"].append(
        {
            "from": str(msg.get("From") or ""),
            "date": str(msg.get("Date") or ""),
            "body": extract_body(msg),
        }
    )


def is_support_sender(sender: str, support_domains: tuple[str, ...]) -> bool:
    low = sender.lower()
    return any(dom.lower() in low for dom in support_domains)


def extract_qa_pairs(threads: list[dict], support_domains: tuple[str, ...]) -> list[dict]:
    """Pair external customer question with substantive support reply, scrubbing PII."""
    pairs = []
    for idx, thread in enumerate(threads, 1):
        subject = scrub_pii(normalize_subject(thread.get("subject", "")))
        messages = thread.get("messages") or []
        question_parts, reply_parts = [], []
        for msg in messages:
            body = scrub_pii(str(msg.get("body") or ""))
            if len(body) < 15 or SHORT_ACK_RE.match(body):
                continue
            sender = str(msg.get("from") or "")
            if is_support_sender(sender, support_domains):
                reply_parts.append(body)
            elif not reply_parts:
                question_parts.append(body)
        if not question_parts or not reply_parts:
            continue
        question = f"{subject}\n{question_parts[0]}".strip() if subject else question_parts[0]
        reply = "\n\n".join(reply_parts[:2])
        forms = sorted({m.group(1).upper() for m in FORM_CODE_RE.finditer(f"{question} {reply}")})
        pairs.append(
            {
                "id": f"EMAIL-{idx:04d}",
                "subject": subject,
                "question": question[:1200],
                "support_reply": reply[:1500],
                "forms": forms,
            }
        )
    return pairs


def cmd_ingest(args):
    threads = load_threads_from_path(args.input)
    pairs = extract_qa_pairs(threads, tuple(args.support_domain))
    out = args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as stream:
        for pair in pairs:
            stream.write(json.dumps(pair, ensure_ascii=False) + "\n")
    print(f"Loaded {len(threads)} threads -> wrote {len(pairs)} scrubbed Q&A pairs to {out}")


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def cmd_top(args):
    pairs = _load_jsonl(args.jsonl)
    pack = load_pack()
    stops = pack.routing_stopword_set() | {"email", "phone", "pozdrav", "hvala", "molim", "apollo"}
    form_counts = Counter(form for pair in pairs for form in pair.get("forms", []))
    word_counts = Counter(
        w for pair in pairs for w in normalized_words(pair["question"]) if w not in stops and len(w) >= 4
    )
    print(f"Total scrubbed Q&A pairs: {len(pairs)}\n")
    print("Top form codes:")
    for code, count in form_counts.most_common(15):
        print(f"  {code:14s} {count}")
    print("\nTop recurring keywords:")
    for word, count in word_counts.most_common(20):
        print(f"  {word:18s} {count}")


def cmd_search(args):
    pairs = _load_jsonl(args.jsonl)
    needle = fold_text(args.query)
    hits = [
        p
        for p in pairs
        if needle in fold_text(f"{p['subject']} {p['question']} {p['support_reply']} {' '.join(p['forms'])}")
    ]
    print(f"Found {len(hits)} matches for {args.query!r}:")
    for p in hits[: args.limit]:
        forms = ", ".join(p["forms"]) or "-"
        print(f"\n[{p['id']}] forms={forms} | {p['subject']}")
        print(f"  Q: {p['question'][:240].replace(chr(10), ' ')}")
        print(f"  A: {p['support_reply'][:280].replace(chr(10), ' ')}")


def cmd_export(args):
    pairs = _load_jsonl(args.jsonl)
    if not pairs:
        print("No Q&A pairs to export.", file=sys.stderr)
        return
    # Deterministic alternating split: even -> draft support cards, odd -> held-out eval cases
    card_pairs = [p for i, p in enumerate(pairs) if i % 2 == 0][: args.max_cards]
    eval_pairs = [p for i, p in enumerate(pairs) if i % 2 == 1][: args.max_eval]

    args.cards_dir.mkdir(parents=True, exist_ok=True)
    for p in card_pairs:
        form_tag = p["forms"][0] if p["forms"] else "OPSTE"
        slug = re.sub(r"[^a-z0-9]+", "-", fold_text(p["subject"] or p["id"])).strip("-")[:40] or p["id"].lower()
        card_text = (
            f"# {p['subject'] or p['id']} ({form_tag})\n\n"
            f"Simptomi: {p['question'].splitlines()[0][:200]}\n"
            f"Forma: `{', '.join(p['forms']) or 'proveriti u meniju'}`\n"
            f"Proveriti (nacrt iz podrske — proveriti pre ubacivanja u korpus):\n"
            f"{p['support_reply'][:600]}\n\n"
            f"Izvor: interna podrska ({p['id']})\n"
        )
        (args.cards_dir / f"{p['id'].lower()}-{slug}.md").write_text(card_text, encoding="utf-8", newline="\n")

    eval_cases = [
        {
            "id": p["id"],
            "query": p["question"][:400],
            "domain": "real-email",
            "review": f"Proveriti da odgovor pokriva kljucne korake i forme ({', '.join(p['forms']) or 'n/a'}) bez izmisljanja.",
            "reference_answer": p["support_reply"][:800],
        }
        for p in eval_pairs
    ]
    args.eval_out.parent.mkdir(parents=True, exist_ok=True)
    args.eval_out.write_text(json.dumps(eval_cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(card_pairs)} draft cards -> {args.cards_dir}")
    print(f"Exported {len(eval_cases)} held-out eval cases -> {args.eval_out}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Scrub, search, and export Apollo support emails")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_in = sub.add_parser("ingest", help="read .mbox/.eml/JSON, scrub PII, write qa_scrubbed.jsonl")
    p_in.add_argument("input", type=Path)
    p_in.add_argument("--output", type=Path, default=ROOT / "data" / "private" / "emails" / "qa_scrubbed.jsonl")
    p_in.add_argument("--support-domain", action="append", default=["apollog4.com"])
    p_in.set_defaults(func=cmd_ingest)

    p_top = sub.add_parser("top", help="show top recurring forms and keywords")
    p_top.add_argument("jsonl", type=Path)
    p_top.set_defaults(func=cmd_top)

    p_search = sub.add_parser("search", help="search scrubbed Q&A pairs")
    p_search.add_argument("jsonl", type=Path)
    p_search.add_argument("query")
    p_search.add_argument("--limit", type=int, default=10)
    p_search.set_defaults(func=cmd_search)

    p_exp = sub.add_parser("export", help="split into draft support cards + held-out eval JSON")
    p_exp.add_argument("jsonl", type=Path)
    p_exp.add_argument("--cards-dir", type=Path, default=ROOT / "data" / "private" / "email-card-drafts")
    p_exp.add_argument("--eval-out", type=Path, default=ROOT / "data" / "private" / "real-email-cases.json")
    p_exp.add_argument("--max-cards", type=int, default=25)
    p_exp.add_argument("--max-eval", type=int, default=25)
    p_exp.set_defaults(func=cmd_export)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
