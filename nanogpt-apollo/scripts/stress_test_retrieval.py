"""Zero-quota retrieval & SW3 lookup stress test for Apollo ERP RAG (0 Gemini API calls).

Tests 32 realistic, adversarial, typo-ridden, and multi-topic Serbian/English Apollo ERP
questions covering logistics, inventory, finance, auth/permissions, document flows, payroll,
fixed assets, CRM/DMS, insurance, and raw email noise.

Modes:
  - lookup : Tests local sw3_lookup.sqlite FTS5 + exact evidence injection (0 Ollama, 0 Chroma, 0 Gemini)
  - chroma : Tests live Chroma + bge-m3 routed retrieval + SW3 lookup injection on Ubuntu (0 Gemini calls)

Usage:
  # Local on Windows or Ubuntu (instant, 0 services needed):
  python scripts/stress_test_retrieval.py --mode lookup

  # On Ubuntu against Chroma + Ollama bge-m3 (0 Gemini API calls):
  docker compose run --rm -v "$PWD/scripts:/scripts:ro" -v "$PWD/data/private:/private:ro" \
    --entrypoint python3 assistant /scripts/stress_test_retrieval.py \
    --mode chroma --corpus /private/corpus-v10-sw3 --collection apollo-sw3-v11-bge-m3 \
    --lookup-db /private/sw3-forms-v2/sw3_lookup.sqlite
"""

import argparse
import json
import os
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apollo_rag.lookup import lookup_evidence_passages, lookup_sw3  # noqa: E402

