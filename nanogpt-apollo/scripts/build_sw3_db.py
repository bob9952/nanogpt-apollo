"""Build a unified, FTS5-searchable SQLite knowledge database for Apollo G5 (SW3).

Combines:
  - D:\\ddl_exports\\sw3_07122026\\p_wx_*        (G5 form master & block PL/pgSQL packages)
  - D:\\ddl_exports\\sw3_07122026\\<core/libs>   (fin, func_and_proc, fs_lib2, wx_lib*, json_apollo, mess, salary, ...)
  - D:\\ddl_exports\\sw3_07122026\\cpa, sab, s3  (tables, columns, PKs, indexes, views)
  - docs/slc001-data/                           (slc001_sw3, slc002, slc003, slc004, slc005, slc009, slc010, slc011,
                                                 scm004, lov001..003, cdc001, cdc002, cdc012, cdc013)

Outputs:
  - data/private/sw3-forms-v2/sw3_lookup.sqlite  (structured tables + FTS5 diacritic-insensitive index)
  - data/private/sw3-forms-v2/sw3_db_manifest.json

Usage:
  python scripts/build_sw3_db.py --overwrite
  python scripts/build_sw3_db.py --ddl-dir D:\\ddl_exports\\sw3_07122026 --metadata-dir docs/slc001-data --output data/private/sw3-forms-v2/sw3_lookup.sqlite --overwrite
"""

import argparse
import json
import re
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_sw3_pilot import (  # noqa: E402
    breadcrumb,
    code,
    load_json_rows,
    menu_variants,
    parse_pipe_table,
)

PWX_SCHEMA_RE = re.compile(r"^p_wx_([a-z]{3}\d{3}([a-z])\d{3})(pf?\d+[a-z]*)$")
WX_BLOCK_RE = re.compile(r"^wx_([a-z]{3}\d{3}[a-z]\d{3})(pf?\d+[a-z]*)$")
FORM_TYPE_LABELS = {
    "m": "Održavanje / unos (Maintenance)",
    "d": "Pregled / prikaz (Display)",
    "f": "Funkcija / obrada (Function)",
    "r": "Izveštaj (Report)",
    "p": "Procedura / parametri",
}
CRUD_NAMES = frozenset({"load_data", "insert_data", "update_data", "delete_data", "on_new_row", "copy_row"})
TABLE_SCHEMAS_DEFAULT = ("sab", "cpa", "s3")
SKIP_FUNC_SCHEMAS = frozenset(
    {
        "cpa",
        "sab",
        "s",
        "s3",
        "s4",
        "s9",
        "pg_catalog",
        "liquibase",
        "test",
        "web_service_test",
        "cron",
        "oracle",
        "utl_file",
        "dbms_alert",
        "dbms_assert",
        "dbms_output",
        "dbms_pipe",
        "dbms_random",
        "dbms_utility",
    }
)
CORE_SCHEMAS = frozenset(
    {
        "fin",
        "base_fin",
        "tekomining_fin",
        "func_and_proc",
        "base_func_and_proc",
        "fs_lib2",
        "fs_lib3",
        "wx_lib1",
        "wx_lib2",
        "wx_lib3",
        "wx_lib4",
        "wx_lib5",
        "json_apollo",
        "base_json_apollo",
        "json_util",
        "mess",
        "glb",
        "util",
        "util1",
        "lpk",
    }
)
BACKUP_OBJECT_RE = re.compile(
    r"^(?:brisati_|temp\d*$|test_|plan_table$|aaa$)|"
    r"(?:_backup(?:_\d+)?|_za_imp|_old(?:_\d+)?|_tmp(?:_\d+)?|_\d{6,8}(?:_[a-z0-9_]+)?)$",
    re.I,
)
TABLE_REF_RE = re.compile(
    r"\b(?:from|into|update|join)\s+(?:(?:s3|cpa|sab)\.)?([a-z]{2,5}\d{3}[a-z0-9_]*)\b",
    re.I,
)
CALL_REF_RE = re.compile(r"\b([a-z][a-z0-9_]{1,40})\.([a-z][a-z0-9_]{1,60})\s*\(", re.I)
MESS_CALL_RE = re.compile(
    r"mess\.(?:txt|get_no_code_txt|withoutmessagecodetxt)\s*\(\s*'([^']+)'\s*,\s*'([^']+)'\s*\)",
    re.I,
)
RAISE_EXC_RE = re.compile(r"\braise\s+exception\s+'([^']{3,200})'", re.I)
CREATE_TABLE_RE = re.compile(r"\bcreate\s+(?:unlogged\s+)?table\s+(?:[a-z0-9_]+\.)?([a-z0-9_]+)\s*\(", re.I)
CREATE_VIEW_RE = re.compile(
    r"\bcreate\s+(?:or\s+replace\s+)?(?:materialized\s+)?view\s+(?:[a-z0-9_]+\.)?([a-z0-9_]+)\b", re.I
)
COL_COMMENT_RE = re.compile(
    r"comment\s+on\s+column\s+(?:[a-z0-9_]+\.)?[a-z0-9_]+\.([a-z0-9_]+)\s+is\s+'((?:[^']|'')*)'",
    re.I,
)
PK_TABLE_RE = re.compile(r"\bprimary\s+key\s*\(([^)]+)\)", re.I)
INDEX_RE = re.compile(r"\bcreate\s+(?:unique\s+)?index\b", re.I)
SQL_CALL_IGNORE = frozenset(
    {
        "pg_catalog",
        "s3",
        "cpa",
        "sab",
        "new",
        "old",
        "record",
        "to_char",
        "to_date",
        "to_number",
    }
)


# ---------- file loading helpers ----------


def find_optional(metadata_dir: Path, patterns: tuple[str, ...]) -> Path | None:
    for pattern in patterns:
        matches = sorted(metadata_dir.glob(pattern))
        for path in matches:
            if path.is_file():
                return path
    return None


