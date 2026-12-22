import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apollo_rag.lookup import lookup_evidence_passages, lookup_sw3  # noqa: E402
from scripts.build_sw3_db import build_db  # noqa: E402
from scripts.generate_g5_docs import generate_from_db  # noqa: E402


def _write_json(path, rows):
    path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")


def test_build_sw3_db_fts5_lookup_and_docs(tmp_path):
    ddl = tmp_path / "ddl"
    meta = tmp_path / "meta"
    meta.mkdir()

    # Company schemas: sab + cpa, including backup noise to filter out
    (ddl / "sab").mkdir(parents=True)
    (ddl / "cpa").mkdir(parents=True)
    (ddl / "sab" / "cdc006.sql").write_text(
        """
        create table sab.cdc006 (
            doc varchar(32) not null,
            docno numeric(38) not null,
            centr varchar(32) not null,
            prtn varchar(32),
            primary key (doc, docno, centr)
        );
        comment on column sab.cdc006.prtn is 'Partner code';
        create index cdc006_prtn_idx on sab.cdc006 (prtn);
        """,
        encoding="utf-8",
    )
    (ddl / "cpa" / "cdc006.sql").write_text("create table cpa.cdc006 (doc varchar(32) primary key);", encoding="utf-8")
    (ddl / "cpa" / "brisati_99.sql").write_text("create table cpa.brisati_99 (id int);", encoding="utf-8")
    (ddl / "sab" / "cdc006_05022024.sql").write_text("create table sab.cdc006_05022024 (id int);", encoding="utf-8")

    # Form master + block + core fin schema
    (ddl / "p_wx_lit001m001pf1").mkdir()
    (ddl / "p_wx_lit001m001pf1" / "when_new_form_instance.sql").write_text(
        """
        create function p_wx_lit001m001pf1.when_new_form_instance() returns void language plpgsql as $$
        begin
            perform fs_lib2.user_limit_2('LIT001M001');
            perform json_apollo.execute_query('wx_lit001m001p1');
        end;
        $$;
        """,
        encoding="utf-8",
    )
    (ddl / "p_wx_lit001m001p1").mkdir()
    (ddl / "p_wx_lit001m001p1" / "insert_data.sql").write_text(
        """
        create function p_wx_lit001m001p1.insert_data() returns void language plpgsql as $$
        begin
            perform fin.check_fin_status();
            perform mess.txt('APL', '00123');
            insert into cdc006(doc) values ('P04');
        end;
        $$;
        """,
        encoding="utf-8",
    )
    (ddl / "fin").mkdir()
    (ddl / "fin" / "check_fin_status.sql").write_text(
        "create function fin.check_fin_status() returns int language plpgsql as $$ begin return 1; end; $$;",
        encoding="utf-8",
    )

    # Metadata exports
    (meta / "scm004.txt").write_text("|ver|ver_p|\n|---|---|\n|TEKO|BASE|\n", encoding="utf-8")
    (meta / "slc011-data.txt").write_text(
        "|menu|menu_p|ver|lang|dsc|\n|---|---|---|---|---|\n|ROOT||BASE|SER|Glavni meni|\n",
        encoding="utf-8",
    )
    (meta / "slc002.txt").write_text(
        "|menu|menu_p|ver|frm|code1|code2|lang|dsc|\n"
        "|---|---|---|---|---|---|---|---|\n"
        "|LIT001M001|ROOT|BASE|LIT001M001|!|!|SER|Grupe artikala|\n",
        encoding="utf-8",
    )
    (meta / "slc003_menus.txt").write_text(
        "|role|dt|us|menu|menu_p|ver|\n|---|---|---|---|---|---|\n|ADMIN|||LIT001M001|ROOT|BASE|\n",
        encoding="utf-8",
    )
    (meta / "slc001_sw3.txt").write_text(
        "|frm|field|value|ttip|hint|item_type|datatype|lov|lov1|attrib|ver|code1|code2|lang|x|y|\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        "|wx_lit001m001p1|FGRP|Grupa:|Šifra grupe|Unesi grupu|TEXT ITEM|CHAR||wx_lit001_fgrp|DEN|BASE|!|!|SER|1|1|\n",
        encoding="utf-8",
    )
    _write_json(
        meta / "slc004_sw3_s3.json",
        [{"tp": "APL", "mess": "00123", "dsc": "Dokument nije u ravnoteži!", "lang": "SER", "ver": "BASE"}],
    )
    _write_json(
        meta / "slc005_sw3_s3.json",
        [
            {
                "frm": "LIT001M001",
                "dsc": "Grupe artikala",
                "tp": "M",
                "webix_type": "grid",
                "menu": "LIT001M001",
                "lang": "SER",
                "ver": "BASE",
            }
        ],
    )
    _write_json(
        meta / "slc009_sw3_s3.json",
        [{"tbl": "CDC006", "dsc": "ZAGLAVLJE DOKUMENTA", "lang": "SER", "ver": "BASE"}],
    )
    _write_json(
        meta / "slc010_sw3_s3.json",
        [{"tbl": "CDC006", "field": "PRTN", "dsc": "Šifra partnera", "lang": "SER", "ver": "BASE"}],
    )
    _write_json(meta / "lov001.json", [{"queryid": "lit001_q1", "querytext": "select fgrp, dsc from lit001"}])
    _write_json(
        meta / "lov002.json",
        [{"lovid": "wx_lit001_fgrp", "columnid": "fgrp", "retfield": "fgrp", "sequ": "1", "code1": "!", "code2": "!"}],
    )
    _write_json(
        meta / "lov003.json",
        [
            {
                "queryid": "lit001_q1",
                "lovid": "wx_lit001_fgrp",
                "bindname": "fgrp",
                "type": "DATA",
                "bindvalue": "fgrp",
                "code1": "!",
                "code2": "!",
            }
        ],
    )
    _write_json(
        meta / "cdc001_sw3_sab.json",
        [{"doc": "P04", "dsc": "Račun dobavljača", "note": "", "doctyp": "L", "fjrn": "UFA"}],
    )
    _write_json(
        meta / "cdc002_sw3_sab.json",
        [{"doc": "P04", "docmode": "P01", "dsc": "Nabavka", "genproc": "P_POST", "doc_c": "P04_R", "docmode_c": "P01"}],
    )
    _write_json(meta / "cdc013_sw3_sab.json", [{"docmode": "P01", "dsc": "Nabavka"}])

    db_path = tmp_path / "sw3_lookup.sqlite"
    stats = build_db(ddl, meta, db_path, overwrite=True)

    assert stats["forms"] == 1
    assert stats["db_tables"] == 1  # brisati_99 and cdc006_05022024 filtered out
    assert stats["functions"] == 3  # pf1 + p1 + fin.check_fin_status
    assert stats["lovs"] == 1
    assert stats["function_messages"] == 1

    # Diacritic-insensitive FTS5 lookup ("racun" -> "Račun dobavljača")
    res_doc = lookup_sw3(db_path, "racun")
    assert res_doc["doc_types"][0]["doc"] == "P04"
    assert res_doc["doc_types"][0]["modes"][0]["doc_c"] == "P04_R"

    # Error message lookup + reverse caller tracking ("ravnotezi" -> "ravnoteži")
    res_msg = lookup_sw3(db_path, "ravnotezi")
    assert res_msg["messages"][0]["mess"] == "00123"
    assert "p_wx_lit001m001p1.insert_data" in res_msg["messages"][0]["used_in"]

    # Table + column dictionary lookup
    res_tbl = lookup_sw3(db_path, "CDC006")
    assert res_tbl["tables"][0]["scopes"] == "sab,cpa"
    assert res_tbl["tables"][0]["dsc_ser"] == "ZAGLAVLJE DOKUMENTA"
    assert any(c["column_name"] == "PRTN" and c["dsc_ser"] == "Šifra partnera" for c in res_tbl["tables"][0]["columns"])

    # Enriched Markdown generation from DB
    docs_dir = tmp_path / "docs"
    written = generate_from_db(db_path, docs_dir, prefixes=("LIT",), overwrite=True)
    assert written == ["LIT001M001"]
    md = (docs_dir / "LIT001M001.md").read_text(encoding="utf-8")
    assert "ZAGLAVLJE DOKUMENTA" in md
    assert "role: `ADMIN`" in md
    assert "LOV `wx_lit001_fgrp`" in md
    assert "Dokument nije u ravnoteži!" in md
    assert "fin.check_fin_status" in md

    # Exact SW3 evidence injection for RAG /api/ask
    p_doc = lookup_evidence_passages(db_path, "Sta je P04 dokument?")
    assert len(p_doc) == 1
    assert "P04" in p_doc[0]["text"]
    assert "Račun dobavljača" in p_doc[0]["text"]
    assert "P04_R" in p_doc[0]["text"]

    p_form_tbl = lookup_evidence_passages(db_path, "Forma LIT001M001 i tabela CDC006")
    assert len(p_form_tbl) == 2
    assert "LIT001M001" in p_form_tbl[0]["text"]
    assert "ZAGLAVLJE DOKUMENTA" in p_form_tbl[1]["text"]

    p_err = lookup_evidence_passages(db_path, "Zasto javlja gresku APL:00123?")
    assert len(p_err) == 1
    assert "APL:00123" in p_err[0]["text"]
    assert "p_wx_lit001m001p1.insert_data" in p_err[0]["text"]