STRESS_CASES: list[dict] = [
    # --- Inventory & Logistics ---
    {
        "id": "INV-01",
        "category": "inventory",
        "query": "Kako da uradim prenos robe između magacina i proverim stanje zaliha po artiklu?",
        "expect_any": ["I01", "I02", "CDC006M004", "LIN003D001"],
    },
    {
        "id": "INV-02",
        "category": "inventory",
        "query": "Gde otvaram novu grupu artikala u G5?",
        "expect_any": ["LIT001M001", "LIT001"],
    },
    {
        "id": "INV-03",
        "category": "inventory",
        "query": "Kako da podesim podrazumevani konto zaliha za magacin i tip artikla, a gde izuzetak za jedan artikal?",
        "expect_any": ["LIN001M001", "LIT002M001"],
    },
    {
        "id": "INV-04",
        "category": "inventory",
        "query": "Gde se vide lokacije u magacinu i stanje po lokacijama?",
        "expect_any": ["LIN002M001", "LIN003D001", "LIN002"],
    },
    {
        "id": "INV-05",
        "category": "inventory",
        "query": "Tabela za stanje artikala po organizacionoj jedinici LIN003",
        "expect_any": ["LIN003", "LIN003D001"],
    },
    # --- Document Flows (P03/P04/P05/CDC) ---
    {
        "id": "DOC-01",
        "category": "doc_flow",
        "query": "Sta je P03 dokument, a sta je P04 dokument. Kako nastaje P03?",
        "expect_any": ["P03", "P04", "PORUDŽBENICA", "Nalog za prijem", "genproc"],
    },
    {
        "id": "DOC-02",
        "category": "doc_flow",
        "query": "Šta je dokument P05 prijemnica i koji mu je prethodni dokument?",
        "expect_any": ["P05", "P03", "P04"],
    },
    {
        "id": "DOC-03",
        "category": "doc_flow",
        "query": "Koja je tabela za zaglavlje dokumenta CDC006 i stavke CDC007?",
        "expect_any": ["CDC006", "CDC007"],
    },
    {
        "id": "DOC-04",
        "category": "doc_flow",
        "query": "Gde se definišu vrste dokumenata i tokovi dokumenata u G5?",
        "expect_any": ["CDC001M001", "CDC003M001", "CDC013M001"],
    },
    {
        "id": "DOC-05",
        "category": "doc_flow",
        "query": "Ugovori i predmeti u dokument menadžeru CDC004M001",
        "expect_any": ["CDC004M001", "CDC004"],
    },
    # --- Finance & Accounting ---
    {
        "id": "FIN-01",
        "category": "finance",
        "query": "Zašto ne mogu da knjižim dokument? Dokument nije u ravnoteži i sistem nije našao konto zaliha za artikal 56.",
        "expect_any": ["FCM008M003", "FCM008M004", "FDC001M001", "LIN001M001", "APL:00005"],
    },
    {
        "id": "FIN-02",
        "category": "finance",
        "query": "Kupac je uplatio fakturu, ali stavka i dalje stoji kao otvorena. Gde povezujem uplatu i fakturu?",
        "expect_any": ["FCM012M001", "CDC006M200", "FCM008M003"],
    },
    {
        "id": "FIN-03",
        "category": "finance",
        "query": "Kako funkcioniše unos bankovnog izvoda u CDC006M200?",
        "expect_any": ["CDC006M200"],
    },
    {
        "id": "FIN-04",
        "category": "finance",
        "query": "Gde se definiše kontni okvir i model formiranja dokumenta za knjiženje?",
        "expect_any": ["FCM003M001", "FDC001M001"],
    },
    {
        "id": "FIN-05",
        "category": "finance",
        "query": "Šta znači greška APL:00005 prilikom knjiženja?",
        "expect_any": ["APL:00005", "ravnotež"],
    },
    {
        "id": "FIN-06",
        "category": "finance",
        "query": "Gde je obračun osnovnih sredstava i amortizacija u G5?",
        "expect_any": ["FAS001M001", "FAS004M001", "FAS006M001"],
    },
    # --- Users, Auth, System & Metadata ---
    {
        "id": "AUTH-01",
        "category": "auth",
        "query": "Gde se kreiraju korisnici i kompanije, a gde su autorizacije po formama (SCM002, CSS023)?",
        "expect_any": ["SCM001M001", "SCM002", "CSS023"],
    },
    {
        "id": "AUTH-02",
        "category": "auth",
        "query": "Gde se podešavaju LOV upiti i kolone za LOV u G5?",
        "expect_any": ["LOV001M001", "LOV002M001", "LOV001", "LOV002"],
    },
    {
        "id": "AUTH-03",
        "category": "auth",
        "query": "Gde se održavaju poreske tarife i porezi u G5?",
        "expect_any": ["CSS001M001", "CSS003M001", "CSS004M001"],
    },
    {
        "id": "AUTH-04",
        "category": "auth",
        "query": "Gde se unose i pregledaju partneri i kupci?",
        "expect_any": ["CCM001M001", "CCM001D006", "CCM001"],
    },
    {
        "id": "AUTH-05",
        "category": "auth",
        "query": "Gde se podešavaju jezičke labele i softverske komponente SLC001?",
        "expect_any": ["SLC001M001", "SLC001M002", "SLC001"],
    },
    # --- Payroll, DMS, CRM, Delovodnik, Insurance ---
    {
        "id": "MOD-01",
        "category": "modules",
        "query": "Koje forme postoje za obračun plata, vrste primanja i poreze i doprinose?",
        "expect_any": ["SAL002M003", "SAL005M001", "SAL001M002"],
    },
    {
        "id": "MOD-02",
        "category": "modules",
        "query": "Gde je delovodnik i arhivska knjiga u sistemu?",
        "expect_any": ["UKA003M002", "UKA001M001"],
    },
    {
        "id": "MOD-03",
        "category": "modules",
        "query": "Koje forme služe za DMS dokumente i filtere?",
        "expect_any": ["DMS001M002", "DMS001M003", "DMS001D001"],
    },
    {
        "id": "MOD-04",
        "category": "modules",
        "query": "Gde se vode poslovne prilike i partneri u kašnjenju u CRM-u?",
        "expect_any": ["CRM001M001", "CRM001D001", "CRM003M001"],
    },
    {
        "id": "MOD-05",
        "category": "modules",
        "query": "Gde se unose polise osiguranja i prijave štete u G5?",
        "expect_any": ["ZIN001M001", "IDM001M001", "IDM001D001"],
    },
    {
        "id": "MOD-06",
        "category": "modules",
        "query": "Koja forma služi za knjigu tužbi i knjigu žalbi?",
        "expect_any": ["ILW001M001", "ILW001M002"],
    },
    # --- No-diacritics / Typos / Mixed English ---
    {
        "id": "NOISE-01",
        "category": "no_diacritics",
        "query": "dokument nije u ravnotezi fcm008m004",
        "expect_any": ["FCM008M004", "APL:00005", "ravnotež"],
    },
    {
        "id": "NOISE-02",
        "category": "no_diacritics",
        "query": "podrazumevane vrednosti konta zaliha po magacinu i tipu artikla",
        "expect_any": ["LIN001M001", "LIN001"],
    },
    {
        "id": "NOISE-03",
        "category": "english",
        "query": "Where do I configure default ledger accounts for stock balances and open balances by warehouse?",
        "expect_any": ["LIN001M001", "lin001m001"],
    },
    {
        "id": "NOISE-04",
        "category": "raw_email",
        "query": (
            "Postovani Slobodane,\n"
            "zamolila bih vas da nam otvorite nove grupe za artikle: linijski difuzori, podni konvektori, ventili.\n"
            "Pozdrav, Ana"
        ),
        "expect_any": ["LIT001M001", "artikalp", "grupe"],
    },
    {
        "id": "NOISE-05",
        "category": "raw_email",
        "query": (
            "Dobar dan,\n"
            "Treba nam da se zakljuca za promene ARHIVSKA KNJIGA i da pravo editovanja ostane samo za jednog korisnika.\n"
            "Hvala unapred!"
        ),
        "expect_any": ["UKA001M001", "UKA003M002", "CSS023", "SCM001M001"],
    },
]