def load_any_rows(path: Path | None) -> list[dict[str, str]]:
    if not path or not path.is_file():
        return []
    if path.suffix.lower() == ".json":
        return load_json_rows(path)
    return parse_pipe_table(path)


def iter_pipe_rows(path: Path):
    """Stream pipe-delimited DataGrip exports without holding all raw lines in memory."""
    with path.open("r", encoding="utf-8-sig", errors="replace") as stream:
        headers: list[str] | None = None
        seen_sep = False
        for line in stream:
            if not line.startswith("|"):
                continue
            if headers is None:
                raw_names = [cell.strip() for cell in line.split("|")[1:-1]]
                seen: dict[str, int] = {}
                headers = []
                for name in raw_names:
                    seen[name] = seen.get(name, 0) + 1
                    headers.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
                continue
            if not seen_sep:
                seen_sep = True
                continue
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            if len(cells) == len(headers):
                yield dict(zip(headers, cells, strict=False))


def strip_sql_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    sql = re.sub(r"--[^\n]*", "", sql)
    return sql


def is_backup_object(name: str) -> bool:
    return bool(BACKUP_OBJECT_RE.search(name.lower()))


# ---------- DDL parsers ----------


def _split_top_level_commas(body: str) -> list[str]:
    parts, buf, depth, in_quote = [], [], 0, False
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "'":
            in_quote = not in_quote
            buf.append(ch)
        elif not in_quote:
            if ch == "(":
                depth += 1
                buf.append(ch)
            elif ch == ")":
                depth = max(0, depth - 1)
                buf.append(ch)
            elif ch == "," and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _extract_paren_block(text: str, open_pos: int) -> str:
    depth, in_quote = 0, False
    for i in range(open_pos, len(text)):
        ch = text[i]
        if ch == "'":
            in_quote = not in_quote
        elif not in_quote:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return text[open_pos + 1 : i]
    return ""


def parse_table_or_view_ddl(sql: str) -> dict | None:
    cleaned = strip_sql_comments(sql)
    tmatch = CREATE_TABLE_RE.search(cleaned)
    if tmatch:
        table_name = tmatch.group(1).upper()
        body = _extract_paren_block(cleaned, tmatch.end() - 1)
        items = _split_top_level_commas(body)
        columns = []
        pk_cols: list[str] = []
        for item in items:
            if not item:
                continue
            low = item.lower()
            if low.startswith(("constraint ", "primary key", "unique ", "foreign key", "check ")):
                pk_m = PK_TABLE_RE.search(item)
                if pk_m:
                    pk_cols.extend(c.strip().strip('"').upper() for c in pk_m.group(1).split(",") if c.strip())
                continue
            col_m = re.match(r'^"?([a-zA-Z0-9_]+)"?\s+([a-zA-Z0-9_ ]+(?:\([^)]*\))?)(.*)$', item, re.S)
            if not col_m:
                continue
            col_name = col_m.group(1).upper()
            raw_type = " ".join(col_m.group(2).split())
            rest = " ".join(col_m.group(3).split())
            # Separate type from trailing constraints (not null / default / primary key)
            type_split = re.split(
                r"\b(?:not\s+null|null|default|primary\s+key|constraint|check|references)\b",
                raw_type,
                maxsplit=1,
                flags=re.I,
            )
            data_type = type_split[0].strip()
            tail = (raw_type[len(data_type) :] + " " + rest).strip()
            nullable = 0 if re.search(r"\bnot\s+null\b", tail, re.I) else 1
            is_pk = 1 if re.search(r"\bprimary\s+key\b", tail, re.I) else 0
            if is_pk and col_name not in pk_cols:
                pk_cols.append(col_name)
            def_m = re.search(r"\bdefault\s+([^,\s]+(?:\([^)]*\))?)", tail, re.I)
            default_val = def_m.group(1).strip() if def_m else ""
            columns.append(
                {
                    "column_name": col_name,
                    "data_type": data_type,
                    "nullable": nullable,
                    "default_val": default_val,
                    "is_pk": is_pk,
                    "ddl_comment": "",
                }
            )
        pk_set = set(pk_cols)
        for col in columns:
            if col["column_name"] in pk_set:
                col["is_pk"] = 1
        comments = {m.group(1).upper(): m.group(2).replace("''", "'").strip() for m in COL_COMMENT_RE.finditer(sql)}
        for col in columns:
            col["ddl_comment"] = comments.get(col["column_name"], "")
        return {
            "name": table_name,
            "object_type": "table",
            "pk_cols": ", ".join(dict.fromkeys(pk_cols)),
            "index_count": len(INDEX_RE.findall(cleaned)),
            "columns": columns,
            "ddl": sql,
        }

    vmatch = CREATE_VIEW_RE.search(cleaned)
    if vmatch:
        return {
            "name": vmatch.group(1).upper(),
            "object_type": "view",
            "pk_cols": "",
            "index_count": 0,
            "columns": [],
            "ddl": sql,
        }
    return None


def classify_function(schema_kind: str, fn_name: str) -> str:
    if schema_kind == "form_master" and fn_name == "when_new_form_instance":
        return "init"
    if schema_kind in ("core", "integration"):
        return "business"
    if fn_name in CRUD_NAMES:
        return "crud"
    if fn_name.startswith("button_") or "button_pressed" in fn_name:
        return "button"
    if (
        fn_name.endswith(
            ("_post_change", "_when_validate_item", "_when_validate", "_when_checkbox_changed", "_when_cb_changed")
        )
        or fn_name.startswith("combo_")
        or fn_name == "post_change"
    ):
        return "validation"
    return "trigger"


