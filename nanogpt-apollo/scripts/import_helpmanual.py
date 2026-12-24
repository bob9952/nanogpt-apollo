"""Convert Help+Manual XML project (Maps/table_of_contents.xml + Topics/*.xml) into clean Markdown.

Reads the unscrambled UTF-8 XML source directly (avoiding Help+Manual trial-version text
scrambling and PDF extraction/kerning artifacts), skips draft/empty/noise chapters,
deduplicates repeated TOC links, and packs topics into clean per-chapter Markdown files
ready for Apollo RAG indexing.

Usage:
  python scripts/import_helpmanual.py \
    --input "D:\\doc\\dokumentacija v1.0" \
    --output data/inputs/helpmanual-md --overwrite
"""

import argparse
import re
import shutil
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SKIP_CHAPTERS = frozenset(
    {
        "nerasporedjeno",
        "help indeks #01",
        "help indeks #02",
        "help indeks #03",
        "pravila za pisanje dokumentacije g5",
        "mini uputstvo za fpn",
        "promena testnog okruženja",
    }
)
SKIP_ONLY_BUILDS = frozenset({"PRIVREMENO_ISKLJUCI", "DEMO", "TEST", "TEMP_TIMLIDER", "VAGA_TEKO"})
STUB_RE = re.compile(r"^\s*(?:enter topic text here\.?|text scrambling in trial version)", re.I)


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
    return slug[:60] or "poglavlje"


SKIP_BINARY_TAGS = frozenset({"embedded-image", "object", "binary", "video", "script", "style", "draft-comment"})
BASE64_BLOB_RE = re.compile(r"^[A-Za-z0-9+/=]{120,}$")


def _clean_inline(text: str) -> str:
    cleaned = re.sub(r"[ \t\u00a0]+", " ", text).strip()
    if BASE64_BLOB_RE.match(cleaned):
        return ""
    return cleaned


