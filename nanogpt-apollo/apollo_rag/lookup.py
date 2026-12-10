"""Read-only exact lookup over sw3_lookup.sqlite (menus, SLC001 fields, PL/pgSQL functions)."""

import sqlite3
from pathlib import Path


def _tables(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')}


def lookup_sw3(db_path: Path, query: str, *, limit: int = 20) -> dict:
    """Search sw3_lookup.sqlite for exact/substring matches across menus, SLC001 fields, and SQL functions."""
    term = (query or "").strip()
    if not term:
        return {"available": True, "query": "", "menus": [], "fields": [], "functions": []}
    path = Path(db_path)
    if not path.is_file():
        return {"available": False, "query": term, "menus": [], "fields": [], "functions": []}

    like = f"%{term}%"
    conn = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        tables = _tables(conn)
        menus, fields, functions = [], [], []

        if "resolved_menus" in tables:
            rows = conn.execute(
                """
                SELECT form, menu, ver, lang, code1, code2, title, path
                FROM resolved_menus
                WHERE form LIKE ? OR menu LIKE ? OR title LIKE ? OR path LIKE ? OR code1 LIKE ?
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, form, menu
                LIMIT ?
                """,
                (like, like, like, like, like, limit),
            ).fetchall()
            menus = [dict(row) for row in rows]
        elif "slc002" in tables:
            cols = _columns(conn, "slc002")
            title_col = "dsc_2" if "dsc_2" in cols else "dsc"
            rows = conn.execute(
                f"""
                SELECT frm AS form, menu, ver, lang, code1, code2, "{title_col}" AS title, menu_p AS path
                FROM slc002
                WHERE frm LIKE ? OR menu LIKE ? OR "{title_col}" LIKE ? OR code1 LIKE ?
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, frm, menu
                LIMIT ?
                """,
                (like, like, like, like, limit),
            ).fetchall()
            menus = [dict(row) for row in rows]

        if "slc001" in tables:
            cols = _columns(conn, "slc001")
            select_cols = [
                c
                for c in (
                    "frm",
                    "field",
                    "value",
                    "ttip",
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
                fields = [dict(row) for row in rows]

        if "functions" in tables:
            rows = conn.execute(
                """
                SELECT form, schema, name, path, sql
                FROM functions
                WHERE form LIKE ? OR schema LIKE ? OR name LIKE ?
                ORDER BY form, schema, name
                LIMIT ?
                """,
                (like, like, like, limit),
            ).fetchall()
            functions = [
                {
                    "form": row["form"],
                    "schema": row["schema"],
                    "name": row["name"],
                    "path": row["path"],
                    "sql": (row["sql"] or "")[:4000],
                }
                for row in rows
            ]

        return {"available": True, "query": term, "menus": menus, "fields": fields, "functions": functions}
    finally:
        conn.close()
