"""Generate rich Apollo G5 (Webix) form documentation per module from the unified SW3 SQLite DB.

Reads data/private/sw3-forms-v2/sw3_lookup.sqlite (built by scripts/build_sw3_db.py) so every form doc includes:
  - Menu paths + roles (slc002 / slc011 / slc003)
  - Master initialization (p_wx_*pf1.when_new_form_instance + CSS023 auth check)
  - Per-block (p1..pN) CRUD, buttons, validations, triggers, and backend calls
  - Active Serbian/English SLC001 UI fields + linked LOVs (lov001..lov003)
  - Database tables touched with Serbian descriptions (slc009) & PK columns (sab/cpa)
  - Localized error/warning messages (mess.txt -> slc004) triggered by the form

Usage:
  python scripts/generate_g5_docs.py --prefix LIT --prefix LIN --prefix CDC --output docs/g5-modules/01-lit-lin-cdc --overwrite
  python scripts/generate_g5_docs.py --prefix FCM --prefix FDC --output docs/g5-modules/02-finansije --overwrite
  python scripts/generate_g5_docs.py --all-groups --output docs/g5-modules --overwrite
  python scripts/generate_g5_docs.py --all --output docs/g5-modules/all-forms --overwrite
"""

import argparse
import re
import shutil
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_sw3_db import strip_sql_comments  # noqa: E402

SQL_CALL_RE = re.compile(
    r"json_apollo\.(execute_query|set_block_property|set_item_attrib|set_default_where|set_value|"
    r"set_trigger_[a-z_]+)\s*\(([^;]{1,180})\)",
    re.I,
)
AUTH_RE = re.compile(r"\b(?:user_limit_2|user_limit|css023|check_form_authority|set_form_authority)\b", re.I)
BACKEND_PREFIXES = ("fin.", "base_fin.", "func_and_proc.", "fs_lib2.", "salary.", "pkg_efaktura.", "elfiscal.")

MODULE_GROUPS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("01-lit-lin-cdc", "Robno, magacin, dokumenti i transport (LIT, LIN, CDC, LTR, LRP)", ("LIT", "LIN", "CDC", "LTR", "LRP")),
    ("02-finansije", "Finansije, knjiženje, osnovna sredstva i budžet (FCM, FDC, FIN, FAS, BDG)", ("FCM", "FDC", "FIN", "FAS", "BDG")),
    ("03-plate", "Zarade i obračun plata (SAL)", ("SAL",)),
    ("04-sifarnici-i-sistem", "Šifarnici, korisnici, prava, meniji, LOV i izveštaji (CCM, CSS, SCM, SLC, LOV, CRP, IMP, PGS)", ("CCM", "CSS", "SCM", "SLC", "LOV", "CRP", "IMP", "PGS")),
    ("05-crm-dms-delovodnik", "CRM, DMS i delovodnik (CRM, DMS, UKA)", ("CRM", "DMS", "UKA")),
    ("06-osiguranje", "Osiguranje — polise, štete, tarife i pravni predmeti (ICL, ICM, IDM, ILW, IOP, IRG, IRT, PCM, ZIN)", ("ICL", "ICM", "IDM", "ILW", "IOP", "IRG", "IRT", "PCM", "ZIN")),
)


def format_list(items: list[str], limit: int = 20) -> str:
    if not items:
        return "—"
    shown = [f"`{item}`" for item in items[:limit]]
    if len(items) > limit:
        shown.append(f"*(+{len(items) - limit} još)*")
    return ", ".join(shown)


def analyze_wnfi_sql(raw: str) -> dict:
    cleaned = strip_sql_comments(raw)
    calls = []
    for match in SQL_CALL_RE.finditer(cleaned):
        fn = match.group(1).lower()
        args = " ".join(match.group(2).split())
        entry = f"`{fn}({args})`"
        if entry not in calls:
            calls.append(entry)
    return {"has_auth_check": bool(AUTH_RE.search(cleaned)), "calls": calls[:20]}


