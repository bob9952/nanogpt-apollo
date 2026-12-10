import importlib.util
import json
from pathlib import Path

from apollo_rag.evaluation import load_cases

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "import_support_emails.py"
spec = importlib.util.spec_from_file_location("import_support_emails", SCRIPT)
imp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(imp)


def test_scrub_pii_redacts_sensitive_fields_and_strips_signature():
    raw = (
        "Dobar dan, ne radi knjizenje na formi FCM012M001 za PIB: 101234567.\n"
        "Racun 160-0000000123456-78, kontakt marko@firma.rs ili +381 64 123 4567.\n"
        "lozinka: Tajna123\n"
        "Srdačan pozdrav,\nMarko Petrovic\n"
    )
    cleaned = imp.scrub_pii(raw)
    assert "FCM012M001" in cleaned
    assert "<PIB>" in cleaned and "101234567" not in cleaned
    assert "<BANK_ACCOUNT>" in cleaned and "160-0000000123456-78" not in cleaned
    assert "<EMAIL>" in cleaned and "marko@firma.rs" not in cleaned
    assert "<PHONE>" in cleaned and "123 4567" not in cleaned
    assert "<SECRET>" in cleaned and "Tajna123" not in cleaned
    assert "Marko Petrovic" not in cleaned


def test_extract_qa_pairs_and_export_produces_valid_eval_cases(tmp_path):
    threads = [
        {
            "thread_id": "t1",
            "subject": "Re: Problem sa otvorenim stavkama",
            "messages": [
                {"from": "kupac@klijent.rs", "body": "Ne mogu da zatvorim uplatu kupca na kontu 2040."},
                {"from": "nsubotic@apollog4.com", "body": "Primljeno"},
                {
                    "from": "nsubotic@apollog4.com",
                    "body": "Otvorite formu FCM012M001, izaberite uplatu desnim klikom uzmi, zatim fakturu spusti.",
                },
            ],
        },
        {
            "thread_id": "t2",
            "subject": "Prenos izmedju magacina",
            "messages": [
                {"from": "magacin@klijent.rs", "body": "Kako da prebacim robu iz magacina 01 u magacin 105?"},
                {
                    "from": "nsubotic@apollog4.com",
                    "body": "Koristite opciju Prenos izmedju magacina na formi CDC006M004 i proverite stanje na LIN003D001.",
                },
            ],
        },
    ]
    raw_json = tmp_path / "threads.json"
    raw_json.write_text(json.dumps(threads, ensure_ascii=False), encoding="utf-8")
    jsonl = tmp_path / "qa.jsonl"
    cards_dir = tmp_path / "cards"
    eval_out = tmp_path / "cases.json"

    imp.main(["ingest", str(raw_json), "--output", str(jsonl)])
    imp.main(["export", str(jsonl), "--cards-dir", str(cards_dir), "--eval-out", str(eval_out)])

    assert len(list(cards_dir.glob("*.md"))) == 1
    # Must pass apollo_rag's strict benchmark case validator
    loaded = load_cases(eval_out)
    assert len(loaded) == 1
    assert loaded[0]["id"] == "EMAIL-0002"
    assert "CDC006M004" in loaded[0]["reference_answer"]
