"""Read-only exact + FTS5 lookup over sw3_lookup.sqlite.

Supports both the legacy 5-table SW3 lookup DB (resolved_menus, slc001, functions)
and the unified FTS5 knowledge DB built by scripts/build_sw3_db.py
(forms, menus, db_tables/db_columns, lovs, messages, doc_types, slc001, functions).
"""

import re
import sqlite3
from pathlib import Path

FTS_TOKEN_RE = re.compile(r"[0-9A-Za-zČĆŽŠĐčćžšđ_]+")
FTS_STOPWORDS = frozenset(
    {
        "gde",
        "kako",
        "sta",
        "šta",
        "koja",
        "koje",
        "koji",
        "zasto",
        "zašto",
        "kada",
        "ili",
        "ali",
        "kao",
        "sam",
        "smo",
        "ste",
        "jesu",
        "nije",
        "nisu",
        "moze",
        "može",
        "mogu",
        "treba",
        "imam",
        "ima",
        "kod",
        "preko",
        "nego",
        "samo",
        "sve",
        "svi",
        "vec",
        "već",
        "jos",
        "još",
        "the",
        "and",
        "for",
        "with",
        "where",
        "how",
        "what",
        "can",
    }
)


def _tables(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')}


def _fts_query(term: str, *, mode: str = "AND") -> str:
    tokens = FTS_TOKEN_RE.findall(term)
    if mode == "OR":
        tokens = [t for t in tokens if len(t) >= 3 and t.lower() not in FTS_STOPWORDS]
    if not tokens:
        return ""
    sep = f" {mode} "
    return sep.join(f'"{tok}"*' if len(tok) >= 3 else f'"{tok}"' for tok in tokens[:8])


def _fts_ids(
    conn: sqlite3.Connection, entity_type: str, fts_expr: str, limit: int, exact: str = "", or_expr: str = ""
) -> list[str]:
    for expr in (fts_expr, or_expr):
        if not expr:
            continue
        try:
            rows = conn.execute(
                """
                SELECT entity_id
                FROM sw3_fts
                WHERE entity_type = ? AND sw3_fts MATCH ?
                ORDER BY CASE WHEN UPPER(entity_id) = UPPER(?) THEN 0 ELSE 1 END,
                         bm25(sw3_fts, 0.0, 0.0, 0.0, 5.0, 1.0)
                LIMIT ?
                """,
                (entity_type, expr, exact, limit),
            ).fetchall()
        except sqlite3.OperationalError:
            continue
        if rows:
            return [row[0] for row in rows]
    return []


def _empty_result(query: str, *, available: bool) -> dict:
    return {
        "available": available,
        "query": query,
        "forms": [],
        "menus": [],
        "tables": [],
        "fields": [],
        "lovs": [],
        "messages": [],
        "doc_types": [],
        "functions": [],
    }


def list_menu_versions(db_path: Path | str | None, *, limit: int = 30) -> list[dict]:
    """Return available company/application versions (`ver`) from resolved_menus."""
    if not db_path:
        return []
    path = Path(db_path)
    if not path.is_file():
        return []
    conn = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    try:
        tables = _tables(conn)
        if "resolved_menus" not in tables:
            return []
        rows = conn.execute(
            """
            SELECT UPPER(TRIM(ver)) AS ver, COUNT(DISTINCT form) AS forms, COUNT(*) AS menus
            FROM resolved_menus
            WHERE COALESCE(TRIM(ver), '') <> ''
            GROUP BY UPPER(TRIM(ver))
            ORDER BY CASE WHEN UPPER(TRIM(ver)) = 'BASE' THEN 0
                          WHEN UPPER(TRIM(ver)) = 'FIX' THEN 1
                          ELSE 2 END,
                     COUNT(*) DESC,
                     UPPER(TRIM(ver))
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [{"ver": r[0], "forms": r[1], "menus": r[2]} for r in rows]
    finally:
        conn.close()


def lookup_sw3(db_path: Path, query: str, *, limit: int = 15, ver: str | None = None) -> dict:
    """Search sw3_lookup.sqlite using FTS5 (when present) plus exact/substring matching."""
    term = (query or "").strip()
    ver_clean = (ver or "").strip().upper()
    if not term:
        return _empty_result("", available=True)
    path = Path(db_path)
    if not path.is_file():
        return _empty_result(term, available=False)

    like = f"%{term}%"
    fts_expr = _fts_query(term, mode="AND")
    or_expr = _fts_query(term, mode="OR") if len(FTS_TOKEN_RE.findall(term)) >= 3 else ""
    conn = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        tables = _tables(conn)
        has_fts = "sw3_fts" in tables
        result = _empty_result(term, available=True)

        # 1. Forms
        if "forms" in tables:
            ids = _fts_ids(conn, "form", fts_expr, limit, exact=term, or_expr=or_expr) if has_fts else []
            if ids:
                ph = ",".join("?" for _ in ids)
                by_id = {
                    r["form"]: dict(r)
                    for r in conn.execute(f"SELECT * FROM forms WHERE form IN ({ph})", ids).fetchall()
                }
                result["forms"] = [by_id[i] for i in ids if i in by_id]
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM forms
                    WHERE form LIKE ? OR title_ser LIKE ? OR title_en LIKE ? OR tables_used LIKE ?
                    ORDER BY form LIMIT ?
                    """,
                    (like, like, like, like, limit),
                ).fetchall()
                result["forms"] = [dict(r) for r in rows]

        # 2. Resolved menus (with optional roles column and optional ver filter)
        if "resolved_menus" in tables:
            mcols = _columns(conn, "resolved_menus")
            roles_expr = "roles" if "roles" in mcols else "'' AS roles"
            ver_clause = "AND UPPER(ver) = ?" if ver_clean else ""
            params = [like, like, like, like, like]
            if ver_clean:
                params.append(ver_clean)
            params.append(limit)
            rows = conn.execute(
                f"""
                SELECT form, menu, ver, lang, code1, code2, title, path, {roles_expr}
                FROM resolved_menus
                WHERE (form LIKE ? OR menu LIKE ? OR title LIKE ? OR path LIKE ? OR code1 LIKE ?)
                  {ver_clause}
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, form, menu
                LIMIT ?
                """,
                params,
            ).fetchall()
            result["menus"] = [dict(r) for r in rows]
        elif "slc002" in tables:
            cols = _columns(conn, "slc002")
            title_col = "dsc_2" if "dsc_2" in cols else "dsc"
            rows = conn.execute(
                f"""
                SELECT frm AS form, menu, ver, lang, code1, code2, "{title_col}" AS title, menu_p AS path, '' AS roles
                FROM slc002
                WHERE frm LIKE ? OR menu LIKE ? OR "{title_col}" LIKE ? OR code1 LIKE ?
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, frm, menu
                LIMIT ?
                """,
                (like, like, like, like, limit),
            ).fetchall()
            result["menus"] = [dict(r) for r in rows]

        # 3. DB tables & columns (cpa/sab/s3 + slc009/slc010)
        if "db_tables" in tables:
            ids = _fts_ids(conn, "table", fts_expr, limit, exact=term, or_expr=or_expr) if has_fts else []
            if ids:
                ph = ",".join("?" for _ in ids)
                by_id = {
                    r["name"]: dict(r)
                    for r in conn.execute(
                        f"SELECT name, object_type, scopes, dsc_ser, dsc_en, pk_cols, index_count, column_count FROM db_tables WHERE name IN ({ph})",
                        ids,
                    ).fetchall()
                }
                tbl_hits = [by_id[i] for i in ids if i in by_id]
            else:
                rows = conn.execute(
                    """
                    SELECT name, object_type, scopes, dsc_ser, dsc_en, pk_cols, index_count, column_count
                    FROM db_tables
                    WHERE name LIKE ? OR dsc_ser LIKE ? OR dsc_en LIKE ?
                    ORDER BY name LIMIT ?
                    """,
                    (like, like, like, limit),
                ).fetchall()
                tbl_hits = [dict(r) for r in rows]

            if "db_columns" in tables:
                for tbl in tbl_hits:
                    cols = conn.execute(
                        """
                        SELECT column_name, data_type, is_pk, dsc_ser, dsc_en
                        FROM db_columns
                        WHERE table_name = ?
                        ORDER BY is_pk DESC,
                                 CASE WHEN column_name LIKE ? OR dsc_ser LIKE ? OR dsc_en LIKE ? THEN 0 ELSE 1 END,
                                 column_name
                        LIMIT 15
                        """,
                        (tbl["name"], like, like, like),
                    ).fetchall()
                    tbl["columns"] = [dict(c) for c in cols]
            result["tables"] = tbl_hits

        # 4. SLC001 UI fields
        if "slc001" in tables:
            cols = _columns(conn, "slc001")
            select_cols = [
                c
                for c in (
                    "frm",
                    "field",
                    "value",
                    "ttip",
                    "hint",
                    "item_type",
                    "datatype",
                    "lov1",
                    "ver",
                    "code1",
                    "code2",
                    "lang",
                    "attrib",
                )
                if c in cols
            ]
            col_sql = ", ".join(f'"{c}"' for c in select_cols)
            ids = _fts_ids(conn, "field", fts_expr, limit) if has_fts else []
            if ids:
                pairs = [tuple(eid.split(".", 1)) for eid in ids if "." in eid]
                fields_out = []
                seen_f = set()
                for frm_val, fld_val in pairs:
                    if (frm_val, fld_val) in seen_f:
                        continue
                    seen_f.add((frm_val, fld_val))
                    row = conn.execute(
                        f"""
                        SELECT {col_sql} FROM slc001
                        WHERE frm = ? AND field = ?
                        ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, ver
                        LIMIT 1
                        """,
                        (frm_val, fld_val),
                    ).fetchone()
                    if row:
                        fields_out.append(dict(row))
                result["fields"] = fields_out
            else:
                where_parts = [f'"{c}" LIKE ?' for c in ("frm", "field", "value", "ttip", "lov1") if c in cols]
                if where_parts:
                    params = [like] * len(where_parts) + [limit]
                    rows = conn.execute(
                        f"""
                        SELECT {col_sql}
                        FROM slc001
                        WHERE ({" OR ".join(where_parts)})
                          AND COALESCE(attrib, '') != '-'
                          AND COALESCE(lang, 'SER') IN ('SER', 'EN', '')
                        ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, frm, field
                        LIMIT ?
                        """,
                        params,
                    ).fetchall()
                    result["fields"] = [dict(r) for r in rows]

        # 5. LOVs (lov001 + lov002 + lov003)
        if "lovs" in tables:
            ids = _fts_ids(conn, "lov", fts_expr, limit) if has_fts else []
            if ids:
                ph = ",".join("?" for _ in ids)
                rows = conn.execute(f"SELECT * FROM lovs WHERE lovid IN ({ph}) LIMIT ?", (*ids, limit)).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM lovs
                    WHERE lovid LIKE ? OR queryid LIKE ? OR tables_used LIKE ? OR querytext LIKE ?
                    ORDER BY lovid LIMIT ?
                    """,
                    (like, like, like, like, limit),
                ).fetchall()
            result["lovs"] = [dict(r) for r in rows]

        # 6. Error/warning messages (slc004 + function_messages)
        if "messages" in tables:
            ids = _fts_ids(conn, "message", fts_expr, limit, or_expr=or_expr) if has_fts else []
            msg_out = []
            if ids:
                for eid in ids:
                    if ":" not in eid:
                        continue
                    tp, mess = eid.split(":", 1)
                    row = conn.execute(
                        """
                        SELECT tp, mess, dsc, lang, ver FROM messages
                        WHERE tp = ? AND mess = ?
                        ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, ver
                        LIMIT 1
                        """,
                        (tp, mess),
                    ).fetchone()
                    if row:
                        item = dict(row)
                        if "function_messages" in tables:
                            callers = conn.execute(
                                "SELECT DISTINCT schema || '.' || function_name FROM function_messages WHERE tp = ? AND mess = ? LIMIT 8",
                                (tp, mess),
                            ).fetchall()
                            item["used_in"] = [c[0] for c in callers]
                        msg_out.append(item)
            else:
                rows = conn.execute(
                    """
                    SELECT tp, mess, dsc, lang, ver FROM messages
                    WHERE mess LIKE ? OR dsc LIKE ?
                    ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, tp, mess
                    LIMIT ?
                    """,
                    (like, like, limit),
                ).fetchall()
                msg_out = [dict(r) for r in rows]
            result["messages"] = msg_out

        # 7. Document types (cdc001 + cdc002)
        if "doc_types" in tables:
            ids = _fts_ids(conn, "doc_type", fts_expr, limit, exact=term, or_expr=or_expr) if has_fts else []
            if ids:
                ph = ",".join("?" for _ in ids)
                by_id = {
                    r["doc"]: dict(r)
                    for r in conn.execute(f"SELECT * FROM doc_types WHERE doc IN ({ph})", ids).fetchall()
                }
                doc_hits = [by_id[i] for i in ids if i in by_id]
            else:
                rows = conn.execute(
                    "SELECT * FROM doc_types WHERE doc LIKE ? OR dsc LIKE ? OR fjrn LIKE ? ORDER BY doc LIMIT ?",
                    (like, like, like, limit),
                ).fetchall()
                doc_hits = [dict(r) for r in rows]
            if "doc_modes" in tables:
                for d in doc_hits:
                    modes = conn.execute(
                        "SELECT docmode, genproc, doc_c, docmode_c FROM doc_modes WHERE doc = ? LIMIT 10",
                        (d["doc"],),
                    ).fetchall()
                    d["modes"] = [dict(m) for m in modes]
            if "fdc002_rules" in tables:
                for d in doc_hits:
                    d["fdc002"] = _latest_fdc002_rules(conn, d["doc"], limit=12)
            result["doc_types"] = doc_hits

        # 8. PL/pgSQL functions
        if "functions" in tables:
            fcols = _columns(conn, "functions")
            extra_cols = [c for c in ("schema_kind", "category", "tables_used", "message_codes") if c in fcols]
            select_sql = ", ".join(["form", "schema", "name", "path", "sql", *extra_cols])
            ids = _fts_ids(conn, "function", fts_expr, limit) if has_fts else []
            if ids:
                fn_out = []
                for eid in ids:
                    if "." not in eid:
                        continue
                    sc, fn = eid.split(".", 1)
                    row = conn.execute(
                        f"SELECT {select_sql} FROM functions WHERE schema = ? AND name = ? LIMIT 1",
                        (sc, fn),
                    ).fetchone()
                    if row:
                        d = dict(row)
                        d["sql"] = (d.get("sql") or "")[:4000]
                        fn_out.append(d)
                result["functions"] = fn_out
            else:
                rows = conn.execute(
                    f"""
                    SELECT {select_sql}
                    FROM functions
                    WHERE form LIKE ? OR schema LIKE ? OR name LIKE ?
                    ORDER BY form, schema, name
                    LIMIT ?
                    """,
                    (like, like, like, limit),
                ).fetchall()
                fn_out = []
                for row in rows:
                    d = dict(row)
                    d["sql"] = (d.get("sql") or "")[:4000]
                    fn_out.append(d)
                result["functions"] = fn_out

        return result
    finally:
        conn.close()


FORM_CODE_RE = re.compile(r"\b([A-Za-z]{3}\d{3}[A-Za-z]\d{3})\b")
TABLE_CODE_RE = re.compile(r"\b([A-Za-z]{3}\d{3})\b")
DOC_CODE_RE = re.compile(r"\b([A-Za-z]{1,4}\d{1,3}[A-Za-z]?)\b")
DOC_UPPER_RE = re.compile(r"\b([A-Z]{2,8}(?:_[A-Z0-9]{2,8})?)\b")
ERR_CODE_RE = re.compile(r"\b(APL|ERR|ALR|WRN|INF|MSG|DMS|AUD|SCM002|CRM016)[:\s_-]([A-Za-z0-9_-]{2,16})\b", re.I)
ERROR_HINT_RE = re.compile(r"(gre[šs]k|poruk|ravnote[žz]|ne\s+mo[žz]|blokir|zaklju[čc]|upozorenj|zabran)", re.I)
DOC_CODE_IGNORE = frozenset(
    {
        "G4",
        "G5",
        "V1",
        "V2",
        "V3",
        "V4",
        "V5",
        "V6",
        "V7",
        "V8",
        "V9",
        "V10",
        "V11",
        "V12",
        "V13",
        "DA",
        "NE",
        "OD",
        "DO",
        "ZA",
        "PO",
        "NA",
        "SA",
        "IZ",
        "SE",
        "LI",
        "ILI",
        "KOJI",
        "KOJA",
        "KOJE",
        "KAKO",
        "GDE",
        "STA",
        "ZASTO",
        "PDV",
        "PIB",
        "RSD",
        "EUR",
        "USD",
        "XML",
        "PDF",
        "CSV",
        "SQL",
        "ERP",
        "CRM",
        "DMS",
        "SEF",
        "NBS",
        "KIF",
        "KPR",
        "BOM",
        "LOV",
        "SW3",
    }
)


def _latest_fdc002_rules(conn: sqlite3.Connection, doc_code: str, *, limit: int = 10) -> list[dict]:
    """Fetch POSFIN debit/credit rules from fdc002_rules for the latest dtpattern of `doc_code`."""
    latest = conn.execute(
        "SELECT MAX(dtpattern) FROM fdc002_rules WHERE UPPER(doc) = UPPER(?)",
        (doc_code,),
    ).fetchone()
    max_dt = latest[0] if latest else None
    if not max_dt:
        return []
    rows = conn.execute(
        """
        SELECT docmode, dtpattern, posfin, side, lacc, stif, stambase, stamcurr, note
        FROM fdc002_rules
        WHERE UPPER(doc) = UPPER(?) AND dtpattern = ? AND stif NOT LIKE '%1=0%'
        ORDER BY docmode, posfin, side
        LIMIT ?
        """,
        (doc_code, max_dt, limit),
    ).fetchall()
    return [dict(r) for r in rows]
MENU_QUERY_STOPWORDS = frozenset(
    {
        *FTS_STOPWORDS,
        "apollu",
        "apollo",
        "sistem",
        "sistemu",
        "programu",
        "formi",
        "forma",
        "forme",
        "radi",
        "uradim",
        "treba",
        "proverim",
        "razlika",
        "izmedju",
        "između",
        "postoji",
        "postoje",
        "svaki",
        "sluzi",
        "služi",
        "koristi",
        "koriste",
    }
)


def _clean_menu_path(path: str) -> str:
    text = (path or "").strip()
    for prefix in (
        "ROOT0 [nepoznat roditelj] -> KOREN SVIH MENIJA (ROOT) -> ",
        "ROOT0 [nepoznat roditelj] -> ",
        "KOREN SVIH MENIJA (ROOT) -> ",
    ):
        if text.startswith(prefix):
            text = text[len(prefix) :]
    return text


def _unique_upper(values) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for v in values:
        u = v.upper()
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def lookup_evidence_passages(
    db_path: Path | str | None, query: str, *, max_passages: int = 2, ver: str | None = None
) -> list[dict]:
    """Return compact structured SW3 lookup passages for exact codes/errors/menus mentioned in a query.

    When `ver` (company/application version) is provided, checks that company's active
    `resolved_menus` first so answers prioritize forms actually present in its menu.
    """
    term = (query or "").strip()
    ver_clean = (ver or "").strip().upper()
    if not db_path or not term or max_passages <= 0:
        return []
    path = Path(db_path)
    if not path.is_file():
        return []

    form_hits_q = _unique_upper(FORM_CODE_RE.findall(term))
    table_hits_q = [t for t in _unique_upper(TABLE_CODE_RE.findall(term)) if not any(f.startswith(t) for f in form_hits_q)]
    raw_docs = [*DOC_CODE_RE.findall(term), *DOC_UPPER_RE.findall(term)]
    doc_hits_q = [
        d
        for d in _unique_upper(raw_docs)
        if d not in DOC_CODE_IGNORE and d not in form_hits_q and d not in table_hits_q and len(d) <= 12
    ]
    err_pairs_q = [(tp.upper(), mess.upper()) for tp, mess in ERR_CODE_RE.findall(term)]

    conn = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    passages: list[dict] = []
    try:
        tables = _tables(conn)
        has_fts = "sw3_fts" in tables

        # 0. Active company menu-first lookup when `ver` is selected
        if ver_clean and "resolved_menus" in tables and len(passages) < max_passages:
            mcols = _columns(conn, "resolved_menus")
            roles_sql = "roles" if "roles" in mcols else "'' AS roles"
            menu_rows = []
            matched_codes: list[str] = []
            if form_hits_q:
                ph = ",".join("?" for _ in form_hits_q)
                menu_rows = conn.execute(
                    f"""
                    SELECT DISTINCT form, menu, code1, code2, title, path, {roles_sql}
                    FROM resolved_menus
                    WHERE UPPER(ver) = ? AND form IN ({ph})
                    ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, form, menu
                    LIMIT 8
                    """,
                    (ver_clean, *form_hits_q),
                ).fetchall()
                matched_codes.extend(form_hits_q)
            if not menu_rows and doc_hits_q:
                ph = ",".join("?" for _ in doc_hits_q)
                menu_rows = conn.execute(
                    f"""
                    SELECT DISTINCT form, menu, code1, code2, title, path, {roles_sql}
                    FROM resolved_menus
                    WHERE UPPER(ver) = ? AND (UPPER(code1) IN ({ph}) OR UPPER(code2) IN ({ph}))
                    ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, form, menu
                    LIMIT 8
                    """,
                    (ver_clean, *doc_hits_q, *doc_hits_q),
                ).fetchall()
                matched_codes.extend(doc_hits_q)
            if not menu_rows:
                kw_tokens = [
                    tok
                    for tok in FTS_TOKEN_RE.findall(term)
                    if len(tok) >= 4 and tok.lower() not in MENU_QUERY_STOPWORDS
                ][:4]
                if kw_tokens:
                    like_clauses = " OR ".join("(title LIKE ? OR path LIKE ?)" for _ in kw_tokens)
                    like_params: list[str] = [ver_clean]
                    for tok in kw_tokens:
                        stem = tok[: min(len(tok), 6)]
                        like_params.extend((f"%{stem}%", f"%{stem}%"))
                    menu_rows = conn.execute(
                        f"""
                        SELECT DISTINCT form, menu, code1, code2, title, path, {roles_sql}
                        FROM resolved_menus
                        WHERE UPPER(ver) = ? AND ({like_clauses})
                        ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END,
                                 CASE WHEN path LIKE '%[nepoznat roditelj]%' THEN 1 ELSE 0 END,
                                 form, menu
                        LIMIT 8
                        """,
                        like_params,
                    ).fetchall()
            if menu_rows:
                lines = [f"Aktivne stavke menija za verziju/kompaniju `{ver_clean}`:"]
                for mr in menu_rows[:8]:
                    nice_path = _clean_menu_path(mr["path"])
                    c1 = mr["code1"] or "!"
                    c2 = mr["code2"] or "!"
                    extra_c = f" [code1={c1}, code2={c2}]" if (c1 != "!" or c2 != "!") else ""
                    lines.append(f"- Forma `{mr['form']}` | meni `{mr['menu']}`{extra_c}: {nice_path} -> {mr['title']}")
                    if mr["form"] not in matched_codes:
                        matched_codes.append(mr["form"])
                passages.append(
                    {
                        "id": f"sw3_lookup:menu:{ver_clean}:{','.join(matched_codes[:4])}",
                        "kind": "source",
                        "path": "sw3_lookup.sqlite",
                        "line_start": 1,
                        "line_end": len(lines),
                        "section": f"SW3 Aktivni meni ({ver_clean})",
                        "scope": f"sw3_menu:{ver_clean}",
                        "text": "\n".join(lines),
                        "_matched_codes": tuple(matched_codes),
                    }
                )

        # 1. Exact document types + processes (cdc001 / cdc002)
        if doc_hits_q and "doc_types" in tables and len(passages) < max_passages:
            ph = ",".join("?" for _ in doc_hits_q)
            doc_rows = conn.execute(
                f"SELECT doc, dsc, note, doctyp, fjrn, stat1, stat2 FROM doc_types WHERE UPPER(doc) IN ({ph}) ORDER BY doc",
                doc_hits_q,
            ).fetchall()
            if doc_rows:
                lines = []
                matched_codes = []
                for dr in doc_rows[:6]:
                    dcode = dr["doc"]
                    matched_codes.append(dcode)
                    meta_bits = []
                    if dr["doctyp"]:
                        meta_bits.append(f"doctyp={dr['doctyp']}")
                    if dr["fjrn"]:
                        meta_bits.append(f"fjrn={dr['fjrn']}")
                    if dr["stat2"]:
                        meta_bits.append(f"stat2={dr['stat2']}")
                    header = f"Tip dokumenta `{dcode}` — {dr['dsc'] or '—'}"
                    if meta_bits:
                        header += f" ({', '.join(meta_bits)})"
                    lines.append(header)
                    if dr["note"]:
                        lines.append(f"  Napomena: {dr['note']}")
                    if "doc_modes" in tables:
                        mrows = conn.execute(
                            """
                            SELECT m.docmode, m.genproc, m.doc_c, m.docmode_c, COALESCE(p.dsc, '') AS proc_dsc
                            FROM doc_modes m
                            LEFT JOIN processes p ON p.docmode = m.docmode
                            WHERE m.doc = ?
                            ORDER BY m.docmode
                            LIMIT 12
                            """,
                            (dcode,),
                        ).fetchall()
                        if mrows:
                            starts = [m["docmode"] for m in mrows if (m["genproc"] or "").upper() == "YES"]
                            follows = [m["docmode"] for m in mrows if (m["genproc"] or "").upper() == "NO"]
                            storno = [
                                f"{m['docmode']}->{m['doc_c']}/{m['docmode_c']}"
                                for m in mrows
                                if m["doc_c"]
                            ]
                            if starts:
                                lines.append(
                                    f"  Procesi gde `{dcode}` ZAPOČINJE tok (genproc=YES): {', '.join(starts)}"
                                )
                            if follows:
                                lines.append(
                                    f"  Procesi gde `{dcode}` NASTAJE iz prethodnog dokumenta (genproc=NO): {', '.join(follows)}"
                                )
                            if storno:
                                lines.append(f"  Storno veze (doc_c): {', '.join(storno[:6])}")
                    if "fdc002_rules" in tables:
                        f2_rows = _latest_fdc002_rules(conn, dcode, limit=8)
                        if f2_rows:
                            lines.append(
                                f"  FDC002 stavke knjiženja (dtpattern={f2_rows[0]['dtpattern']}, mode={f2_rows[0]['docmode']}):"
                            )
                            for f2 in f2_rows:
                                lacc_lbl = f2["lacc"] or "(prazno -> konto zaliha iz LIN003 / LIN001M001)"
                                stif_lbl = f" | STIF: {f2['stif'][:90]}" if f2["stif"] and f2["stif"] != "1" else ""
                                lines.append(
                                    f"    POSFIN={f2['posfin']} SIDE={f2['side']} LACC={lacc_lbl} CURR={f2['stamcurr']}{stif_lbl}"
                                )
                passages.append(
                    {
                        "id": f"sw3_lookup:doc_types:{','.join(matched_codes)}",
                        "kind": "source",
                        "path": "sw3_lookup.sqlite",
                        "line_start": 1,
                        "line_end": len(lines),
                        "section": f"SW3 Šifarnik dokumenata (cdc001/cdc002): {', '.join(matched_codes)}",
                        "scope": "sw3_lookup",
                        "text": "\n".join(lines),
                        "_matched_codes": tuple(matched_codes),
                    }
                )

        # 2. Exact form codes (forms + resolved_menus + function_messages)
        if form_hits_q and "forms" in tables and len(passages) < max_passages:
            ph = ",".join("?" for _ in form_hits_q)
            frows = conn.execute(
                f"SELECT form, title_ser, title_en, form_type, webix_type, tables_used, block_schemas FROM forms WHERE form IN ({ph}) ORDER BY form",
                form_hits_q,
            ).fetchall()
            if frows:
                lines = []
                matched_codes = []
                for fr in frows[:4]:
                    fcode = fr["form"]
                    matched_codes.append(fcode)
                    title = fr["title_ser"] or fr["title_en"] or "—"
                    lines.append(f"Forma `{fcode}` — {title} ({fr['form_type']})")
                    if fr["tables_used"]:
                        lines.append(f"  Tabele: {fr['tables_used']}")
                    if "resolved_menus" in tables:
                        mcols = _columns(conn, "resolved_menus")
                        roles_sql = "roles" if "roles" in mcols else "'' AS roles"
                        ver_order = "CASE WHEN UPPER(ver) = ? THEN 0 ELSE 1 END," if ver_clean else ""
                        mparams = [fcode]
                        if ver_clean:
                            mparams.append(ver_clean)
                        mrows = conn.execute(
                            f"SELECT DISTINCT ver, menu, path, {roles_sql} FROM resolved_menus WHERE form = ? ORDER BY {ver_order} CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, menu LIMIT 3",
                            mparams,
                        ).fetchall()
                        for mr in mrows:
                            role_s = f" | role: {mr['roles']}" if mr["roles"] else ""
                            lines.append(
                                f"  Meni `{mr['menu']}` ({mr['ver']}): {_clean_menu_path(mr['path'])}{role_s}"
                            )
                    if "function_messages" in tables:
                        msgs = conn.execute(
                            "SELECT DISTINCT tp, mess, resolved_dsc FROM function_messages WHERE form = ? AND resolved_dsc != '' LIMIT 4",
                            (fcode,),
                        ).fetchall()
                        if msgs:
                            lines.append(
                                "  Poruke: " + "; ".join(f"{m['tp']}:{m['mess']}={m['resolved_dsc']}" for m in msgs)
                            )
                passages.append(
                    {
                        "id": f"sw3_lookup:forms:{','.join(matched_codes)}",
                        "kind": "source",
                        "path": "sw3_lookup.sqlite",
                        "line_start": 1,
                        "line_end": len(lines),
                        "section": f"SW3 Forma (slc002/slc005/p_wx): {', '.join(matched_codes)}",
                        "scope": "sw3_lookup",
                        "text": "\n".join(lines),
                        "_matched_codes": tuple(matched_codes),
                    }
                )

        # 3. Exact table codes (db_tables + db_columns)
        if table_hits_q and "db_tables" in tables and len(passages) < max_passages:
            ph = ",".join("?" for _ in table_hits_q)
            trows = conn.execute(
                f"SELECT name, object_type, dsc_ser, dsc_en, pk_cols, column_count FROM db_tables WHERE name IN ({ph}) ORDER BY name",
                table_hits_q,
            ).fetchall()
            if trows:
                lines = []
                matched_codes = []
                for tr in trows[:4]:
                    tname = tr["name"]
                    matched_codes.append(tname)
                    dsc = tr["dsc_ser"] or tr["dsc_en"] or "—"
                    pk = f" | PK: {tr['pk_cols']}" if tr["pk_cols"] else ""
                    lines.append(f"Tabela `{tname}` ({tr['object_type']}, {tr['column_count']} kol.{pk}): {dsc}")
                    if "db_columns" in tables:
                        crows = conn.execute(
                            "SELECT column_name, data_type, dsc_ser FROM db_columns WHERE table_name = ? AND dsc_ser != '' LIMIT 10",
                            (tname,),
                        ).fetchall()
                        if crows:
                            lines.append(
                                "  Kolone: "
                                + ", ".join(f"{c['column_name']} ({c['dsc_ser']})" for c in crows)
                            )
                passages.append(
                    {
                        "id": f"sw3_lookup:tables:{','.join(matched_codes)}",
                        "kind": "source",
                        "path": "sw3_lookup.sqlite",
                        "line_start": 1,
                        "line_end": len(lines),
                        "section": f"SW3 Baza tabela (sab/cpa/slc009): {', '.join(matched_codes)}",
                        "scope": "sw3_lookup",
                        "text": "\n".join(lines),
                        "_matched_codes": tuple(matched_codes),
                    }
                )

        # 4. Exact error codes or error-hint message matches (slc004 + function_messages)
        if "messages" in tables and len(passages) < max_passages and (err_pairs_q or (has_fts and ERROR_HINT_RE.search(term))):
            msg_rows = []
            matched_codes = []
            if err_pairs_q:
                for tp, mess in err_pairs_q[:4]:
                    row = conn.execute(
                        "SELECT tp, mess, dsc, lang, ver FROM messages WHERE tp = ? AND mess = ? ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END LIMIT 1",
                        (tp, mess),
                    ).fetchone()
                    if row:
                        msg_rows.append(dict(row))
                        matched_codes.extend((f"{tp}:{mess}", mess))
            elif has_fts:
                # Extract clean error words (excluding common question words) for FTS5
                err_tokens = [
                    tok
                    for tok in FTS_TOKEN_RE.findall(term)
                    if len(tok) >= 4
                    and tok.lower()
                    not in {
                        "zasto",
                        "zašto",
                        "kako",
                        "mogu",
                        "sistem",
                        "greska",
                        "greška",
                        "poruka",
                        "proverim",
                        "dokument",
                        "artikal",
                        "treba",
                        "nije",
                        "kada",
                        "imam",
                    }
                ]
                if err_tokens:
                    and_expr = " AND ".join(f'"{t}"*' for t in err_tokens[:4]) if len(err_tokens) >= 2 else ""
                    or_expr_err = " OR ".join(f'"{t}"*' for t in err_tokens[:5])
                    mids = _fts_ids(conn, "message", and_expr, 3, or_expr=or_expr_err)
                    for mid in mids:
                        if ":" not in mid:
                            continue
                        tp, mess = mid.split(":", 1)
                        row = conn.execute(
                            "SELECT tp, mess, dsc, lang, ver FROM messages WHERE tp = ? AND mess = ? ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END LIMIT 1",
                            (tp, mess),
                        ).fetchone()
                        if row:
                            msg_rows.append(dict(row))
                            matched_codes.append(mid)
            if msg_rows:
                lines = []
                for mr in msg_rows[:3]:
                    callers = []
                    if "function_messages" in tables:
                        crows = conn.execute(
                            "SELECT DISTINCT form, schema, function_name FROM function_messages WHERE tp = ? AND mess = ? LIMIT 4",
                            (mr["tp"], mr["mess"]),
                        ).fetchall()
                        callers = [f"{c['schema']}.{c['function_name']}" for c in crows]
                    caller_txt = f" | javljaju: {', '.join(callers)}" if callers else ""
                    lines.append(f"Poruka `{mr['tp']}:{mr['mess']}`: {mr['dsc']}{caller_txt}")
                passages.append(
                    {
                        "id": f"sw3_lookup:messages:{','.join(matched_codes[:3])}",
                        "kind": "source",
                        "path": "sw3_lookup.sqlite",
                        "line_start": 1,
                        "line_end": len(lines),
                        "section": "SW3 Poruke i greške (slc004 / mess.txt)",
                        "scope": "sw3_lookup",
                        "text": "\n".join(lines),
                        "_matched_codes": tuple(matched_codes),
                    }
                )

        return passages[:max_passages]
    finally:
        conn.close()
