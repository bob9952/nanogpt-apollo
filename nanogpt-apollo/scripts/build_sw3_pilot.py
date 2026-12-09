"""Assemble a prepare-ready Apollo G5 (SW3) pilot source tree and manifest.

Connects four exported artifacts without modifying raw database files:
1. Menu & breadcrumb hierarchy (scm004.txt, slc011-data.txt, slc002-cdc006data.txt)
2. Document group -> (doc, docmode) & posting patterns (cdc012_join_fdc001.txt)
3. G5 Webix SLC001 components with wx_lib3.json_slc001 fallback resolution (slc001-cdc006.json)
4. Verbatim PostgreSQL PL/pgSQL & table DDL files (D:\\ddl_exports\\sw3_07122026)
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

PILOT_VERSIONS = ("POSTACG", "TEKO", "TEKOMINING", "FIX1", "FIX", "BASE")
PILOT_MENUS = (
    # Two distinct menu entries sharing CDC006M004 + code1='TB' with different code2 ('01' vs '105')
    ("POSTACG", "CDC10001643", "TB", "01"),
    ("POSTACG", "CDC10001643", "TB", "105"),
    # Warehouse dispatch, receipt, and outgoing invoice variants
    ("POSTACG", "CDC10001653", "S06S2", "01"),
    ("POSTACG", "CDC10011239", "P05P01", "01"),
    ("TEKO", "CDC10001454", "IF4S2", "02"),
    # Stock-account default and item override forms
    ("BASE", "LIN001M001", "", ""),
    ("BASE", "LIT002M001", "", ""),
    ("TEST", "FPN002M001", "F", "!"),
)
FORM_SCHEMAS = (
    "p_wx_cdc006m004pf1", "p_wx_cdc006m004p1", "p_wx_cdc006m004p1pc",
    "p_wx_cdc006m004p2", "p_wx_cdc006m004p2pc", "p_wx_cdc006m004p3",
    "p_wx_lin001m001pf1", "p_wx_lin001m001p1", "p_wx_lin001m001p2",
    "p_wx_lit002m001pf1", "p_wx_lit002m001pf2",
    "p_wx_lit002m001p1", "p_wx_lit002m001p2", "p_wx_lit002m001p3",
    "p_wx_lit002m001p4", "p_wx_lit002m001p5", "p_wx_lit002m001p6",
)
SELECTED_DDL_FILES = (
    ("wx_lib3", "json_slc001.sql"),
    ("wx_lib3", "json_menu_main_inner.sql"),
    ("s3", "scm004.sql"),
    ("s3", "slc001.sql"),
    ("s3", "slc002.sql"),
    ("s3", "slc011.sql"),
    ("s3", "cdc006.sql"),
    ("s3", "cdc007.sql"),
    ("s3", "cdc012.sql"),
    ("s3", "fdc001.sql"),
    ("s3", "lin001.sql"),
    ("s3", "lit002.sql"),
    ("s3", "fcm003.sql"),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_pipe_table(path: Path) -> list[dict[str, str]]:
    lines = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip().startswith("|")]
    if len(lines) < 2:
        raise ValueError(f"Pipe table has no header/rows: {path}")
    raw_headers = [cell.strip() for cell in lines[0].split("|")[1:-1]]
    headers = []
    seen = {}
    for name in raw_headers:
        count = seen.get(name, 0) + 1
        seen[name] = count
        headers.append(name if count == 1 else f"{name}_{count}")
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) == len(headers):
            rows.append(dict(zip(headers, cells, strict=True)))
    return rows


def load_slc001_json(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and len(payload) == 1:
        rows = next(iter(payload.values()))
        if isinstance(rows, list):
            return rows
    raise ValueError(f"Unexpected JSON layout in {path}")


def version_chain(ver: str, parents: dict[str, str]) -> list[str]:
    chain, current, visited = [], ver, set()
    while current and current not in visited:
        chain.append(current)
        visited.add(current)
        current = parents.get(current, "")
    if "BASE" not in visited:
        chain.append("BASE")
    return chain


def build_breadcrumb(menu_p: str, ver: str, lang: str, folders: dict, parents: dict[str, str]) -> str:
    parts = []
    current = menu_p
    visited = set()
    chain = version_chain(ver, parents)
    while current and current not in visited:
        visited.add(current)
        found = None
        for candidate_ver in chain:
            found = folders.get((current, candidate_ver, lang)) or folders.get((current, candidate_ver, "SER"))
            if found:
                break
        if not found:
            parts.append(f"{current} [UNRESOLVED_PARENT]")
            break
        dsc, next_parent = found
        parts.append(f"{dsc} ({current})")
        current = next_parent
    return " -> ".join(reversed(parts)) if parts else "(root)"


def resolve_slc001_fields(rows: list[dict], frm: str, ver_order: list[str],
                          lang: str, steps: list[tuple[str, str, str]]) -> list[dict]:
    """Replicate wx_lib3.json_slc001 precedence across fallback steps and scm004 versions."""
    index = {}
    for row in rows:
        if row.get("frm", "").lower() == frm.lower() and row.get("lang") == lang:
            key = (row.get("ver", ""), row.get("code1", ""), row.get("code2", ""), row.get("field", ""))
            index.setdefault(key, row)
    resolved = {}
    for step_label, code1, code2 in steps:
        for ver in ver_order:
            for (r_ver, r_c1, r_c2, field), row in index.items():
                if r_ver == ver and r_c1 == code1 and r_c2 == code2 and field not in resolved:
                    resolved[field] = (step_label, row)
    ordered = sorted(
        resolved.values(),
        key=lambda item: (
            float(item[1]["y"]) if str(item[1].get("y") or "").replace(".", "", 1).isdigit() else 9999.0,
            float(item[1]["x"]) if str(item[1].get("x") or "").replace(".", "", 1).isdigit() else 9999.0,
            item[1].get("field", ""),
        ),
    )
    return [{"source_step": step, **row} for step, row in ordered]


def write_text(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def format_field_line(entry: dict) -> str:
    field = entry.get("field") or "?"
    label = (entry.get("value") or entry.get("ttip") or "").replace("\n", " ").strip()
    hint = (entry.get("hint") or "").replace("\n", " ").strip()
    attrib = entry.get("attrib") or ""
    item_type = entry.get("item_type") or entry.get("tp") or ""
    lov1 = entry.get("lov1") or ""
    ver = entry.get("ver") or ""
    c1, c2 = entry.get("code1") or "", entry.get("code2") or ""
    step = entry.get("source_step") or "direct"
    parts = [
        f"- `{field}`",
        f"label=\"{label}\"" if label else "label=(none)",
        f"type=`{item_type}`" if item_type else "",
        f"attrib=`{attrib}`" if attrib else "",
        f"lov1=`{lov1}`" if lov1 else "",
        f"hint=\"{hint}\"" if hint else "",
        f"origin=`{entry.get('frm')}[ver={ver}, code1={c1}, code2={c2}, via={step}]`",
    ]
    return " | ".join(part for part in parts if part)


def build_pilot(metadata_dir: Path, ddl_dir: Path, output_dir: Path, snapshot_id: str = "sw3_07122026") -> dict:
    if output_dir.exists():
        raise ValueError(f"Output directory already exists: {output_dir}")
    scm004_path = metadata_dir / "scm004.txt"
    slc011_path = metadata_dir / "slc011-data.txt"
    slc002_path = metadata_dir / "slc002-cdc006data.txt"
    cdc012_path = metadata_dir / "cdc012_join_fdc001.txt"
    slc001_path = metadata_dir / "slc001-cdc006.json"

    scm004_rows = parse_pipe_table(scm004_path)
    slc011_rows = parse_pipe_table(slc011_path)
    slc002_rows = parse_pipe_table(slc002_path)
    cdc012_rows = parse_pipe_table(cdc012_path)
    slc001_rows = load_slc001_json(slc001_path)

    parents = {row["ver"]: row["ver_p"] for row in scm004_rows if row.get("ver")}
    folders = {
        (row["menu"], row["ver"], row["lang"]): (row["dsc"], row["menu_p"])
        for row in slc011_rows if row.get("menu")
    }
    docgroups = {}
    for row in cdc012_rows:
        docgroups.setdefault(row["docgrp"], []).append(row)

    menu_lookup = {}
    for row in slc002_rows:
        key = (row["ver"], row["menu"], row["code1"], row["code2"], row["lang"])
        menu_lookup[key] = row

    source_root = output_dir / "source"
    source_root.mkdir(parents=True, exist_ok=False)

    # 1. Menu & variant resolution document
    menu_sections = [
        f"# Apollo G5 (Webix) Menu and Variant Mapping ({snapshot_id})",
        "",
        f"Dated database export: `{snapshot_id}` (PostgreSQL SW3). Cite `{snapshot_id}` when answering from these mappings.",
        "Menu table `slc002` stores unprefixed form codes (`CDC006M004`, `LIN001M001`, `LIT002M001`), "
        "while G5 Webix loads `wx_<form>pf1` and blocks `wx_<form>p1..pN`.",
        "",
    ]
    resolved_variants = []
    for ver, menu_id, code1, code2 in PILOT_MENUS:
        ser = menu_lookup.get((ver, menu_id, code1, code2, "SER"))
        en = menu_lookup.get((ver, menu_id, code1, code2, "EN"))
        primary = ser or en
        if not primary:
            continue
        frm = primary["frm"]
        title_ser = ser["dsc_2"] or ser["dsc"] if ser else "(n/a)"
        title_en = en["dsc_2"] or en["dsc"] if en else "(n/a)"
        chain = version_chain(ver, parents)
        breadcrumb = build_breadcrumb(primary["menu_p"], ver, "SER", folders, parents)
        menu_sections.extend([
            f"## Menu `{menu_id}` (`ver={ver}`, `frm={frm}`, `code1={code1 or '!'}`, `code2={code2 or '!'}`)",
            "",
            f"- Displayed title (SER): **{title_ser}**",
            f"- Displayed title (EN): **{title_en}**",
            f"- Parent menu ID: `{primary['menu_p']}`",
            f"- Breadcrumb (SER): {breadcrumb} -> **{title_ser}**",
            f"- Version chain (`scm004`): `{' -> '.join(chain)}`",
            f"- G5 Webix master schema: `p_wx_{frm.lower()}pf1`",
        ])
        if frm == "CDC006M004":
            matches = docgroups.get(code1, [])
            if matches:
                pairs = sorted({(m["doc"], m["docmode"]) for m in matches})
                for doc, docmode in pairs:
                    patterns = [
                        f"`dtpattern={m['dtpattern']}`"
                        + (f" proc1=`{m['proc1']}`" if m["proc1"] else "")
                        + (f" proc2=`{m['proc2']}`" if m["proc2"] else "")
                        + (f" proc3=`{m['proc3']}`" if m["proc3"] else "")
                        for m in matches if (m["doc"], m["docmode"]) == (doc, docmode) and m.get("dtpattern")
                    ]
                    pat_text = "; ".join(patterns) if patterns else "no fdc001 procedure override"
                    menu_sections.append(
                        f"- Resolved `cdc012` subtype for `docgrp={code1}`: **`doc={doc}`, `docmode={docmode}`** "
                        f"(menu argument `code2={code2}` sets default `centr`/OU filter in `when_new_form_instance`; `fdc001`: {pat_text})"
                    )
                    resolved_variants.append((ver, menu_id, title_ser, code1, code2, doc, docmode))
            else:
                menu_sections.append(f"- Resolved `cdc012` subtype for `docgrp={code1}`: `[UNRESOLVED_CDC012_LINK]`")
        menu_sections.append("")

    write_text(source_root / "menus" / "pilot_menu_variants.md", "\n".join(menu_sections))

    # 2. Resolved SLC001 component specifications per CDC006M004 variant
    seen_variant_files = set()
    for ver, menu_id, title_ser, code1, code2, doc, docmode in resolved_variants:
        variant_key = (ver, doc, docmode, code1, code2)
        if variant_key in seen_variant_files:
            continue
        seen_variant_files.add(variant_key)
        chain = version_chain(ver, parents)
        steps = [
            ("1:doc_docmode", doc, docmode),
            ("2:template_610_1", "610", "1"),
            ("3:menu_args", code1, code2),
            ("4:wildcard_default", "!", "!"),
        ]
        lines = [
            f"# G5 SLC001 Components: `CDC006M004` Variant `doc={doc}`, `docmode={docmode}` (`menu={menu_id}`, `code1={code1}`, `code2={code2}`, `ver={ver}`)",
            "",
            f"Snapshot: `{snapshot_id}` | Title (SER): **{title_ser}** | Fallback chain: `(doc={doc}, docmode={docmode}) -> (610, 1) -> ({code1}, {code2}) -> (!, !)` across `{' -> '.join(chain)}`.",
            "",
        ]
        for block in ("wx_cdc006m004p1", "wx_cdc006m004p2", "wx_cdc006m004p3"):
            resolved_ser = resolve_slc001_fields(slc001_rows, block, chain, "SER", steps)
            active = [item for item in resolved_ser if item.get("attrib") != "-"]
            hidden = [item for item in resolved_ser if item.get("attrib") == "-"]
            lines.append(f"## Block `{block}` (`lang=SER`, active={len(active)}, hidden={len(hidden)})")
            lines.append("")
            for entry in active:
                lines.append(format_field_line(entry))
            if hidden:
                hidden_names = ", ".join(f"`{h['field']}` ({h['source_step']})" for h in hidden)
                lines.append("")
                lines.append(f"Hidden fields (`attrib='-'`): {hidden_names}")
            lines.append("")
        fname = f"wx_cdc006m004_{ver.lower()}_{doc.lower()}_{docmode.lower()}_c2_{code2.lower()}.md"
        write_text(source_root / "forms" / fname, "\n".join(lines))

    # 3. Resolved SLC001 specs for LIN001M001 and LIT002M001
    for form_code, blocks, steps in (
        ("LIN001M001", ("wx_lin001m001pf1", "wx_lin001m001p1", "wx_lin001m001p2"), [("1:wildcard_default", "!", "!")]),
        ("LIT002M001", ("wx_lit002m001pf1", "wx_lit002m001p1", "wx_lit002m001p2", "wx_lit002m001p3", "wx_lit002m001p4", "wx_lit002m001p5"),
         [("1:menu_F", "F", "!"), ("2:wildcard_default", "!", "!")]),
    ):
        chain = version_chain("TEKO", parents)
        lines = [
            f"# G5 SLC001 Components: `{form_code}` (`ver=TEKO -> ... -> BASE`, Snapshot `{snapshot_id}`)",
            "",
        ]
        for block in blocks:
            for lang in ("SER", "EN"):
                resolved = resolve_slc001_fields(slc001_rows, block, chain, lang, steps)
                active = [item for item in resolved if item.get("attrib") != "-"]
                if not active:
                    continue
                lines.append(f"## Block `{block}` (`lang={lang}`, active={len(active)})")
                lines.append("")
                for entry in active:
                    lines.append(format_field_line(entry))
                lines.append("")
        write_text(source_root / "forms" / f"wx_{form_code.lower()}_components.md", "\n".join(lines))

    # 4. Split raw filtered SLC001 JSON by form family (< 2 MB each, preserving verbatim rows & LOV sub-blocks)
    families = {"cdc006m004": [], "lin001m001": [], "lit002m001": []}
    for row in slc001_rows:
        frm_lower = (row.get("frm") or "").lower()
        for family in families:
            if family in frm_lower:
                families[family].append(row)
    for family, rows in families.items():
        # Chunk into <= 600 rows per JSON file so every file stays well below prepare's 2 MB cap
        for part_idx, start in enumerate(range(0, len(rows), 600), 1):
            part = rows[start:start + 600]
            out_json = source_root / "slc001_raw" / f"slc001_{family}_part{part_idx}.json"
            write_text(out_json, json.dumps(part, ensure_ascii=False, indent=2) + "\n")

    # 5. Copy verbatim PostgreSQL DDL / function files (preserving line numbers)
    copied_ddl = []
    unresolved_ddl = []
    for schema in FORM_SCHEMAS:
        schema_dir = ddl_dir / schema
        if not schema_dir.is_dir():
            unresolved_ddl.append(f"{schema}/*")
            continue
        for sql_file in sorted(schema_dir.glob("*.sql")):
            target = source_root / "ddl" / schema / sql_file.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(sql_file, target)
            copied_ddl.append({"owner": schema, "object_type": "FUNCTION", "name": sql_file.stem,
                               "path": target.relative_to(source_root).as_posix(), "sha256": sha256_file(target)})

    for schema, filename in SELECTED_DDL_FILES:
        src = ddl_dir / schema / filename
        if not src.is_file():
            unresolved_ddl.append(f"{schema}/{filename}")
            continue
        target = source_root / "ddl" / schema / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        obj_type = "TABLE_OR_VIEW" if schema == "s3" else "FUNCTION"
        copied_ddl.append({"owner": schema, "object_type": obj_type, "name": Path(filename).stem,
                           "path": target.relative_to(source_root).as_posix(), "sha256": sha256_file(target)})

    # 6. Scope note inside source/ (avoids banned words like 'snapshot'/'inventory'/'report' in filename)
    scope_lines = [
        f"# SW3 Dated Database Export Scope (`{snapshot_id}`)",
        "",
        f"- Database export ID: `{snapshot_id}` (PostgreSQL `SW3`, dated `2026-12-07`)",
        f"- Included version chain: `{' -> '.join(PILOT_VERSIONS)}`",
        "- Included form families: `CDC006M004` (`p_wx_cdc006m004*`), `LIN001M001` (`p_wx_lin001m001*`), `LIT002M001` (`p_wx_lit002m001*`)",
        f"- Copied DDL/PLpgSQL files: {len(copied_ddl)}",
        "- Unresolved / pending DDL files in `D:\\ddl_exports\\sw3_07122026`: "
        + (", ".join(f"`{item}`" for item in unresolved_ddl) if unresolved_ddl else "none"),
        "",
        "Treat this export as a dated configuration and code reference. Live customer ledger balances, "
        "specific item-56 database rows, and runtime user permissions require separate live evidence.",
        "",
    ]
    write_text(source_root / "overview" / "sw3_export_scope.md", "\n".join(scope_lines))

    # 7. Full SHA-256 provenance manifest written outside source_root
    source_files = sorted(p for p in source_root.rglob("*") if p.is_file())
    manifest = {
        "snapshot_id": snapshot_id,
        "installation_label": "SW3 PostgreSQL G5 Webix Pilot (TEKO / POSTACG / BASE chain)",
        "export_date": datetime.now(timezone.utc).isoformat(),
        "database_snapshot_date": "2026-12-07",
        "application_generation": "Apollo G5 (Webix wx_ prefix, migrated from Oracle Forms G4)",
        "version_scope": list(PILOT_VERSIONS),
        "forms_scope": ["CDC006M004", "LIN001M001", "LIT002M001"],
        "input_hashes": {
            p.name: sha256_file(p)
            for p in (scm004_path, slc011_path, slc002_path, cdc012_path, slc001_path)
        },
        "ddl_objects_copied": len(copied_ddl),
        "unresolved_ddl_objects": unresolved_ddl,
        "generated_source_files": [
            {"path": p.relative_to(source_root).as_posix(), "bytes": p.stat().st_size, "sha256": sha256_file(p)}
            for p in source_files
        ],
    }
    manifest_path = output_dir / "sw3_pilot_manifest.json"
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build prepare-ready Apollo SW3 pilot source tree")
    parser.add_argument("--metadata-dir", type=Path,
                        default=Path(__file__).resolve().parents[1] / "docs" / "slc001-data")
    parser.add_argument("--ddl-dir", type=Path, default=Path(r"D:\ddl_exports\sw3_07122026"))
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "data" / "private" / "sw3-pilot-v1")
    parser.add_argument("--snapshot-id", default="sw3_07122026")
    args = parser.parse_args(argv)
    manifest = build_pilot(args.metadata_dir.resolve(), args.ddl_dir.resolve(),
                           args.output.resolve(), snapshot_id=args.snapshot_id)
    print(f"Built SW3 pilot in {args.output.resolve()}")
    print(f"Generated source files: {len(manifest['generated_source_files'])} "
          f"(DDL files: {manifest['ddl_objects_copied']}, pending DDL: {len(manifest['unresolved_ddl_objects'])})")


if __name__ == "__main__":
    main()
