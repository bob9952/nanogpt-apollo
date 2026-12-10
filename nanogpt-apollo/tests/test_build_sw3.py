import importlib.util
import json
import sqlite3
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_sw3_pilot.py"
spec = importlib.util.spec_from_file_location("build_sw3_pilot", SCRIPT)
sw3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sw3)


def pipe(rows):
    headers = list(rows[0])
    lines = ["|" + "|".join(headers) + "|", "|" + "|".join("-" for _ in headers) + "|"]
    lines += ["|" + "|".join(row[h] for h in headers) + "|" for row in rows]
    return "\n".join(lines) + "\n"


def field(frm, ver, code1, code2, name, value, attrib="", lang="SER", y="1", x="1"):
    return {
        "frm": frm,
        "ver": ver,
        "code1": code1,
        "code2": code2,
        "field": name,
        "value": value,
        "attrib": attrib,
        "lang": lang,
        "y": y,
        "x": x,
    }


def fixture(tmp_path, slc001):
    meta = tmp_path / "meta"
    meta.mkdir()
    (meta / "scm004.txt").write_text(
        pipe([{"ver": "POSTACG", "ver_p": "FIX"}, {"ver": "FIX", "ver_p": "BASE"}, {"ver": "BASE", "ver_p": ""}])
    )
    (meta / "slc011.txt").write_text(
        pipe([{"menu": "M1", "menu_p": "", "ver": "BASE", "lang": "SER", "dsc": "MAGACIN"}])
    )
    (meta / "slc002.txt").write_text(
        pipe(
            [
                {
                    "menu": "X1",
                    "menu_p": "M1",
                    "ver": "FIX",
                    "frm": "LIN001M001",
                    "code1": "A",
                    "code2": "B",
                    "lang": "SER",
                    "dsc": "STAVKA",
                },
                {
                    "menu": "X2",
                    "menu_p": "M1",
                    "ver": "BASE",
                    "frm": "CDC006M004",
                    "code1": "TB",
                    "code2": "105",
                    "lang": "SER",
                    "dsc": "PRENOS",
                },
            ]
        )
    )
    (meta / "cdc012.txt").write_text(pipe([{"doc": "TBD", "docgrp": "TB", "docmode": "TBM"}]))
    (meta / "slc001-test.json").write_text(json.dumps(slc001))
    ddl = tmp_path / "ddl"
    (ddl / "p_wx_lin001m001pf1").mkdir(parents=True)
    (ddl / "p_wx_lin001m001pf1" / "when_new_form_instance.sql").write_text("create function x() ...\n")
    return meta, ddl


def layout_text(out, form):
    files = sorted((out / "source" / "forms" / form).glob("layout_*.md"))
    assert len(files) == 1
    return files[0].read_text(encoding="utf-8")


def test_child_version_overrides_parent_and_exact_codes_beat_wildcard(tmp_path):
    block = "wx_lin001m001p1"
    meta, ddl = fixture(
        tmp_path,
        [
            field(block, "BASE", "!", "!", "F1", "base default"),
            field(block, "POSTACG", "!", "!", "F1", "postacg default"),
            field(block, "BASE", "A", "B", "F2", "base exact"),
            field(block, "POSTACG", "!", "!", "F2", "postacg default"),
            field(block, "BASE", "A", "!", "F3", "code1 wildcard"),
            field(block, "BASE", "!", "!", "F3", "default"),
        ],
    )
    out = tmp_path / "out"
    sw3.build(meta, ddl, out, forms=["LIN001M001"], install_vers=["POSTACG"], langs=("SER",))
    text = layout_text(out, "lin001m001")
    assert '"postacg default"' in text and '"base default"' not in text  # nearest version wins
    assert '"base exact"' in text  # exact code step runs before default, across all versions
    assert '"code1 wildcard"' in text
    assert "MAGACIN (M1) -> **STAVKA**" in text
    assert "`p_wx_lin001m001pf1` (master" in (out / "source" / "forms" / "lin001m001" / "overview.md").read_text(
        encoding="utf-8"
    )


def test_partial_wildcards_can_be_disabled(tmp_path):
    block = "wx_lin001m001p1"
    meta, ddl = fixture(
        tmp_path,
        [
            field(block, "BASE", "A", "!", "F3", "code1 wildcard"),
            field(block, "BASE", "!", "!", "F3", "default"),
        ],
    )
    out = tmp_path / "out"
    sw3.build(meta, ddl, out, forms=["LIN001M001"], langs=("SER",), partial_wildcards=False)
    assert '"default"' in layout_text(out, "lin001m001")


def test_document_form_uses_cdc012_then_template_and_writes_lookup(tmp_path):
    block = "wx_cdc006m004p1"
    meta, ddl = fixture(
        tmp_path,
        [
            field(block, "BASE", "610", "1", "F1", "template"),
            field(block, "BASE", "TBD", "TBM", "F1", "doc subtype"),
            field(block, "BASE", "610", "1", "F2", "template only"),
            field(block, "BASE", "!", "!", "F3", "hidden", attrib="-"),
            field("wx_cdc006m004p1_f1", "BASE", "!", "!", "LOV", "lov row"),
        ],
    )
    out = tmp_path / "out"
    sw3.build(meta, ddl, out, langs=("SER",), sql_in_corpus=False)
    text = layout_text(out, "cdc006m004")
    assert '"doc subtype"' in text and '"template only"' in text and '"template"' not in text
    assert "Skrivena polja (`attrib='-'`): `F3`" in text
    assert not (out / "source" / "forms" / "cdc006m004p1_f1").exists()
    with sqlite3.connect(out / "sw3_lookup.sqlite") as conn:
        assert conn.execute("select count(*) from slc001").fetchone()[0] == 5
        assert conn.execute("select count(*) from slc002").fetchone()[0] == 2
        assert conn.execute("select count(*) from resolved_menus").fetchone()[0] >= 1


def test_menu_list_capped_in_markdown_but_full_in_sqlite(tmp_path):
    block = "wx_lin001m001p1"
    meta, ddl = fixture(tmp_path, [field(block, "BASE", "!", "!", "F1", "polje")])
    extra_menus = [
        {
            "menu": f"M{i}",
            "menu_p": "M1",
            "ver": "BASE",
            "frm": "LIN001M001",
            "code1": "!",
            "code2": "!",
            "lang": "SER",
            "dsc": f"OPCIJA {i}",
        }
        for i in range(15)
    ]
    (meta / "slc002.txt").write_text(pipe(extra_menus))
    out = tmp_path / "out"
    sw3.build(meta, ddl, out, forms=["LIN001M001"], langs=("SER",), max_menus=5)
    text = layout_text(out, "lin001m001")
    assert "i još 10 meni stavki u `sw3_lookup.sqlite`" in text
    with sqlite3.connect(out / "sw3_lookup.sqlite") as conn:
        assert conn.execute("select count(*) from resolved_menus").fetchone()[0] == 15