def analyze_function_sql(schema: str, fn_name: str, sql: str) -> dict:
    cleaned = strip_sql_comments(sql)
    tables = sorted(
        {
            m.group(1).upper()
            for m in TABLE_REF_RE.finditer(cleaned)
            if not m.group(1).lower().startswith(("gt_", "gt1_", "dsi_", "wx_"))
        }
    )
    calls = sorted(
        {
            (m.group(1).lower(), m.group(2).lower())
            for m in CALL_REF_RE.finditer(cleaned)
            if m.group(1).lower() not in SQL_CALL_IGNORE
            and not (m.group(1).lower() == schema.lower() and m.group(2).lower() == fn_name.lower())
        }
    )
    messages = []
    seen_msg = set()
    for m in MESS_CALL_RE.finditer(cleaned):
        key = (m.group(1).upper(), m.group(2).upper())
        if key not in seen_msg:
            seen_msg.add(key)
            messages.append((key[0], key[1], m.group(0)))
    for m in RAISE_EXC_RE.finditer(cleaned):
        raw = m.group(1).strip()
        if ("RAISE", raw) not in seen_msg:
            seen_msg.add(("RAISE", raw))
            messages.append(("RAISE", "", raw))
    return {"tables": tables, "calls": calls, "messages": messages}


# ---------- dictionary & LOV helpers ----------


def pick_best_lang_map(rows: list[dict[str, str]], key_fields: tuple[str, ...], val_field: str = "dsc") -> dict:
    """Return {key: {'SER': val, 'EN': val}} preferring non-empty descriptions and newer versions over BASE."""
    result: dict[tuple[str, ...], dict[str, str]] = {}
    ver_rank: dict[tuple[tuple[str, ...], str], int] = {}
    for row in rows:
        lang = (row.get("lang") or "").upper()
        if lang not in {"SER", "EN"}:
            continue
        val = (row.get(val_field) or "").strip()
        if not val:
            continue
        key = tuple((row.get(k) or "").strip().upper() for k in key_fields)
        if not all(key):
            continue
        ver = (row.get("ver") or "").upper()
        rank = 0 if ver not in ("", "BASE") else 1
        bucket = result.setdefault(key, {"SER": "", "EN": ""})
        if not bucket[lang] or rank < ver_rank.get((key, lang), 9):
            bucket[lang] = val
            ver_rank[(key, lang)] = rank
    return result


def build_lov_records(lov1_rows: list[dict], lov2_rows: list[dict], lov3_rows: list[dict]) -> list[dict]:
    queries = {r.get("queryid", "").strip(): (r.get("querytext") or "").strip() for r in lov1_rows if r.get("queryid")}
    cols_by_lov: dict[tuple[str, str, str], list[dict]] = {}
    for r in lov2_rows:
        key = (r.get("lovid", "").strip(), code(r.get("code1")), code(r.get("code2")))
        if key[0]:
            cols_by_lov.setdefault(key, []).append(
                {
                    "columnid": r.get("columnid", ""),
                    "retfield": r.get("retfield", ""),
                    "sequ": r.get("sequ", ""),
                    "validatefield": r.get("validatefield", ""),
                }
            )
    binds_by_lov: dict[tuple[str, str, str], list[dict]] = {}
    qid_by_lov: dict[tuple[str, str, str], str] = {}
    for r in lov3_rows:
        key = (r.get("lovid", "").strip(), code(r.get("code1")), code(r.get("code2")))
        if key[0]:
            if r.get("queryid"):
                qid_by_lov[key] = r.get("queryid", "").strip()
            binds_by_lov.setdefault(key, []).append(
                {
                    "bindname": r.get("bindname", ""),
                    "type": r.get("type", ""),
                    "bindvalue": r.get("bindvalue", ""),
                }
            )

    all_keys = sorted(set(cols_by_lov) | set(binds_by_lov))
    records = []
    for key in all_keys:
        lovid, c1, c2 = key
        qid = qid_by_lov.get(key, "")
        qtext = queries.get(qid, "")
        tables = sorted({m.group(1).upper() for m in TABLE_REF_RE.finditer(qtext)}) if qtext else []
        cols = sorted(cols_by_lov.get(key, []), key=lambda x: str(x.get("sequ") or "999"))
        binds = binds_by_lov.get(key, [])
        records.append(
            {
                "lovid": lovid,
                "queryid": qid,
                "code1": c1,
                "code2": c2,
                "querytext": qtext,
                "columns_json": json.dumps(cols, ensure_ascii=False),
                "binds_json": json.dumps(binds, ensure_ascii=False),
                "tables_used": ", ".join(tables),
            }
        )
    return records


# ---------- schema creation & main build ----------


