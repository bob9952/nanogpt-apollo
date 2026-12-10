"""Build a prepare-ready Apollo G5 (SW3) form corpus plus a SQLite lookup store.

Nothing is hardcoded per installation: versions, menus, forms, blocks and schemas
come from the exported data.

Inputs in --metadata-dir (DataGrip exports, pipe tables or JSON arrays):
  scm004.txt    version tree (ver, ver_p)
  slc011.txt    menu folders (menu, menu_p, ver, lang, dsc)
  slc002.txt    menu items for all forms (menu, menu_p, ver, frm, code1, code2, lang, dsc)
  cdc012.txt    document groups (doc, docgrp, docmode, optional fdc001 columns)
  slc001*.json  SLC001 rows for the forms to include (one or more files)

Inputs in --ddl-dir: one folder per PostgreSQL schema, one .sql file per function.

Outputs in --output:
  source/forms/<form>/overview.md     compact card: menus, blocks, schemas, functions
  source/forms/<form>/layout_<id>.md  resolved SLC001 fields, one file per distinct layout
  source/ddl/<schema>/<function>.sql  verbatim PL/pgSQL (skip with --no-sql-in-corpus)
  sw3_lookup.sqlite                   raw slc001/slc002/cdc012 rows and function source
  sw3_manifest.json                   input/output hashes

SLC001 resolution follows wx_lib3.json_slc001: for each code step, walk the version
chain (current version -> ver_p -> ... -> BASE); the first row found per field wins.
Code steps, in order:
  1. (doc, docmode) from cdc012 where docgrp = menu code1   (CDC006M004 only)
  2. ('610', '1') document template                         (CDC006M004 only)
  3. (code1, code2) from the menu
  4. (code1, '!') and ('!', code2)   partial wildcards; on by default, --no-partial-wildcards
     turns them off. They are not in wx_lib3.json_slc001; keep them only if the frontend
     (TMP_CODE1/TMP_CODE2) applies them.
  5. ('!', '!') default
"""

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

DOC_FORM = "CDC006M004"
FORM_CODE = re.compile(r"^wx_([a-z]{3}\d{3}[a-z]\d{3})(pf?\d+[a-z]*)$")
SHARED_DDL = (("wx_lib3", "json_slc001.sql"), ("wx_lib3", "json_menu_main_inner.sql"))
INPUT_NAMES = {
    "scm004": ("scm004.txt", "scm004.json"),
    "slc011": ("slc011.txt", "slc011-data.txt", "slc011.json"),
    "slc002": ("slc002.txt", "slc002.json", "slc002-cdc006data.txt"),
    "cdc012": ("cdc012.txt", "cdc012_join_fdc001.txt", "cdc012.json"),
}


# ---------- reading ----------


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_pipe_table(path):
    lines = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip().startswith("|")]
    if len(lines) < 2:
        raise ValueError(f"Pipe table has no header/rows: {path}")
    headers, seen = [], {}
    for name in (cell.strip() for cell in lines[0].split("|")[1:-1]):
        seen[name] = seen.get(name, 0) + 1
        headers.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) == len(headers):
            rows.append(dict(zip(headers, cells, strict=False)))
    return rows


def load_json_rows(path):
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(payload, dict) and len(payload) == 1:
        payload = next(iter(payload.values()))
    if not isinstance(payload, list):
        raise ValueError(f"Expected a JSON array of rows: {path}")
    return [{key: "" if value is None else str(value) for key, value in row.items()} for row in payload]


def load_rows(path):
    return load_json_rows(path) if path.suffix.lower() == ".json" else parse_pipe_table(path)


def find_input(metadata_dir, key):
    for name in INPUT_NAMES[key]:
        path = metadata_dir / name
        if path.is_file():
            return path
    raise FileNotFoundError(f"Missing {key} export in {metadata_dir}; expected one of {INPUT_NAMES[key]}")


def code(value):
    """Blank menu codes behave as the '!' wildcard."""
    value = (value or "").strip()
    return value or "!"


# ---------- versions, menus, document groups ----------


