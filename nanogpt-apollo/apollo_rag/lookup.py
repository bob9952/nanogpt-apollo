"""Read-only exact + FTS5 lookup over sw3_lookup.sqlite.

Supports both the legacy 5-table SW3 lookup DB (resolved_menus, slc001, functions)
and the unified FTS5 knowledge DB built by scripts/build_sw3_db.py
(forms, menus, db_tables/db_columns, lovs, messages, doc_types, slc001, functions).
"""

import re
import sqlite3
from pathlib import Path

FTS_TOKEN_RE = re.compile(r"[0-9A-Za-zČĆŽŠĐčćžšđ_]+")


def _tables(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')}


def _fts_query(term: str) -> str:
    tokens = FTS_TOKEN_RE.findall(term)
    if not tokens:
        return ""
    return " AND ".join(f'"{tok}"*' if len(tok) >= 3 else f'"{tok}"' for tok in tokens[:8])


def _fts_ids(conn: sqlite3.Connection, entity_type: str, fts_expr: str, limit: int, exact: str = "") -> list[str]:
    if not fts_expr:
        return []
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
            (entity_type, fts_expr, exact, limit),
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    return [row[0] for row in rows]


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


def lookup_sw3(db_path: Path, query: str, *, limit: int = 15) -> dict:
    """Search sw3_lookup.sqlite using FTS5 (when present) plus exact/substring matching."""
    term = (query or "").strip()
    if not term:
        return _empty_result("", available=True)
    path = Path(db_path)
    if not path.is_file():
        return _empty_result(term, available=False)

    like = f"%{term}%"
    fts_expr = _fts_query(term)
    conn = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        tables = _tables(conn)
        has_fts = "sw3_fts" in tables
        result = _empty_result(term, available=True)

        # 1. Forms
        if "forms" in tables:
            ids = _fts_ids(conn, "form", fts_expr, limit, exact=term) if has_fts else []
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

        # 2. Resolved menus (with optional roles column)
        if "resolved_menus" in tables:
            mcols = _columns(conn, "resolved_menus")
            roles_expr = "roles" if "roles" in mcols else "'' AS roles"
            rows = conn.execute(
                f"""
                SELECT form, menu, ver, lang, code1, code2, title, path, {roles_expr}
                FROM resolved_menus
                WHERE form LIKE ? OR menu LIKE ? OR title LIKE ? OR path LIKE ? OR code1 LIKE ?
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, form, menu
                LIMIT ?
                """,
                (like, like, like, like, like, limit),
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
            ids = _fts_ids(conn, "table", fts_expr, limit, exact=term) if has_fts else []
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
            ids = _fts_ids(conn, "message", fts_expr, limit) if has_fts else []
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
            ids = _fts_ids(conn, "doc_type", fts_expr, limit, exact=term) if has_fts else []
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