SCHEMA_SQL = """
CREATE TABLE db_meta (key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE forms (
    form TEXT PRIMARY KEY,
    module TEXT,
    form_type TEXT,
    title_ser TEXT,
    title_en TEXT,
    webix_type TEXT,
    master_schemas TEXT,
    block_schemas TEXT,
    tables_used TEXT,
    function_count INTEGER,
    menu_count INTEGER
);

CREATE TABLE resolved_menus (
    form TEXT,
    menu TEXT,
    ver TEXT,
    lang TEXT,
    code1 TEXT,
    code2 TEXT,
    title TEXT,
    path TEXT,
    roles TEXT
);

CREATE TABLE menu_roles (
    role TEXT,
    menu TEXT,
    menu_p TEXT,
    ver TEXT
);

CREATE TABLE slc001 (
    form TEXT,
    frm TEXT,
    field TEXT,
    value TEXT,
    ttip TEXT,
    hint TEXT,
    item_type TEXT,
    datatype TEXT,
    lov TEXT,
    lov1 TEXT,
    attrib TEXT,
    ver TEXT,
    code1 TEXT,
    code2 TEXT,
    lang TEXT,
    x TEXT,
    y TEXT
);

CREATE TABLE lovs (
    lovid TEXT,
    queryid TEXT,
    code1 TEXT,
    code2 TEXT,
    querytext TEXT,
    columns_json TEXT,
    binds_json TEXT,
    tables_used TEXT
);

CREATE TABLE db_tables (
    name TEXT PRIMARY KEY,
    object_type TEXT,
    scopes TEXT,
    dsc_ser TEXT,
    dsc_en TEXT,
    pk_cols TEXT,
    index_count INTEGER,
    column_count INTEGER,
    ddl TEXT
);

CREATE TABLE db_columns (
    table_name TEXT,
    column_name TEXT,
    data_type TEXT,
    nullable INTEGER,
    default_val TEXT,
    is_pk INTEGER,
    dsc_ser TEXT,
    dsc_en TEXT,
    ddl_comment TEXT
);

CREATE TABLE functions (
    form TEXT,
    schema TEXT,
    schema_kind TEXT,
    name TEXT,
    category TEXT,
    path TEXT,
    tables_used TEXT,
    calls TEXT,
    message_codes TEXT,
    sql TEXT
);

CREATE TABLE messages (
    tp TEXT,
    mess TEXT,
    dsc TEXT,
    lang TEXT,
    ver TEXT
);

CREATE TABLE function_messages (
    form TEXT,
    schema TEXT,
    function_name TEXT,
    tp TEXT,
    mess TEXT,
    resolved_dsc TEXT,
    raw_expr TEXT
);

CREATE TABLE call_edges (
    caller_schema TEXT,
    caller_fn TEXT,
    callee_schema TEXT,
    callee_fn TEXT
);

CREATE TABLE doc_types (
    doc TEXT PRIMARY KEY,
    dsc TEXT,
    note TEXT,
    doctyp TEXT,
    fjrn TEXT,
    stat1 TEXT,
    stat2 TEXT,
    stat3 TEXT
);

CREATE TABLE doc_modes (
    doc TEXT,
    docmode TEXT,
    dsc TEXT,
    genproc TEXT,
    doc_c TEXT,
    docmode_c TEXT,
    stat1 TEXT,
    stat2 TEXT,
    stat3 TEXT,
    stat4 TEXT,
    stat5 TEXT,
    note TEXT
);

CREATE TABLE processes (
    docmode TEXT PRIMARY KEY,
    dsc TEXT
);

CREATE TABLE cdc012 (
    docgrp TEXT,
    doc TEXT,
    docmode TEXT
);

CREATE TABLE fdc002_rules (
    doc TEXT,
    docmode TEXT,
    dtpattern TEXT,
    posfin INTEGER,
    side TEXT,
    lacc TEXT,
    stif TEXT,
    stambase TEXT,
    stamcurr TEXT,
    sgnitem TEXT,
    note TEXT
);

CREATE VIRTUAL TABLE sw3_fts USING fts5(
    entity_type UNINDEXED,
    entity_id UNINDEXED,
    form UNINDEXED,
    title,
    body,
    tokenize='unicode61 remove_diacritics 2'
);
"""

INDEXES_SQL = """
CREATE INDEX idx_menus_form ON resolved_menus(form);
CREATE INDEX idx_menus_menu ON resolved_menus(menu);
CREATE INDEX idx_roles_menu ON menu_roles(menu);
CREATE INDEX idx_slc001_form ON slc001(form);
CREATE INDEX idx_slc001_frm ON slc001(frm);
CREATE INDEX idx_slc001_field ON slc001(field);
CREATE INDEX idx_slc001_lov1 ON slc001(lov1);
CREATE INDEX idx_lovs_lovid ON lovs(lovid);
CREATE INDEX idx_cols_table ON db_columns(table_name);
CREATE INDEX idx_cols_col ON db_columns(column_name);
CREATE INDEX idx_funcs_form ON functions(form);
CREATE INDEX idx_funcs_schema ON functions(schema);
CREATE INDEX idx_funcs_name ON functions(name);
CREATE INDEX idx_msgs_code ON messages(tp, mess);
CREATE INDEX idx_fnmsgs_form ON function_messages(form);
CREATE INDEX idx_fnmsgs_mess ON function_messages(mess);
CREATE INDEX idx_calls_caller ON call_edges(caller_schema, caller_fn);
CREATE INDEX idx_calls_callee ON call_edges(callee_schema, callee_fn);
CREATE INDEX idx_docmodes_doc ON doc_modes(doc);
CREATE INDEX idx_fdc002_doc ON fdc002_rules(doc, docmode, dtpattern);
"""


def load_fdc002_rows(metadata_dir: Path) -> list[tuple]:
    path = find_optional(metadata_dir, ("fdc002*.json", "fdc002*.txt"))
    raw_rows = load_any_rows(path)
    out = []
    for r in raw_rows:
        doc = (r.get("doc") or "").strip().upper()
        if not doc:
            continue
        try:
            posfin = int(r.get("posfin") or 0)
        except (TypeError, ValueError):
            posfin = 0
        note = (r.get("noteamcurr") or r.get("notestif") or r.get("noteambase") or "").strip()
        out.append(
            (
                doc,
                (r.get("docmode") or "").strip().upper(),
                (r.get("dtpattern") or "").strip()[:10],
                posfin,
                (r.get("side") or "").strip().upper(),
                (r.get("lacc") or "").strip(),
                (r.get("stif") or "").strip(),
                (r.get("stambase") or "").strip(),
                (r.get("stamcurr") or "").strip(),
                (r.get("sgnitem") or "").strip().upper(),
                note,
            )
        )
    return out