def version_chain(ver, parents):
    chain, current = [], ver
    while current and current not in chain:
        chain.append(current)
        current = parents.get(current, "")
    if "BASE" not in chain:
        chain.append("BASE")
    return chain


def breadcrumb(menu_p, chain, lang, folders):
    parts, current, visited = [], menu_p, set()
    while current and current not in visited:
        visited.add(current)
        found = next(
            (folders[key] for ver in chain for key in ((current, ver, lang), (current, ver, "SER")) if key in folders),
            None,
        )
        if not found:
            parts.append(f"{current} [nepoznat roditelj]")
            break
        parts.append(f"{found[0]} ({current})")
        current = found[1]
    return " -> ".join(reversed(parts))


def menu_variants(menus, forms, install_vers, parents):
    """Return (install_ver, chain, menu_row) for every menu entry visible per version.

    With --ver, an installation sees menu rows from its whole version chain and the
    nearest version wins per (menu, code1, code2, lang). Without --ver, every menu row
    is resolved at its own version.
    """
    rows = [row for row in menus if row.get("frm", "").upper() in forms]
    if not install_vers:
        return [(row["ver"], version_chain(row["ver"], parents), row) for row in rows]
    variants = []
    for ver in install_vers:
        chain = version_chain(ver, parents)
        nearest = {}
        for row in rows:
            if row.get("ver") not in chain:
                continue
            key = (row["menu"], code(row.get("code1")), code(row.get("code2")), row.get("lang"))
            if key not in nearest or chain.index(row["ver"]) < chain.index(nearest[key]["ver"]):
                nearest[key] = row
        variants.extend((ver, chain, row) for row in nearest.values())
    return variants


def code_steps(form, code1, code2, docgroups, partial_wildcards):
    steps = []
    if form == DOC_FORM:
        groups = docgroups.get(code1, [])
        if groups:  # wx_lib3.json_slc001 fetches the first cdc012 row for the group
            steps.append(("doc_docmode", groups[0]["doc"], groups[0]["docmode"]))
        steps.append(("template_610_1", "610", "1"))
    steps.append(("menu_codes", code1, code2))
    if partial_wildcards:
        steps.extend([("code1_wildcard", code1, "!"), ("code2_wildcard", "!", code2)])
    steps.append(("default", "!", "!"))
    unique, seen = [], set()
    for step in steps:
        if step[1:] not in seen:
            seen.add(step[1:])
            unique.append(step)
    return unique


# ---------- SLC001 resolution ----------


def index_slc001(rows):
    index = {}
    for row in rows:
        key = (
            row.get("frm", "").lower(),
            row.get("lang", ""),
            row.get("ver", ""),
            code(row.get("code1")),
            code(row.get("code2")),
        )
        index.setdefault(key, []).append(row)
    return index


def number(value):
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return 9999.0


def resolve_fields(index, block, lang, chain, steps):
    resolved = {}
    for label, code1, code2 in steps:
        for ver in chain:
            for row in index.get((block, lang, ver, code1, code2), ()):
                resolved.setdefault(row.get("field", ""), (label, row))
    return sorted(
        resolved.values(),
        key=lambda item: (number(item[1].get("y")), number(item[1].get("x")), item[1].get("field", "")),
    )


def field_line(label, row):
    text = (row.get("value") or row.get("ttip") or "").replace("\n", " ").strip()
    parts = [f"- `{row.get('field')}`", f'"{text}"' if text else "(bez oznake)"]
    for name in ("item_type", "datatype", "lov1"):
        if row.get(name):
            parts.append(f"{name}=`{row[name]}`")
    hint = (row.get("hint") or "").replace("\n", " ").strip()
    if hint:
        parts.append(f'hint="{hint}"')
    parts.append(
        f"izvor=`ver={row.get('ver')} code1={code(row.get('code1'))} code2={code(row.get('code2'))} ({label})`"
    )
    return " | ".join(parts)