def _render_inline(elem: ET.Element) -> str:
    parts: list[str] = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        tag = child.tag.lower()
        if tag in SKIP_BINARY_TAGS:
            pass
        elif tag == "image":
            caption = (child.findtext("caption") or "").strip()
            if caption:
                parts.append(f" [{caption}] ")
        elif tag == "tab":
            parts.append(" ")
        elif tag == "br":
            parts.append("\n")
        else:
            parts.append(_render_inline(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def _render_table(table_elem: ET.Element) -> list[str]:
    rows: list[list[str]] = []
    for tr in table_elem.findall(".//tr"):
        cells = []
        for td in tr.findall("./td"):
            cell_lines = [_clean_inline(_render_inline(p)) for p in td.findall(".//para")]
            cell = " ".join(c for c in cell_lines if c).replace("|", "/")
            cells.append(cell)
        if any(cells):
            rows.append(cells)
    if not rows:
        return []
    width = max(len(r) for r in rows)
    padded = [r + [""] * (width - len(r)) for r in rows]
    out = [
        "| " + " | ".join(padded[0]) + " |",
        "| " + " | ".join("---" for _ in range(width)) + " |",
    ]
    for r in padded[1:]:
        out.append("| " + " | ".join(r) + " |")
    return out


def render_topic_xml(xml_path: Path, *, breadcrumb: str = "", build: str = "") -> tuple[str, str] | None:
    """Return (title, markdown_body) for a Help+Manual topic XML, or None if stub/empty."""
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError:
        return None

    status = (root.attrib.get("status") or "").strip().lower()
    if status == "under construction":
        return None

    title = _clean_inline(root.findtext("title") or "")
    body = root.find("body")
    if body is None:
        return None

    lines: list[str] = []
    seen_header = False
    for child in body:
        tag = child.tag.lower()
        if tag == "header":
            hdr = _clean_inline(_render_inline(child))
            if hdr and not title:
                title = hdr
            seen_header = True
            continue
        if tag == "para":
            txt = _clean_inline(_render_inline(child))
            if not txt:
                continue
            if STUB_RE.search(txt):
                return None
            # Avoid duplicating the topic title on the very first line right under <header>
            if seen_header and not lines and txt.lower() == title.lower():
                continue
            style = (child.attrib.get("styleclass") or "").lower()
            if style.startswith("heading"):
                lines.append(f"### {txt}")
            else:
                lines.append(txt)
            lines.append("")
        elif tag == "list":
            ltype = (child.attrib.get("type") or "ul").lower()
            idx = 1
            for li in child.findall("li"):
                txt = _clean_inline(_render_inline(li))
                if not txt:
                    continue
                prefix = f"{idx}. " if ltype == "ol" else "- "
                lines.append(prefix + txt)
                idx += 1
            if lines and lines[-1] != "":
                lines.append("")
        elif tag == "table":
            tlines = _render_table(child)
            if tlines:
                lines.extend(tlines)
                lines.append("")

    content = "\n".join(lines).strip()
    if len(content) < 40 or STUB_RE.search(content):
        return None

    title = title or xml_path.stem
    header_lines = [f"## {title}"]
    meta = []
    if breadcrumb:
        meta.append(f"Putanja: {breadcrumb}")
    if build:
        meta.append(f"Obuhvat: `{build}`")
    if meta:
        header_lines.append(f"*{' | '.join(meta)}*")
    header_lines.append("")
    return title, "\n".join(header_lines) + content


def _should_skip_build(build_attr: str) -> bool:
    if not build_attr.strip():
        return False
    tags = {t.strip().upper() for t in build_attr.split(",") if t.strip()}
    return bool(tags) and tags.issubset(SKIP_ONLY_BUILDS)


def convert_helpmanual(
    input_dir: Path,
    output_dir: Path,
    *,
    overwrite: bool = False,
    skip_chapters: frozenset[str] = SKIP_CHAPTERS,
    only_chapter: str | None = None,
    split_children: bool = False,
) -> dict:
    toc_path = input_dir / "Maps" / "table_of_contents.xml"
    topics_dir = input_dir / "Topics"
    if not toc_path.is_file() or not topics_dir.is_dir():
        raise FileNotFoundError(f"Expected Maps/table_of_contents.xml and Topics/ under {input_dir}")

    if output_dir.exists():
        if not overwrite:
            raise ValueError(f"Output directory exists: {output_dir} (pass --overwrite)")
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    # Case-insensitive index of Topics/*.xml
    topic_files = {p.stem.lower(): p for p in topics_dir.glob("*.xml")}
    toc_root = ET.parse(toc_path).getroot()

    seen_hrefs: set[str] = set()
    written_files: list[dict] = []
    skipped_stubs = 0
    skipped_dupes = 0
    skipped_chapters = 0
    chapter_idx = 0
    used_filenames: set[str] = set()

    def walk(node: ET.Element, crumbs: list[str], inherited_build: str, sections: list[str]):
        nonlocal skipped_stubs, skipped_dupes
        cap = _clean_inline(node.findtext("caption") or "")
        node_build = (node.attrib.get("build") or "").strip() or inherited_build
        if _should_skip_build(node_build):
            return
        next_crumbs = [*crumbs, cap] if cap else crumbs
        href = (node.attrib.get("href") or "").strip()
        if href:
            key = href.lower()
            if key in seen_hrefs:
                skipped_dupes += 1
            else:
                xml_file = topic_files.get(key)
                if xml_file is not None:
                    seen_hrefs.add(key)
                    rendered = render_topic_xml(
                        xml_file,
                        breadcrumb=" -> ".join(next_crumbs),
                        build=node_build[:80],
                    )
                    if rendered is None:
                        skipped_stubs += 1
                    else:
                        sections.append(rendered[1])
        for child in node.findall("topicref"):
            walk(child, next_crumbs, node_build, sections)

    top_nodes = list(toc_root.findall("topicref"))
    if only_chapter:
        want = only_chapter.strip().lower()
        matched = [
            n
            for n in top_nodes
            if (_clean_inline(n.findtext("caption") or "") or n.attrib.get("href", "")).lower() == want
        ]
        if not matched:
            raise ValueError(f"Chapter {only_chapter!r} not found in {toc_path}")
        if split_children:
            top_nodes = list(matched[0].findall("topicref"))
        else:
            top_nodes = matched

    for top_ref in top_nodes:
        chap_title = _clean_inline(top_ref.findtext("caption") or "") or top_ref.attrib.get("href", "") or "Poglavlje"
        chap_build = (top_ref.attrib.get("build") or "").strip()
        if not only_chapter and (chap_title.lower() in skip_chapters or _should_skip_build(chap_build)):
            skipped_chapters += 1
            continue

        sections: list[str] = []
        walk(top_ref, [], chap_build, sections)
        if not sections:
            continue

        chapter_idx += 1
        base_slug = f"{chapter_idx:02d}-{slugify(chap_title)}"
        fname = f"{base_slug}.md"
        suffix = 2
        while fname in used_filenames:
            fname = f"{base_slug}-{suffix}.md"
            suffix += 1
        used_filenames.add(fname)

        doc_text = f"# {chap_title}\n\n" + "\n\n---\n\n".join(sections) + "\n"
        out_path = output_dir / fname
        out_path.write_text(doc_text, encoding="utf-8", newline="\n")
        written_files.append(
            {
                "file": fname,
                "chapter": chap_title,
                "topics": len(sections),
                "bytes": out_path.stat().st_size,
            }
        )

    readme_lines = [
        "# Apollo Help+Manual Srpska Dokumentacija (čist XML -> Markdown)",
        "",
        f"Izvor: `{input_dir}` (neizmenjeno, bez trial scrambling-a i PDF artefakata).",
        "",
        "| Fajl | Poglavlje | Tema | Veličina |",
        "|---|---|---:|---:|",
    ]
    for item in written_files:
        readme_lines.append(
            f"| `{item['file']}` | {item['chapter']} | {item['topics']} | {item['bytes'] / 1024:.1f} KB |"
        )
    total_topics = sum(i["topics"] for i in written_files)
    total_kb = sum(i["bytes"] for i in written_files) / 1024
    readme_lines += [
        "",
        f"**Ukupno:** {len(written_files)} fajlova, {total_topics} tema, {total_kb:.1f} KB "
        f"(preskočeno: {skipped_stubs} praznih/stub tema, {skipped_dupes} duplikata, {skipped_chapters} servisnih poglavlja).",
        "",
    ]
    (output_dir / "README.md").write_text("\n".join(readme_lines), encoding="utf-8", newline="\n")

    return {
        "files": len(written_files),
        "topics": total_topics,
        "bytes": sum(i["bytes"] for i in written_files),
        "skipped_stubs": skipped_stubs,
        "skipped_dupes": skipped_dupes,
        "skipped_chapters": skipped_chapters,
        "manifest": written_files,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert Help+Manual XML project to clean per-chapter Markdown")
    parser.add_argument("--input", type=Path, default=Path(r"D:\doc\dokumentacija v1.0"))
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "inputs" / "helpmanual-md")
    parser.add_argument("--only-chapter", default=None, help="Export only this top-level TOC chapter (e.g. 'G5 DOCS')")
    parser.add_argument(
        "--split-children",
        action="store_true",
        help="When --only-chapter is set, emit one Markdown file per direct child module under that chapter",
    )
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    stats = convert_helpmanual(
        args.input.resolve(),
        args.output.resolve(),
        overwrite=args.overwrite,
        only_chapter=args.only_chapter,
        split_children=args.split_children,
    )
    print(
        f"Converted {stats['topics']} Help+Manual topics into {stats['files']} Markdown files "
        f"({stats['bytes'] / 1024:.1f} KB) at {args.output.resolve()} "
        f"[skipped: {stats['skipped_stubs']} stubs, {stats['skipped_dupes']} dupes, {stats['skipped_chapters']} chapters]"
    )


if __name__ == "__main__":
    main()