def update_fdc002_in_existing_db(output_db: Path, metadata_dir: Path) -> int:
    """Incrementally populate or refresh `fdc002_rules` in an existing sw3_lookup.sqlite."""
    if not output_db.is_file():
        raise FileNotFoundError(f"Lookup DB not found: {output_db}")
    fdc002_tuples = load_fdc002_rows(metadata_dir)
    conn = sqlite3.connect(output_db)
    try:
        conn.execute("DROP TABLE IF EXISTS fdc002_rules")
        conn.execute(
            """
            CREATE TABLE fdc002_rules (
                doc TEXT,
                docmode TEXT,
                dtpattern TEXT,
                posfin INTEGER,
                side TEXT,
                lacc TEXT,
                stif TEXT,
                stambase TEXT,
                stamcurr TEXT,
                sgnitem TEXT,
                note TEXT
            )
            """
        )
        conn.executemany("INSERT INTO fdc002_rules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", fdc002_tuples)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_fdc002_doc ON fdc002_rules(doc, docmode, dtpattern)")
        conn.execute("INSERT OR REPLACE INTO db_meta VALUES ('fdc002_rules', ?)", (json.dumps(len(fdc002_tuples)),))
        conn.commit()
    finally:
        conn.close()
    return len(fdc002_tuples)