# ---------- output ----------


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def write_table(conn, name, rows):
    columns = sorted({key for row in rows for key in row})
    if not columns:
        return
    quoted = ", ".join(f'"{column}" TEXT' for column in columns)
    conn.execute(f'CREATE TABLE "{name}" ({quoted})')
    placeholders = ", ".join("?" for _ in columns)
    conn.executemany(
        f'INSERT INTO "{name}" VALUES ({placeholders})', [[row.get(column, "") for column in columns] for row in rows]
    )


def form_blocks(slc001_rows):
    blocks = {}
    for row in slc001_rows:
        match = FORM_CODE.match(row.get("frm", "").lower())
        if match:
            blocks.setdefault(match.group(1).upper(), set()).add(match.group(0))
    return {form: sorted(names) for form, names in blocks.items()}


def form_schemas(ddl_dir, form):
    return sorted(path for path in ddl_dir.glob(f"p_wx_{form.lower()}*") if path.is_dir())


def build(
    metadata_dir,
    ddl_dir,
    output_dir,
    forms=(),
    install_vers=(),
    langs=("SER", "EN"),
    partial_wildcards=True,
    sql_in_corpus=True,
    max_menus=10,
    overwrite=False,
    snapshot_id="sw3_07122026",
):
    if output_dir.exists():
        if not overwrite:
            raise ValueError(f"Output directory already exists: {output_dir} (pass --overwrite to replace)")
        shutil.rmtree(output_dir)
    inputs = {key: find_input(metadata_dir, key) for key in INPUT_NAMES}
    slc001_files = sorted(metadata_dir.glob("slc001*.json"))
    if not slc001_files:
        raise FileNotFoundError(f"No slc001*.json export in {metadata_dir}")

    parents = {row["ver"]: row.get("ver_p", "") for row in load_rows(inputs["scm004"]) if row.get("ver")}
    folders = {
        (row["menu"], row["ver"], row["lang"]): (row["dsc"], row["menu_p"])
        for row in load_rows(inputs["slc011"])
        if row.get("menu")
    }
    menus = load_rows(inputs["slc002"])
    cdc012 = load_rows(inputs["cdc012"])
    docgroups = {}
    for row in cdc012:
        docgroups.setdefault(row.get("docgrp", ""), []).append(row)
    slc001 = [row for path in slc001_files for row in load_json_rows(path)]
    index = index_slc001(slc001)

    blocks_by_form = form_blocks(slc001)
    selected = sorted({form.upper() for form in forms} or set(blocks_by_form))
    missing = [form for form in selected if form not in blocks_by_form]
    if missing:
        raise ValueError(f"No SLC001 blocks exported for: {', '.join(missing)}")

    source = output_dir / "source"
    source.mkdir(parents=True)
    conn = sqlite3.connect(output_dir / "sw3_lookup.sqlite")
    write_table(conn, "slc001", slc001)
    write_table(conn, "slc002", menus)
    write_table(conn, "cdc012", cdc012)
    functions = []
    resolved_menus = []

    variants = menu_variants(menus, set(selected), install_vers, parents)
    for form in selected:
        blocks = blocks_by_form[form]
        layouts = {}  # signature -> {"fields": ..., "menus": [...]}
        form_variants = [item for item in variants if item[2]["frm"].upper() == form]
        if not form_variants:  # no menu entry: resolve the default ('!', '!') layout
            ver = install_vers[0] if install_vers else "BASE"
            form_variants = [
                (ver, version_chain(ver, parents), {"menu": "(bez menija)", "ver": ver, "frm": form, "menu_p": ""})
            ]
        for install_ver, chain, row in form_variants:
            code1, code2 = code(row.get("code1")), code(row.get("code2"))
            steps = code_steps(form, code1, code2, docgroups, partial_wildcards)
            fields = {
                (block, lang): resolve_fields(index, block, lang, chain, steps) for block in blocks for lang in langs
            }
            signature = hashlib.sha256(
                json.dumps(
                    [
                        (
                            block,
                            lang,
                            label,
                            r.get("field"),
                            r.get("ver"),
                            r.get("code1"),
                            r.get("code2"),
                            r.get("attrib"),
                        )
                        for (block, lang), entries in sorted(fields.items())
                        for label, r in entries
                    ],
                    ensure_ascii=False,
                ).encode()
            ).hexdigest()[:10]
            layout = layouts.setdefault(signature, {"fields": fields, "steps": steps, "chain": chain, "menus": []})
            title = row.get("dsc_2") or row.get("dsc") or ""
            layout["menus"].append(
                {
                    "install_ver": install_ver,
                    "menu": row["menu"],
                    "ver": row["ver"],
                    "lang": row.get("lang", ""),
                    "code1": code1,
                    "code2": code2,
                    "title": title,
                    "path": breadcrumb(row.get("menu_p", ""), chain, row.get("lang") or "SER", folders) or "-",
                }
            )

        for signature, layout in layouts.items():
            for m in layout["menus"]:
                resolved_menus.append({"form": form, "layout": signature, **m})
            # Deduplicate by (menu, code1, code2), preferring SER over EN/other languages
            deduped = {}
            for m in layout["menus"]:
                mkey = (m["menu"], m["code1"], m["code2"])
                if mkey not in deduped or (deduped[mkey]["lang"] != "SER" and m["lang"] == "SER"):
                    deduped[mkey] = m
            shown_menus = list(deduped.values())
            first = shown_menus[0]
            steps_text = " -> ".join(f"({c1}, {c2})" for _, c1, c2 in layout["steps"])
            lines = [
                f"# Forma `{form}` raspored `{signature}`: {first['title']}",
                "",
                f"Izvoz `{snapshot_id}`. Redosled koda: {steps_text}; " f"verzije: `{' -> '.join(layout['chain'])}`.",
                "",
                "## Meni stavke koje otvaraju ovaj raspored",
                "",
            ]
            capped = shown_menus[:max_menus] if max_menus > 0 else shown_menus
            lines += [
                f"- `{m['menu']}` ver=`{m['ver']}` code1=`{m['code1']}` code2=`{m['code2']}` "
                f"lang=`{m['lang']}`: {m['path']} -> **{m['title']}**"
                for m in capped
            ]
            if len(shown_menus) > len(capped):
                lines.append(
                    f"- ... i još {len(shown_menus) - len(capped)} meni stavki u `sw3_lookup.sqlite` (tabela `resolved_menus`)."
                )
            for (block, lang), entries in sorted(layout["fields"].items()):
                active = [(label, r) for label, r in entries if r.get("attrib") != "-"]
                hidden = [r.get("field") for _, r in entries if r.get("attrib") == "-"]
                if not active:
                    continue
                lines += ["", f"## Blok `{block}` (`lang={lang}`, polja={len(active)})", ""]
                lines += [field_line(label, r) for label, r in active]
                if hidden:
                    lines += ["", "Skrivena polja (`attrib='-'`): " + ", ".join(f"`{name}`" for name in hidden)]
            write_text(source / "forms" / form.lower() / f"layout_{signature}.md", "\n".join(lines) + "\n")

        schema_lines = []
        for schema_dir in form_schemas(ddl_dir, form):
            names = []
            for sql_file in sorted(schema_dir.glob("*.sql")):
                text = sql_file.read_text(encoding="utf-8", errors="replace")
                functions.append(
                    {
                        "schema": schema_dir.name,
                        "name": sql_file.stem,
                        "form": form,
                        "path": f"{schema_dir.name}/{sql_file.name}",
                        "sql": text,
                    }
                )
                names.append(sql_file.stem)
                if sql_in_corpus:
                    target = source / "ddl" / schema_dir.name / sql_file.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(sql_file, target)
            role = "master (when_new_form_instance)" if schema_dir.name.endswith("pf1") else "blok"
            schema_lines.append(f"- `{schema_dir.name}` ({role}): " + ", ".join(f"`{n}`" for n in names))

        titles = sorted({m["title"] for layout in layouts.values() for m in layout["menus"] if m["title"]})
        shown_titles = titles[:max_menus] if max_menus > 0 else titles
        title_summary = "; ".join(shown_titles) or "nema meni stavki u slc002"
        if len(titles) > len(shown_titles):
            title_summary += f" (i još {len(titles) - len(shown_titles)} u sw3_lookup.sqlite)"
        overview = [
            f"# Forma `{form}` (G5 Webix `wx_{form.lower()}`)",
            "",
            f"Izvoz `{snapshot_id}`. Nazivi u meniju: {title_summary}.",
            "",
            "- Blokovi: " + ", ".join(f"`{b}`" for b in blocks),
            "- Rasporedi polja: " + (", ".join(f"`layout_{s}`" for s in layouts) or "nema"),
            "",
            "## PostgreSQL šeme i funkcije",
            "",
        ] + (schema_lines or ["- nema izvezenih šema"])
        write_text(source / "forms" / form.lower() / "overview.md", "\n".join(overview) + "\n")

    for schema, filename in SHARED_DDL:
        sql_file = ddl_dir / schema / filename
        if sql_file.is_file():
            functions.append(
                {
                    "schema": schema,
                    "name": sql_file.stem,
                    "form": "",
                    "path": f"{schema}/{filename}",
                    "sql": sql_file.read_text(encoding="utf-8", errors="replace"),
                }
            )
            if sql_in_corpus:
                target = source / "ddl" / schema / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(sql_file, target)
    write_table(conn, "functions", functions)
    write_table(conn, "resolved_menus", resolved_menus)
    conn.commit()
    conn.close()

    generated = sorted(path for path in source.rglob("*") if path.is_file())
    manifest = {
        "snapshot_id": snapshot_id,
        "built_at": datetime.now(UTC).isoformat(),
        "forms": selected,
        "install_versions": list(install_vers) or "each menu row at its own version",
        "languages": list(langs),
        "partial_wildcards": partial_wildcards,
        "sql_in_corpus": sql_in_corpus,
        "inputs": {path.name: sha256_file(path) for path in [*inputs.values(), *slc001_files]},
        "functions": len(functions),
        "files": [
            {"path": path.relative_to(source).as_posix(), "bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in generated
        ],
    }
    write_text(output_dir / "sw3_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Build Apollo SW3 form corpus and SQLite lookup store")
    parser.add_argument("--metadata-dir", type=Path, default=root / "docs" / "slc001-data")
    parser.add_argument("--ddl-dir", type=Path, default=Path(r"D:\ddl_exports\sw3_07122026"))
    parser.add_argument("--output", type=Path, default=root / "data" / "private" / "sw3-forms-v2")
    parser.add_argument(
        "--form", action="append", default=[], help="form code, e.g. FCM012M001; default: all in slc001*.json"
    )
    parser.add_argument(
        "--ver", action="append", default=[], help="installation version, e.g. POSTACG; default: each menu row's own"
    )
    parser.add_argument("--lang", action="append", default=[], help="default: SER and EN")
    parser.add_argument("--no-partial-wildcards", action="store_true", help="skip (code1,'!') and ('!',code2)")
    parser.add_argument("--no-sql-in-corpus", action="store_true", help="keep PL/pgSQL only in sw3_lookup.sqlite")
    parser.add_argument(
        "--max-menus",
        type=int,
        default=10,
        help="max menu lines per layout Markdown file (0 = unlimited; full list in sw3_lookup.sqlite)",
    )
    parser.add_argument("--overwrite", action="store_true", help="replace existing --output directory")
    parser.add_argument("--snapshot-id", default="sw3_07122026")
    args = parser.parse_args(argv)
    manifest = build(
        args.metadata_dir.resolve(),
        args.ddl_dir.resolve(),
        args.output.resolve(),
        forms=args.form,
        install_vers=args.ver,
        langs=tuple(args.lang or ("SER", "EN")),
        partial_wildcards=not args.no_partial_wildcards,
        sql_in_corpus=not args.no_sql_in_corpus,
        max_menus=args.max_menus,
        overwrite=args.overwrite,
        snapshot_id=args.snapshot_id,
    )
    print(
        f"Built {args.output.resolve()}: {len(manifest['forms'])} forms, "
        f"{len(manifest['files'])} corpus files, {manifest['functions']} functions in sw3_lookup.sqlite"
    )


if __name__ == "__main__":
    main()