def render_form_from_db(conn: sqlite3.Connection, form_row: sqlite3.Row, snapshot_id: str) -> str:
    form_code = form_row["form"]
    title = form_row["title_ser"] or form_row["title_en"] or form_code
    masters = [s.strip() for s in (form_row["master_schemas"] or "").split(",") if s.strip()]
    blocks = [s.strip() for s in (form_row["block_schemas"] or "").split(",") if s.strip()]

    lines = [
        f"# {form_code} — {title} (Apollo G5)",
        "",
        f"Automatski generisana G5 dokumentacija iz `{snapshot_id}` (ujedinjena SW3 baza znanja).",
        f"- **Tip forme:** {form_row['form_type']}"
        + (f" | **Webix tip:** `{form_row['webix_type']}`" if form_row["webix_type"] else ""),
        f"- **Modul:** `{form_row['module']}` | **Master šeme:** {format_list(masters)} | **Blokovi:** {format_list(blocks)}",
        "",
    ]

    # 1. Menus & roles
    menus = conn.execute(
        """
        SELECT menu, ver, lang, code1, code2, title, path, roles
        FROM resolved_menus
        WHERE form = ?
        ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, menu, code1, code2
        """,
        (form_code,),
    ).fetchall()
    dedup_menus = []
    seen_m = set()
    for m in menus:
        key = (m["menu"], m["code1"], m["code2"])
        if key not in seen_m:
            seen_m.add(key)
            dedup_menus.append(m)
    if dedup_menus:
        lines += ["## 1. Putanje u meniju i role (`slc002` / `slc011` / `slc003`)", ""]
        for m in dedup_menus[:10]:
            role_part = f" | role: `{m['roles']}`" if m["roles"] else ""
            lines.append(
                f"- **{m['title'] or m['menu']}** (`menu={m['menu']}`, `ver={m['ver']}`, "
                f"`code1={m['code1']}`, `code2={m['code2']}`{role_part}): {m['path']}"
            )
        if len(dedup_menus) > 10:
            lines.append(f"- *... i još {len(dedup_menus) - 10} meni stavki u `sw3_lookup.sqlite`.*")
        lines.append("")

    # 2. Database tables touched (enriched with slc009 + PKs)
    tbl_names = [t.strip() for t in (form_row["tables_used"] or "").split(",") if t.strip()]
    if tbl_names:
        ph = ",".join("?" for _ in tbl_names)
        tbl_meta = {
            r["name"]: r
            for r in conn.execute(
                f"SELECT name, object_type, scopes, dsc_ser, dsc_en, pk_cols, column_count FROM db_tables WHERE name IN ({ph})",
                tbl_names,
            ).fetchall()
        }
        lines += ["## 2. Tabele u bazi (`sab` / `cpa` / `slc009`)", ""]
        for tname in tbl_names[:20]:
            info = tbl_meta.get(tname)
            if info:
                dsc = info["dsc_ser"] or info["dsc_en"] or "—"
                pk = f" | PK: `{info['pk_cols']}`" if info["pk_cols"] else ""
                lines.append(f"- **`{tname}`** ({info['object_type']}, {info['column_count']} kol.{pk}): {dsc}")
            else:
                lines.append(f"- **`{tname}`**")
        if len(tbl_names) > 20:
            lines.append(f"- *... i još {len(tbl_names) - 20} tabela.*")
        lines.append("")

    # 3. Master initialization
    if masters:
        lines += ["## 3. Master inicijalizacija (`pf1` / `when_new_form_instance`)", ""]
        for sname in masters:
            fns = conn.execute(
                "SELECT name, tables_used, calls, sql FROM functions WHERE schema = ? ORDER BY name", (sname,)
            ).fetchall()
            wnfi = next((f for f in fns if f["name"] == "when_new_form_instance"), None)
            other_fns = [f["name"] for f in fns if f["name"] != "when_new_form_instance"]
            lines.append(f"### Šema `{sname}`")
            if wnfi:
                info = analyze_wnfi_sql(wnfi["sql"] or "")
                lines.append(
                    f"- **Provera autorizacije (`CSS023` / `user_limit`):** "
                    f"{'Da' if info['has_auth_check'] else 'Ne (u when_new_form_instance)'}"
                )
                if wnfi["tables_used"]:
                    lines.append(f"- **Tabele u inicijalizaciji:** {format_list(wnfi['tables_used'].split(', '))}")
                if info["calls"]:
                    lines.append("- **Akcije pri otvaranju forme (`json_apollo`):**")
                    for call in info["calls"][:15]:
                        lines.append(f"  - {call}")
            else:
                lines.append("- Nema `when_new_form_instance`.")
            if other_fns:
                lines.append(f"- **Ostale master funkcije:** {format_list(other_fns)}")
            lines.append("")

    # 4. Blocks (p1..pN) with SLC001 fields & LOVs
    if blocks:
        lines += ["## 4. Blokovi forme (`p1`..`pN`), aktivna `SLC001` polja i LOV-ovi", ""]
        for sname in blocks:
            fns = conn.execute(
                "SELECT name, category, tables_used, calls FROM functions WHERE schema = ? ORDER BY name", (sname,)
            ).fetchall()
            by_cat: dict[str, list[str]] = {"crud": [], "button": [], "validation": [], "trigger": []}
            blk_tables: set[str] = set()
            backend_calls: set[str] = set()
            for fn in fns:
                cat = fn["category"] if fn["category"] in by_cat else "trigger"
                by_cat[cat].append(fn["name"])
                for t in (fn["tables_used"] or "").split(","):
                    if t.strip():
                        blk_tables.add(t.strip())
                for c in (fn["calls"] or "").split(","):
                    cs = c.strip()
                    if cs.startswith(BACKEND_PREFIXES):
                        backend_calls.add(cs)

            block_code = sname.removeprefix("p_")
            lines.append(f"### Blok `{block_code}` (šema `{sname}`, {len(fns)} funkcija)")
            lines.append(f"- **Tabele u bazi:** {format_list(sorted(blk_tables))}")
            lines.append(f"- **CRUD / učitavanje:** {format_list(by_cat['crud'])}")
            if by_cat["button"]:
                lines.append(f"- **Dugmad:** {format_list(by_cat['button'])}")
            if by_cat["validation"]:
                lines.append(f"- **Validacije i `post_change`:** {format_list(by_cat['validation'], limit=18)}")
            if by_cat["trigger"]:
                lines.append(f"- **Okidači i poslovna logika:** {format_list(by_cat['trigger'], limit=18)}")
            if backend_calls:
                lines.append(f"- **Pozivi ka poslovnim bibliotekama:** {format_list(sorted(backend_calls), limit=12)}")

            # Active SLC001 fields for this block (deduped by field, SER preferred)
            slc_rows = conn.execute(
                """
                SELECT field, value, ttip, item_type, lov1, lang
                FROM slc001
                WHERE frm = ?
                ORDER BY CASE WHEN lang = 'SER' THEN 0 ELSE 1 END, field
                """,
                (block_code,),
            ).fetchall()
            seen_fld = set()
            uniq_fields = []
            lov_ids = []
            for r in slc_rows:
                if r["field"] in seen_fld:
                    continue
                seen_fld.add(r["field"])
                uniq_fields.append(r)
                if r["lov1"] and r["lov1"] not in lov_ids:
                    lov_ids.append(r["lov1"])
            if uniq_fields:
                preview = []
                for f in uniq_fields[:20]:
                    lbl = (f["value"] or f["ttip"] or "").strip()
                    lov_tag = f" [LOV `{f['lov1']}`]" if f["lov1"] else ""
                    preview.append(f"`{f['field']}`" + (f" ({lbl})" if lbl else "") + lov_tag)
                suffix = f" *(+{len(uniq_fields) - 20} polja)*" if len(uniq_fields) > 20 else ""
                lines.append(f"- **Aktivna `SLC001` polja ({len(uniq_fields)}):** {', '.join(preview)}{suffix}")

            if lov_ids:
                ph = ",".join("?" for _ in lov_ids)
                lov_rows = conn.execute(
                    f"SELECT DISTINCT lovid, queryid, tables_used FROM lovs WHERE lovid IN ({ph}) ORDER BY lovid",
                    lov_ids,
                ).fetchall()
                if lov_rows:
                    lov_items = [
                        f"`{lr['lovid']}` → `{lr['queryid'] or '—'}` ({lr['tables_used'] or '—'})"
                        for lr in lov_rows[:10]
                    ]
                    lines.append(f"- **LOV definicije (`lov001`–`lov003`):** {', '.join(lov_items)}")
            lines.append("")

    # 5. Localized error/warning messages triggered by this form
    msgs = conn.execute(
        """
        SELECT DISTINCT schema, function_name, tp, mess, resolved_dsc
        FROM function_messages
        WHERE form = ? AND resolved_dsc != ''
        ORDER BY tp, mess, schema, function_name
        LIMIT 25
        """,
        (form_code,),
    ).fetchall()
    if msgs:
        lines += ["## 5. Poruke i greške koje forma može prijaviti (`mess.txt` / `slc004`)", ""]
        for m in msgs:
            code_lbl = f"{m['tp']}:{m['mess']}" if m["mess"] else m["tp"]
            lines.append(f"- `{code_lbl}` ({m['schema']}.{m['function_name']}): {m['resolved_dsc']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate_from_db(
    db_path: Path,
    output_dir: Path,
    *,
    prefixes: tuple[str, ...] = (),
    exact_forms: tuple[str, ...] = (),
    overwrite: bool = False,
) -> list[str]:
    if not db_path.is_file():
        raise FileNotFoundError(f"SW3 DB not found: {db_path} (run scripts/build_sw3_db.py first)")
    if output_dir.exists():
        if not overwrite:
            raise ValueError(f"Output directory exists: {output_dir} (pass --overwrite)")
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    conn = sqlite3.connect(f"file:{db_path.resolve().as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        meta_row = conn.execute("SELECT value FROM db_meta WHERE key = 'snapshot_id'").fetchone()
        snapshot_id = meta_row[0].strip('"') if meta_row else "sw3"
        ver_row = conn.execute("SELECT value FROM db_meta WHERE key = 'ver'").fetchone()
        ver = ver_row[0].strip('"') if ver_row else "TEKO"

        rows = conn.execute("SELECT * FROM forms ORDER BY form").fetchall()
        prefix_set = {p.upper() for p in prefixes}
        exact_set = {f.upper() for f in exact_forms}
        selected = [
            r
            for r in rows
            if (not exact_set or r["form"] in exact_set)
            and (not prefix_set or any(r["form"].startswith(p) for p in prefix_set))
        ]
        if not selected:
            raise ValueError("No matching forms found in sw3_lookup.sqlite")

        index_lines = [
            f"# Apollo G5 Dokumentacija ({', '.join(prefixes) or ', '.join(exact_forms) or 'svi moduli'})",
            "",
            f"Izvoz: `{snapshot_id}` | Verzija menija: `{ver}` | Ukupno formi: **{len(selected)}**",
            "",
            "| Forma | Tip | Naziv | Blokovi | Tabele | Fajl |",
            "|---|---|---|---|---|---|",
        ]
        written = []
        for form_row in selected:
            fcode = form_row["form"]
            doc = render_form_from_db(conn, form_row, snapshot_id)
            fname = f"{fcode}.md"
            (output_dir / fname).write_text(doc, encoding="utf-8", newline="\n")
            written.append(fcode)
            title = (form_row["title_ser"] or form_row["title_en"] or "—").replace("|", "/")
            tchar = fcode[6].upper() if len(fcode) >= 7 else "?"
            blk_cnt = len([b for b in (form_row["block_schemas"] or "").split(",") if b.strip()])
            tbl_cnt = len([t for t in (form_row["tables_used"] or "").split(",") if t.strip()])
            index_lines.append(f"| `{fcode}` | `{tchar}` | {title} | {blk_cnt} | {tbl_cnt} | `{fname}` |")

        (output_dir / "README.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8", newline="\n")
        return written
    finally:
        conn.close()


def generate_all_groups(db_path: Path, output_root: Path, *, overwrite: bool = False) -> dict[str, list[str]]:
    """Generate every form in sw3_lookup.sqlite grouped into domain subdirectories without touching manual folders."""
    if not db_path.is_file():
        raise FileNotFoundError(f"SW3 DB not found: {db_path} (run scripts/build_sw3_db.py first)")
    output_root.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(f"file:{db_path.resolve().as_posix()}?mode=ro", uri=True)
    try:
        meta_row = conn.execute("SELECT value FROM db_meta WHERE key = 'snapshot_id'").fetchone()
        snapshot_id = meta_row[0].strip('"') if meta_row else "sw3"
        ver_row = conn.execute("SELECT value FROM db_meta WHERE key = 'ver'").fetchone()
        ver = ver_row[0].strip('"') if ver_row else "TEKO"
        all_modules = {r[0] for r in conn.execute("SELECT DISTINCT module FROM forms").fetchall()}
    finally:
        conn.close()

    assigned: set[str] = set()
    groups = list(MODULE_GROUPS)
    for _, _, prefixes in groups:
        assigned.update(prefixes)
    leftover = tuple(sorted(all_modules - assigned))
    if leftover:
        groups.append(("99-ostalo", f"Ostali moduli ({', '.join(leftover)})", leftover))

    results: dict[str, list[str]] = {}
    root_lines = [
        "# Apollo G5 Dokumentacija po modulima",
        "",
        f"Automatski generisana iz `{snapshot_id}` (verzija menija `{ver}`) pomoću `scripts/generate_g5_docs.py --all-groups`.",
        "",
        "| Folder | Opis | Moduli | Formi |",
        "|---|---|---|---:|",
    ]
    total = 0
    for folder, desc, prefixes in groups:
        present = tuple(p for p in prefixes if p in all_modules)
        if not present:
            continue
        written = generate_from_db(db_path, output_root / folder, prefixes=present, overwrite=overwrite)
        results[folder] = written
        total += len(written)
        root_lines.append(f"| [`{folder}`](./{folder}/README.md) | {desc} | `{', '.join(present)}` | {len(written)} |")

    if (output_root / "01-magacin-i-zalihe").is_dir():
        root_lines += [
            "",
            "## Ručno pisani pilot vodiči",
            "",
            "- [`01-magacin-i-zalihe`](./01-magacin-i-zalihe/README.md) — detaljna uputstva za magacin i zalihe (očuvano odvojeno od automatski generisanih foldera).",
        ]

    root_lines += ["", f"**Ukupno automatski dokumentovanih formi:** {total}", ""]
    (output_root / "README.md").write_text("\n".join(root_lines), encoding="utf-8", newline="\n")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description="Auto-generate rich per-module Apollo G5 form docs from SW3 SQLite DB")
    parser.add_argument(
        "--db",
        type=Path,
        default=ROOT / "data" / "private" / "sw3-forms-v2" / "sw3_lookup.sqlite",
        help="Path to unified sw3_lookup.sqlite built by scripts/build_sw3_db.py",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prefix", action="append", default=[], help="3-letter module prefix, e.g. LIT, LIN, CDC, FCM")
    parser.add_argument("--form", action="append", default=[], help="specific form code, e.g. CDC006M004")
    parser.add_argument("--all", action="store_true", help="generate docs for all G5 forms in one folder")
    parser.add_argument(
        "--all-groups",
        action="store_true",
        help="generate docs for all G5 forms grouped by domain folder under --output (preserves manual folders)",
    )
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    if not (args.all or args.all_groups or args.prefix or args.form):
        parser.error("Specify --prefix, --form, --all, or --all-groups")
    if args.all_groups:
        grouped = generate_all_groups(args.db.resolve(), args.output.resolve(), overwrite=args.overwrite)
        total = sum(len(v) for v in grouped.values())
        print(f"Generated {total} enriched G5 form docs across {len(grouped)} module folders in {args.output.resolve()}")
        return
    written = generate_from_db(
        args.db.resolve(),
        args.output.resolve(),
        prefixes=() if args.all else tuple(args.prefix),
        exact_forms=tuple(args.form),
        overwrite=args.overwrite,
    )
    print(f"Generated {len(written)} enriched G5 form docs in {args.output.resolve()}")


if __name__ == "__main__":
    main()