def build_db(
    ddl_dir: Path,
    metadata_dir: Path,
    output_db: Path,
    *,
    ver: str = "TEKO",
    table_schemas: tuple[str, ...] = TABLE_SCHEMAS_DEFAULT,
    snapshot_id: str = "sw3_07122026",
    overwrite: bool = False,
) -> dict:
    if output_db.exists():
        if not overwrite:
            raise ValueError(f"Output DB exists: {output_db} (pass --overwrite)")
        output_db.unlink()
    output_db.parent.mkdir(parents=True, exist_ok=True)

    # 1. Load metadata tables
    scm004_rows = load_any_rows(find_optional(metadata_dir, ("scm004.txt", "scm004.json")))
    slc011_rows = load_any_rows(find_optional(metadata_dir, ("slc011.txt", "slc011-data.txt", "slc011.json")))
    slc002_rows = load_any_rows(find_optional(metadata_dir, ("slc002.txt", "slc002.json", "slc002-cdc006data.txt")))
    slc003_rows = load_any_rows(find_optional(metadata_dir, ("slc003_menus.txt", "slc003*.json", "slc003*.txt")))
    slc004_rows = load_any_rows(find_optional(metadata_dir, ("slc004*.json", "slc004*.txt")))
    slc005_rows = load_any_rows(find_optional(metadata_dir, ("slc005*.json", "slc005*.txt")))
    slc009_rows = load_any_rows(find_optional(metadata_dir, ("slc009*.json", "slc009*.txt")))
    slc010_rows = load_any_rows(find_optional(metadata_dir, ("slc010*.json", "slc010*.txt")))
    lov001_rows = load_any_rows(find_optional(metadata_dir, ("lov001*.json", "lov001*.txt")))
    lov002_rows = load_any_rows(find_optional(metadata_dir, ("lov002*.json", "lov002*.txt")))
    lov003_rows = load_any_rows(find_optional(metadata_dir, ("lov003*.json", "lov003*.txt")))
    cdc001_rows = load_any_rows(find_optional(metadata_dir, ("cdc001*.json", "cdc001*.txt")))
    cdc002_rows = load_any_rows(find_optional(metadata_dir, ("cdc002*.json", "cdc002*.txt")))
    cdc013_rows = load_any_rows(find_optional(metadata_dir, ("cdc013*.json", "cdc013*.txt")))
    cdc012_rows = load_any_rows(find_optional(metadata_dir, ("cdc012*.txt", "cdc012*.json")))

    parents = {r["ver"]: r.get("ver_p", "") for r in scm004_rows if r.get("ver")}
    folders = {
        (r["menu"], r["ver"], r["lang"]): (r.get("dsc", ""), r.get("menu_p", "")) for r in slc011_rows if r.get("menu")
    }
    table_dict = pick_best_lang_map(slc009_rows, ("tbl",))
    col_dict = pick_best_lang_map(slc010_rows, ("tbl", "field"))
    msg_dict = pick_best_lang_map(slc004_rows, ("tp", "mess"))
    form_catalog = pick_best_lang_map(slc005_rows, ("frm",))
    form_webix = {
        r["frm"].strip().upper(): r.get("webix_type", "").strip()
        for r in slc005_rows
        if r.get("frm") and r.get("webix_type")
    }

    roles_by_menu: dict[str, set[str]] = {}
    for r in slc003_rows:
        if r.get("menu") and r.get("role"):
            roles_by_menu.setdefault(r["menu"].strip(), set()).add(r["role"].strip())

    # 2. Scan DDL: tables/views from company + system schemas
    parsed_tables: dict[str, dict] = {}
    if ddl_dir.is_dir():
        for schema_name in table_schemas:
            sdir = ddl_dir / schema_name
            if not sdir.is_dir():
                continue
            for sql_file in sorted(sdir.glob("*.sql")):
                if is_backup_object(sql_file.stem):
                    continue
                sql_text = sql_file.read_text(encoding="utf-8", errors="replace")
                parsed = parse_table_or_view_ddl(sql_text)
                if not parsed:
                    continue
                tname = parsed["name"]
                if tname not in parsed_tables:
                    parsed["scopes"] = [schema_name]
                    parsed_tables[tname] = parsed
                else:
                    if schema_name not in parsed_tables[tname]["scopes"]:
                        parsed_tables[tname]["scopes"].append(schema_name)

    # 3. Scan DDL: PL/pgSQL functions across p_wx_* + core/integration schemas
    fn_rows = []
    fn_msg_rows = []
    call_edge_rows = []
    form_masters: dict[str, list[str]] = {}
    form_blocks: dict[str, list[str]] = {}
    form_tables: dict[str, set[str]] = {}
    form_fn_counts: dict[str, int] = {}

    if ddl_dir.is_dir():
        for sdir in sorted((p for p in ddl_dir.iterdir() if p.is_dir()), key=lambda p: p.name.lower()):
            sname = sdir.name.lower()
            if sname in SKIP_FUNC_SCHEMAS:
                continue
            pwx = PWX_SCHEMA_RE.match(sname)
            if pwx:
                form_code = pwx.group(1).upper()
                suffix = pwx.group(3).lower()
                schema_kind = "form_master" if suffix.startswith("pf") else "form_block"
                if schema_kind == "form_master":
                    form_masters.setdefault(form_code, []).append(sname)
                else:
                    form_blocks.setdefault(form_code, []).append(sname)
            else:
                form_code = ""
                schema_kind = "core" if sname in CORE_SCHEMAS else "integration"

            for sql_file in sorted(sdir.glob("*.sql")):
                if sql_file.stem.lower() == sname:
                    continue
                sql_text = sql_file.read_text(encoding="utf-8", errors="replace")
                if "create" not in sql_text[:400].lower() or (
                    "function" not in sql_text[:400].lower() and "procedure" not in sql_text[:400].lower()
                ):
                    continue
                fn_name = sql_file.stem
                analysis = analyze_function_sql(sname, fn_name, sql_text)
                category = classify_function(schema_kind, fn_name)
                msg_codes = []
                for tp, mess, raw_expr in analysis["messages"]:
                    resolved = ""
                    if tp != "RAISE":
                        entry = msg_dict.get((tp, mess), {})
                        resolved = entry.get("SER") or entry.get("EN") or ""
                        msg_codes.append(f"{tp}:{mess}")
                    else:
                        resolved = raw_expr
                    fn_msg_rows.append((form_code, sname, fn_name, tp, mess, resolved, raw_expr))
                for callee_schema, callee_fn in analysis["calls"]:
                    call_edge_rows.append((sname, fn_name, callee_schema, callee_fn))
                if form_code:
                    form_tables.setdefault(form_code, set()).update(analysis["tables"])
                    form_fn_counts[form_code] = form_fn_counts.get(form_code, 0) + 1
                fn_rows.append(
                    (
                        form_code,
                        sname,
                        schema_kind,
                        fn_name,
                        category,
                        f"{sname}/{sql_file.name}",
                        ", ".join(analysis["tables"]),
                        ", ".join(f"{cs}.{cf}" for cs, cf in analysis["calls"][:40]),
                        ", ".join(msg_codes),
                        sql_text,
                    )
                )

    # 4. Write SQLite DB
    conn = sqlite3.connect(output_db)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA synchronous = OFF")
    conn.executescript(SCHEMA_SQL)

    # Messages (slc004)
    conn.executemany(
        "INSERT INTO messages VALUES (?, ?, ?, ?, ?)",
        [
            (
                r.get("tp", "").strip().upper(),
                r.get("mess", "").strip().upper(),
                r.get("dsc", "").strip(),
                r.get("lang", "").strip().upper(),
                r.get("ver", "").strip().upper(),
            )
            for r in slc004_rows
            if r.get("mess")
        ],
    )

    # Menu roles (slc003)
    conn.executemany(
        "INSERT INTO menu_roles VALUES (?, ?, ?, ?)",
        [
            (r.get("role", ""), r.get("menu", ""), r.get("menu_p", ""), r.get("ver", ""))
            for r in slc003_rows
            if r.get("menu")
        ],
    )

    # Resolved menus (slc002 + slc011 + scm004 + slc003 roles)
    all_forms = set(form_masters) | set(form_blocks) | {r.get("frm", "").upper() for r in slc002_rows if r.get("frm")}
    variants = menu_variants(slc002_rows, all_forms, (ver,) if ver else (), parents)
    menu_rows_out = []
    menu_count_by_form: dict[str, int] = {}
    menu_titles_by_form: dict[str, list[str]] = {}
    seen_menu_keys = set()
    for _, chain, row in variants:
        frm = row.get("frm", "").upper()
        lang = row.get("lang", "")
        if lang and lang not in {"SER", "EN"}:
            continue
        menu_id = row.get("menu", "")
        c1, c2 = code(row.get("code1")), code(row.get("code2"))
        key = (frm, menu_id, row.get("ver", ""), lang, c1, c2)
        if key in seen_menu_keys:
            continue
        seen_menu_keys.add(key)
        title = row.get("dsc_2") or row.get("dsc") or ""
        path = breadcrumb(row.get("menu_p", ""), chain, lang or "SER", folders) or "-"
        roles = ", ".join(sorted(roles_by_menu.get(menu_id, ())))
        menu_rows_out.append((frm, menu_id, row.get("ver", ""), lang, c1, c2, title, path, roles))
        menu_count_by_form[frm] = menu_count_by_form.get(frm, 0) + 1
        if title:
            menu_titles_by_form.setdefault(frm, []).append(title)
    conn.executemany("INSERT INTO resolved_menus VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", menu_rows_out)

    # SLC001 (prefer full slc001_sw3.txt streaming; fallback to slc001*.json)
    slc001_txt = metadata_dir / "slc001_sw3.txt"
    slc001_count = 0
    slc001_fts_seen: dict[tuple[str, str], dict] = {}
    batch = []

    def _handle_slc001_row(r: dict[str, str]):
        nonlocal slc001_count
        if r.get("attrib") == "-":
            return
        lang = (r.get("lang") or "").upper()
        if lang and lang not in {"SER", "EN"}:
            return
        frm = (r.get("frm") or "").strip().lower()
        fld = (r.get("field") or "").strip()
        if not frm or not fld:
            return
        m = WX_BLOCK_RE.match(frm)
        form_code = m.group(1).upper() if m else frm.upper()
        batch.append(
            (
                form_code,
                frm,
                fld,
                r.get("value", ""),
                r.get("ttip", ""),
                r.get("hint", ""),
                r.get("item_type", ""),
                r.get("datatype", ""),
                r.get("lov", ""),
                r.get("lov1", ""),
                r.get("attrib", ""),
                r.get("ver", ""),
                code(r.get("code1")),
                code(r.get("code2")),
                lang,
                r.get("x", ""),
                r.get("y", ""),
            )
        )
        slc001_count += 1
        fkey = (frm, fld)
        prev = slc001_fts_seen.get(fkey)
        if prev is None or (prev["lang"] != "SER" and lang == "SER"):
            slc001_fts_seen[fkey] = {
                "form": form_code,
                "lang": lang,
                "value": r.get("value", ""),
                "ttip": r.get("ttip", ""),
                "hint": r.get("hint", ""),
                "lov1": r.get("lov1", ""),
            }
        if len(batch) >= 5000:
            conn.executemany(
                "INSERT INTO slc001 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                batch,
            )
            batch.clear()

    if slc001_txt.is_file():
        for row in iter_pipe_rows(slc001_txt):
            _handle_slc001_row(row)
    else:
        for path in sorted(metadata_dir.glob("slc001*.json")):
            for row in load_json_rows(path):
                _handle_slc001_row(row)
    if batch:
        conn.executemany("INSERT INTO slc001 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", batch)
        batch.clear()

    # LOVs
    lov_records = build_lov_records(lov001_rows, lov002_rows, lov003_rows)
    conn.executemany(
        "INSERT INTO lovs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                r["lovid"],
                r["queryid"],
                r["code1"],
                r["code2"],
                r["querytext"],
                r["columns_json"],
                r["binds_json"],
                r["tables_used"],
            )
            for r in lov_records
        ],
    )

    # DB tables & columns (enriched with slc009 / slc010)
    tbl_rows_out = []
    col_rows_out = []
    for tname, info in sorted(parsed_tables.items()):
        tdict = table_dict.get((tname,), {"SER": "", "EN": ""})
        cols = info["columns"]
        tbl_rows_out.append(
            (
                tname,
                info["object_type"],
                ",".join(info["scopes"]),
                tdict["SER"],
                tdict["EN"],
                info["pk_cols"],
                info["index_count"],
                len(cols),
                info["ddl"],
            )
        )
        for col in cols:
            cdict = col_dict.get((tname, col["column_name"]), {"SER": "", "EN": ""})
            col_rows_out.append(
                (
                    tname,
                    col["column_name"],
                    col["data_type"],
                    col["nullable"],
                    col["default_val"],
                    col["is_pk"],
                    cdict["SER"],
                    cdict["EN"],
                    col["ddl_comment"],
                )
            )
    conn.executemany("INSERT INTO db_tables VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", tbl_rows_out)
    conn.executemany("INSERT INTO db_columns VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", col_rows_out)

    # Functions, function_messages, call_edges
    conn.executemany("INSERT INTO functions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", fn_rows)
    conn.executemany("INSERT INTO function_messages VALUES (?, ?, ?, ?, ?, ?, ?)", fn_msg_rows)
    conn.executemany("INSERT INTO call_edges VALUES (?, ?, ?, ?)", call_edge_rows)

    # Document configuration (cdc001, cdc002, cdc013, cdc012)
    conn.executemany(
        "INSERT OR REPLACE INTO doc_types VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                r.get("doc", "").strip(),
                r.get("dsc", "").strip(),
                r.get("note", "").strip(),
                r.get("doctyp", "").strip(),
                r.get("fjrn", "").strip(),
                r.get("stat1", "").strip(),
                r.get("stat2", "").strip(),
                r.get("stat3", "").strip(),
            )
            for r in cdc001_rows
            if r.get("doc")
        ],
    )
    conn.executemany(
        "INSERT INTO doc_modes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                r.get("doc", "").strip(),
                r.get("docmode", "").strip(),
                r.get("dsc", "").strip(),
                r.get("genproc", "").strip(),
                r.get("doc_c", "").strip(),
                r.get("docmode_c", "").strip(),
                r.get("stat1", "").strip(),
                r.get("stat2", "").strip(),
                r.get("stat3", "").strip(),
                r.get("stat4", "").strip(),
                r.get("stat5", "").strip(),
                r.get("note", "").strip(),
            )
            for r in cdc002_rows
            if r.get("doc")
        ],
    )
    conn.executemany(
        "INSERT OR REPLACE INTO processes VALUES (?, ?)",
        [(r.get("docmode", "").strip(), r.get("dsc", "").strip()) for r in cdc013_rows if r.get("docmode")],
    )
    conn.executemany(
        "INSERT INTO cdc012 VALUES (?, ?, ?)",
        [
            (r.get("docgrp", "").strip(), r.get("doc", "").strip(), r.get("docmode", "").strip())
            for r in cdc012_rows
            if r.get("docgrp") or r.get("doc")
        ],
    )
    fdc002_tuples = load_fdc002_rows(metadata_dir)
    if fdc002_tuples:
        conn.executemany("INSERT INTO fdc002_rules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", fdc002_tuples)

    # Forms summary table
    g5_forms = sorted(set(form_masters) | set(form_blocks))
    form_rows_out = []
    for fcode in g5_forms:
        tchar = fcode[6].lower() if len(fcode) >= 7 else ""
        cat = form_catalog.get((fcode,), {"SER": "", "EN": ""})
        mtitles = sorted(set(menu_titles_by_form.get(fcode, ())))
        title_ser = cat["SER"] or (mtitles[0] if mtitles else "")
        title_en = cat["EN"]
        form_rows_out.append(
            (
                fcode,
                fcode[:3],
                FORM_TYPE_LABELS.get(tchar, "Forma"),
                title_ser,
                title_en,
                form_webix.get(fcode, ""),
                ", ".join(sorted(form_masters.get(fcode, ()))),
                ", ".join(sorted(form_blocks.get(fcode, ()))),
                ", ".join(sorted(form_tables.get(fcode, ()))),
                form_fn_counts.get(fcode, 0),
                menu_count_by_form.get(fcode, 0),
            )
        )
    conn.executemany("INSERT INTO forms VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", form_rows_out)

    # 5. Populate unified FTS5 index (sw3_fts)
    fts_rows = []
    for row in form_rows_out:
        fcode, module, ftype, t_ser, t_en, wtype, masters, blocks, tables, _, _ = row
        mtitles = " | ".join(sorted(set(menu_titles_by_form.get(fcode, ())))[:10])
        fts_rows.append(
            (
                "form",
                fcode,
                fcode,
                f"{fcode} {t_ser} {t_en}".strip(),
                f"{module} {ftype} {wtype} {mtitles} {masters} {blocks} {tables}".strip(),
            )
        )

    cols_by_tbl_fts: dict[str, list[str]] = {}
    for tname, cname, _, _, _, _, cser, cen, _ in col_rows_out:
        cols_by_tbl_fts.setdefault(tname, []).append(f"{cname} {cser} {cen}".strip())
    for tname, otype, scopes, dser, den, pk_cols, _, _, _ in tbl_rows_out:
        col_text = " ".join(cols_by_tbl_fts.get(tname, ())[:120])
        fts_rows.append(
            (
                "table",
                tname,
                "",
                f"{tname} {dser} {den}".strip(),
                f"{otype} {scopes} PK:{pk_cols} {col_text}".strip(),
            )
        )

    for (tp, mess), langs in sorted(msg_dict.items()):
        dser, den = langs.get("SER", ""), langs.get("EN", "")
        fts_rows.append(("message", f"{tp}:{mess}", "", f"{tp} {mess} {dser}".strip(), f"{dser} {den}".strip()))

    for r in lov_records:
        fts_rows.append(
            (
                "lov",
                r["lovid"],
                "",
                f"{r['lovid']} {r['queryid']}".strip(),
                f"{r['tables_used']} {r['querytext']} {r['columns_json']}".strip(),
            )
        )

    for r in cdc001_rows:
        doc = r.get("doc", "").strip()
        if doc:
            fts_rows.append(
                (
                    "doc_type",
                    doc,
                    "CDC006M004",
                    f"{doc} {r.get('dsc', '').strip()}".strip(),
                    f"doctyp={r.get('doctyp', '')} fjrn={r.get('fjrn', '')} {r.get('note', '')}".strip(),
                )
            )

    for (frm, fld), info in slc001_fts_seen.items():
        fts_rows.append(
            (
                "field",
                f"{frm}.{fld}",
                info["form"],
                f"{frm}.{fld} {info['value']}".strip(),
                f"{info['ttip']} {info['hint']} {info['lov1']}".strip(),
            )
        )

    for fcode, sname, skind, fn_name, cat, _, tables_used, calls, msg_codes, sql_text in fn_rows:
        body_snippet = " ".join(strip_sql_comments(sql_text).split())[:1200]
        fts_rows.append(
            (
                "function",
                f"{sname}.{fn_name}",
                fcode,
                f"{sname}.{fn_name} {fcode}".strip(),
                f"{skind} {cat} {tables_used} {msg_codes} {calls} {body_snippet}".strip(),
            )
        )

    conn.executemany("INSERT INTO sw3_fts VALUES (?, ?, ?, ?, ?)", fts_rows)
    conn.executescript(INDEXES_SQL)

    stats = {
        "snapshot_id": snapshot_id,
        "built_at": datetime.now(UTC).isoformat(),
        "ver": ver,
        "table_schemas": list(table_schemas),
        "forms": len(form_rows_out),
        "resolved_menus": len(menu_rows_out),
        "menu_roles": len(slc003_rows),
        "slc001": slc001_count,
        "lovs": len(lov_records),
        "db_tables": len(tbl_rows_out),
        "db_columns": len(col_rows_out),
        "functions": len(fn_rows),
        "messages": len(slc004_rows),
        "function_messages": len(fn_msg_rows),
        "call_edges": len(call_edge_rows),
        "doc_types": len(cdc001_rows),
        "doc_modes": len(cdc002_rows),
        "processes": len(cdc013_rows),
        "fdc002_rules": len(fdc002_tuples),
        "fts_documents": len(fts_rows),
    }
    conn.executemany("INSERT INTO db_meta VALUES (?, ?)", [(k, json.dumps(v)) for k, v in stats.items()])
    conn.commit()
    conn.close()

    manifest_path = output_db.with_name("sw3_db_manifest.json")
    manifest_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return stats


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build unified FTS5 SQLite knowledge DB for Apollo G5 (SW3)")
    parser.add_argument("--ddl-dir", type=Path, default=Path(r"D:\ddl_exports\sw3_07122026"))
    parser.add_argument("--metadata-dir", type=Path, default=ROOT / "docs" / "slc001-data")
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "private" / "sw3-forms-v2" / "sw3_lookup.sqlite")
    parser.add_argument("--ver", default="TEKO", help="Version chain for menu breadcrumbs (default: TEKO)")
    parser.add_argument("--snapshot-id", default="sw3_07122026")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument(
        "--update-fdc002-only",
        action="store_true",
        help="Fast incremental update of fdc002_rules in an existing sw3_lookup.sqlite",
    )
    args = parser.parse_args(argv)
    if args.update_fdc002_only:
        cnt = update_fdc002_in_existing_db(args.output.resolve(), args.metadata_dir.resolve())
        print(f"Updated fdc002_rules in {args.output.resolve()}: {cnt} posting rules loaded.")
        return
    stats = build_db(
        args.ddl_dir.resolve(),
        args.metadata_dir.resolve(),
        args.output.resolve(),
        ver=args.ver,
        snapshot_id=args.snapshot_id,
        overwrite=args.overwrite,
    )
    print(
        f"Built {args.output.resolve()}: {stats['forms']} forms, {stats['db_tables']} tables/views "
        f"({stats['db_columns']} cols), {stats['functions']} functions, {stats['slc001']} slc001 rows, "
        f"{stats['lovs']} LOVs, {stats['messages']} messages, {stats['fts_documents']} FTS5 docs"
    )


if __name__ == "__main__":
    main()