def test_grouped_citations_and_no_false_warning():
    from types import SimpleNamespace

    from apollo_rag.answers import answer_from_results, extract_citations

    assert extract_citations("Koristite [P1, P2, P5] i [P3; P4].") == {"1", "2", "3", "4", "5"}
    assert extract_citations("Tekst [nepoznat roditelj] i [P2].") == {"2"}
    assert extract_citations("Samo [P1] bez grupe.") == {"1"}

    fake_chat = SimpleNamespace(
        num_predict=256,
        num_ctx=4096,
        generate=lambda prompt, system: iter(
            [{"response": "Za prenos koristite I01 i LIN003D001 [P1, P2].", "done": True}]
        ),
    )
    results = [
        {
            "id": "c1",
            "kind": "manual",
            "path": "manual.txt",
            "line_start": 1,
            "line_end": 2,
            "text": "I01 prenos robe",
            "search_focus": ["prenos"],
        },
        {
            "id": "c2",
            "kind": "manual",
            "path": "manual.txt",
            "line_start": 10,
            "line_end": 12,
            "text": "LIN003D001 stanje zaliha",
            "search_focus": ["stanje"],
        },
    ]
    status = answer_from_results(
        "Prenos i stanje?",
        results,
        fake_chat,
        search_focuses=("prenos", "stanje"),
        routed=True,
    )
    assert status["warnings"] == []