def _check_hits(haystack: str, expect_any: list[str]) -> list[str]:
    low = haystack.lower()
    return [tok for tok in expect_any if tok.lower() in low]


def run_lookup_mode(db_path: Path) -> list[dict]:
    results = []
    for case in STRESS_CASES:
        t0 = perf_counter()
        raw = lookup_sw3(db_path, case["query"], limit=8)
        injected = lookup_evidence_passages(db_path, case["query"], max_passages=2)
        elapsed = perf_counter() - t0
        blob = json.dumps({"lookup": raw, "injected": injected}, ensure_ascii=False)
        matched = _check_hits(blob, case["expect_any"])
        results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "ok": bool(matched),
                "matched": matched,
                "injected_count": len(injected),
                "elapsed_ms": round(elapsed * 1000, 1),
            }
        )
    return results


def run_chroma_mode(
    corpus: Path,
    collection: str,
    lookup_db: Path | None,
    *,
    top_k: int = 5,
    ranker: str = "routed",
) -> list[dict]:
    from apollo_rag.ollama import Ollama
    from apollo_rag.retrieval import search

    ollama = Ollama(
        os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434"),
        embed_model=os.environ.get("APOLLO_EMBED_MODEL", "bge-m3:latest"),
        dimension=int(os.environ.get("APOLLO_EMBED_DIM", "1024")),
        embed_prefix=os.environ.get("APOLLO_EMBED_PREFIX", "none"),
    )
    chroma_host = os.environ.get("CHROMA_HOST", "127.0.0.1")
    chroma_port = int(os.environ.get("CHROMA_PORT", "8000"))

    results = []
    for case in STRESS_CASES:
        t0 = perf_counter()
        ret = search(
            corpus,
            collection,
            case["query"],
            ollama,
            top_k=top_k,
            kind="both",
            ranker=ranker,
            chroma_host=chroma_host,
            chroma_port=chroma_port,
        )
        injected = lookup_evidence_passages(lookup_db, case["query"], max_passages=2) if lookup_db else []
        elapsed = perf_counter() - t0
        passages = [*ret["results"], *injected]
        blob = "\n".join(
            f"{p.get('path', '')} {p.get('section', '')} {p.get('text', '')}" for p in passages
        )
        matched = _check_hits(blob, case["expect_any"])
        results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "ok": bool(matched),
                "matched": matched,
                "chroma_hits": len(ret["results"]),
                "injected_count": len(injected),
                "top_paths": [p.get("path", "") for p in passages[:4]],
                "elapsed_ms": round(elapsed * 1000, 1),
            }
        )
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description="Zero-quota Apollo ERP retrieval & SW3 lookup stress test")
    parser.add_argument("--mode", choices=("lookup", "chroma"), default="lookup")
    parser.add_argument(
        "--lookup-db",
        type=Path,
        default=ROOT / "data" / "private" / "sw3-forms-v2" / "sw3_lookup.sqlite",
    )
    parser.add_argument("--corpus", type=Path, default=ROOT / "data" / "private" / "corpus-v10-sw3")
    parser.add_argument("--collection", default="apollo-sw3-v11-bge-m3")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args(argv)

    if args.mode == "lookup":
        rows = run_lookup_mode(args.lookup_db.resolve())
    else:
        rows = run_chroma_mode(args.corpus.resolve(), args.collection, args.lookup_db.resolve(), top_k=args.top_k)

    passed = sum(1 for r in rows if r["ok"])
    avg_ms = sum(r["elapsed_ms"] for r in rows) / max(len(rows), 1)
    print(f"Mode: {args.mode} | Passed: {passed}/{len(rows)} ({passed * 100 // len(rows)}%) | Avg: {avg_ms:.1f}ms")
    for r in rows:
        flag = "PASS" if r["ok"] else "MISS"
        inj = f" +sw3({r['injected_count']})" if r["injected_count"] else ""
        print(f"  [{flag}] {r['id']:8s} ({r['elapsed_ms']:6.1f}ms{inj}) matched={r['matched']}")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
