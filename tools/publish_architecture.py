"""Yazılım mimarisi raporunun Markdown kaynağından ders PDF'ini ve çevrimdışı okuma sayfasını üretir.

    python tools/publish_architecture.py                 # PDF + docs/calisma-alani/mimari.html
    python tools/publish_architecture.py --site-only     # yalnız mimari.html
    python tools/publish_architecture.py --html-out x.html   # baskı HTML'i, PDF yok

Şekil yolları ve bağlantılar docs/ klasörüne göre yazılır (ör. mimari/sekiller/A01.svg).
"""

import argparse
import os
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publish_common import (IMAGE, TABLE_RULE, browser_path, check_sequences, esc, finish_pdf,  # noqa: E402
                            heading_id, inline, print_document, print_pdf, print_style, render_markdown,
                            split_blocks, table_cells)


ROOT = Path(__file__).resolve().parents[1]
SVG_NS = "{http://www.w3.org/2000/svg}"
SOURCE_NAME = "04-yazilim-mimarisi-ve-araclar.md"
TITLE = "VocalScope · Software Architecture and Development Tools Report"
AUTHOR = "Sude Yıldırım, Yasin Taha Eker"
SUBJECT = "Phase 4 · Software Architecture and Development Tools"
EDITION = re.compile(r"^\*\*(Phase 4 · .+?)\*\*", re.MULTILINE)
# Tables with this many columns print at 11 pt; all other text stays Times 12 pt.
DENSE_COLUMNS = 5


class Project:
    """File locations; ``root`` is the repository (or a test copy of it)."""

    def __init__(self, root, source=None, pdf=None):
        self.root = Path(root)
        self.docs = self.root / "docs"
        self.source = Path(source) if source else self.docs / SOURCE_NAME
        self.pdf = Path(pdf) if pdf else self.docs / (Path(SOURCE_NAME).stem + ".pdf")
        self.site = self.docs / "calisma-alani"


# ---------------------------------------------------------------------------
# Kaynağı okuma
# ---------------------------------------------------------------------------

def plain(text):
    """Heading or cell text without Markdown marks, as it appears in the PDF."""
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.replace("**", "").replace("*", "")


def parse_source(project):
    if not project.source.is_file():
        raise ValueError(f"Kaynak bulunamadı: {project.source}")
    text = project.source.read_text(encoding="utf-8").replace("\r\n", "\n")
    errors = check_sequences(text)
    if errors:
        raise ValueError("Şekil veya tablo numaraları tutarsız:\n- " + "\n- ".join(errors))
    first = re.search(r"(?m)^## ", text)
    if not first:
        raise ValueError("Kaynakta '## ' ile başlayan bölüm yok.")
    preamble, body = text[:first.start()].strip(), text[first.start():]
    title = re.match(r"# (.+)", preamble)
    if not title:
        raise ValueError("Kaynak '# Başlık' satırıyla başlamalı.")
    edition = EDITION.search(preamble)
    if not edition:
        raise ValueError("Başlığın altında **Aşama 4 · Sürüm X.Y · tarih** satırı yok.")

    # Short lines right after the edition (authors, student numbers) are byline;
    # any longer preamble paragraph is a lead that belongs to the report body.
    byline, lead = [], []
    for paragraph in preamble.split("\n\n")[1:]:
        lines = [line.strip() for line in paragraph.splitlines() if line.strip()]
        if EDITION.match(paragraph.strip()):
            byline += lines[1:]
        elif not lead and len(paragraph) <= 200 and not paragraph.startswith(("|", "-", "!")):
            byline += lines
        else:
            lead.append(paragraph)

    sections = []
    figures, tables = [], []
    for block in split_blocks(body):
        if block[0] != "para":
            continue
        paragraph = block[1].strip()
        heading = re.fullmatch(r"(#{2,3}) (.+)", paragraph)
        if heading:
            entry = dict(title=heading[2], plain=plain(heading[2]), id=heading_id(heading[2]), children=[])
            if heading[1] == "##":
                sections.append(entry)
            elif sections:
                sections[-1]["children"].append(entry)
        elif image := IMAGE.fullmatch(paragraph):
            figures.append(figure_info(project, *image.groups()))
        elif paragraph.startswith("|"):
            tables.append(paragraph)
    if any("Contents" in s["plain"] for s in sections):
        toc = False
    else:
        toc = len(sections) >= 3
    return dict(text=text, preamble=preamble, body=body, title=title[1], edition=edition[1],
                byline=byline, lead="\n\n".join(lead), sections=sections, figures=figures,
                tables=tables, toc=toc)


def figure_info(project, alt, path):
    file = project.docs / path
    if not file.is_file():
        raise ValueError(f"Şekil dosyası yok: docs/{path}")
    desc = alt
    if file.suffix.lower() == ".svg":
        try:
            svg = ET.parse(file).getroot()
        except ET.ParseError as error:
            raise ValueError(f"SVG okunamadı: docs/{path} ({error})") from None
        desc = " ".join((svg.findtext(SVG_NS + "desc") or alt).split())
    return dict(alt=alt, path=path, desc=desc or alt)


# ---------------------------------------------------------------------------
# HTML ayrıntıları (iki çıktıda ortak)
# ---------------------------------------------------------------------------

FIGURE_HTML = re.compile(r'<figure><img src="([^"]*)" alt="([^"]*)">(<figcaption>(.*?)</figcaption>)?</figure>', re.S)
TABLE_HTML = re.compile(r'(?:<p class="table-caption">([^\n]*?)</p>\n)?<table class="cols-(\d+)">(.*?)</table>', re.S)


TEXT_WIDTH_MM = 172.0
CELL_PADDING_MM = 3.8
CODE_BREAK = re.compile(r"(?<=[/._\-:=,])")


def word_mm(word, size_pt, bold=False):
    """Rough printed width of a word in Times (0.5 em per letter, bold 0.56 em)."""
    return len(word) * size_pt * (0.56 if bold else 0.5) * 25.4 / 72


def column_widths(paragraph):
    """Percent widths: every column fits its longest word, the rest follows text length.

    Code spans may break after / . _ - : = , (see ``break_code``), so only their
    longest unbreakable piece counts as a word.
    """
    lines = [line for line in paragraph.splitlines() if not TABLE_RULE.fullmatch(line.strip())]
    rows = [table_cells(line) for line in lines]
    count = len(rows[0])
    size = 11 if count >= DENSE_COLUMNS else 12
    minimum, weight = [], []
    for column in range(count):
        need, total = 8.0, 0
        for row_index, row in enumerate(rows):
            if column >= len(row):
                continue
            cell = row[column]
            total += len(plain(cell))
            for code in re.findall(r"`([^`]+)`", cell):
                for piece in CODE_BREAK.split(code):
                    need = max(need, len(piece) * (size - 1.5) * 0.55 * 25.4 / 72)
            for word in plain(re.sub(r"`[^`]+`", " ", cell)).split():
                need = max(need, word_mm(word, size, bold=row_index == 0))
        minimum.append(need + CELL_PADDING_MM)
        weight.append(max(total / len(rows), 1))
    spare = TEXT_WIDTH_MM - sum(minimum)
    if spare > 0:
        widths = [m + spare * w / sum(weight) for m, w in zip(minimum, weight)]
    else:
        widths = minimum
    scale = 100 / sum(widths)
    return [round(w * scale, 1) for w in widths]


def break_code(rendered, columns):
    """Table cell hook: allow line breaks after separators inside code (paths, names)."""
    return re.sub(r"<code>(.*?)</code>",
                  lambda m: "<code>" + CODE_BREAK.sub("<wbr>", m[1]) + "</code>", rendered)


def describe_figures(html, figures):
    """Use each SVG's <desc> as alt text and number the figures (id sekil-N)."""
    found = iter(figures)

    def replace(match):
        figure = next(found)
        number = re.match(r"Figure (\d+)\.", re.sub(r"<[^>]+>", "", match[4] or ""))
        ident = f' id="sekil-{number[1]}"' if number else ""
        return (f'<figure{ident}><img src="{match[1]}" alt="{esc(figure["desc"])}">'
                f'{match[3] or ""}</figure>')
    return FIGURE_HTML.sub(replace, html)


def tables_by_order(html, tables, render):
    found = iter(tables)

    def replace(match):
        caption, columns, inner = match[1], int(match[2]), match[3]
        widths = column_widths(next(found))
        number = re.match(r"Table (\d+)\.", re.sub(r"<[^>]+>", "", caption or ""))
        return render(caption, columns, inner, widths, number[1] if number else None)
    return TABLE_HTML.sub(replace, html)


def colgroup(widths):
    return "<colgroup>" + "".join(f'<col style="width:{w}%">' for w in widths) + "</colgroup>"


# ---------------------------------------------------------------------------
# Baskı (PDF)
# ---------------------------------------------------------------------------

PRINT_CSS = """
.title-block {border-top:2.2pt solid #000;padding-top:9mm;margin:0 0 11mm;}
.title-block h1 {font-size:24pt;margin-bottom:8pt;}
.title-block p {margin:0 0 3pt;}
.toc-title {font-size:15pt;font-weight:bold;margin:0 0 5pt;line-height:1.3;}
.toc ol {list-style:none;margin:0;padding:0;}
.toc li {display:flex;align-items:baseline;margin:0;}
.toc .n {flex:none;width:9mm;}
.toc .t {flex:1 1 auto;display:flex;align-items:baseline;min-width:0;}
.toc .t::after {content:"";flex:1 1 auto;min-width:6mm;margin:0 2mm;border-bottom:.7pt dotted #7b8a8a;}
.toc .p {flex:none;min-width:8mm;text-align:right;}
.toc + h2, .title-block + h2 {break-before:page;page-break-before:always;margin-top:0;}
h2 {margin-top:15pt;}
figure {margin:8pt 0 12pt;}
figure img {width:100%;max-height:208mm;}
figcaption {line-height:1.4;}
table.sized th {width:auto !important;}
table.dense {font-size:11pt;line-height:1.4;}
td code, th code {overflow-wrap:anywhere;word-break:break-word;font-size:10pt;}
table.dense td code, table.dense th code {font-size:9.5pt;}
pre {font-size:9.5pt;tab-size:4;-moz-tab-size:4;}
"""


def toc_html(sections, pages):
    items = []
    for index, section in enumerate(sections):
        number = re.match(r"(\d+)\.\s+(.*)", section["title"])
        n, title = (number[1], number[2]) if number else ("", section["title"])
        page = pages[index] if pages and pages[index] else "00"
        # The number is printed without its dot so the outline search never finds
        # the heading text on the contents page.
        items.append(f'<li><span class="n">{esc(n)}</span><span class="t">{inline(title)}</span>'
                     f'<span class="p">{page}</span></li>')
    return f'<nav class="toc" aria-label="Contents"><p class="toc-title">Contents</p><ol>{"".join(items)}</ol></nav>'


def print_table(caption, columns, inner, widths, number):
    classes = f"cols-{columns} sized" + (" dense" if columns >= DENSE_COLUMNS else "")
    head = f'<p class="table-caption">{caption}</p>\n' if caption is not None else ""
    return f'{head}<table class="{classes}">{colgroup(widths)}{inner}</table>'


def print_html(doc, project, pages=None):
    title_block = '<header class="title-block">' + render_markdown(doc["preamble"].split("\n\n")[0], heading_ids=False)
    title_block += "".join(f"<p>{inline(line)}</p>" for line in
                           [f"**{doc['edition']}**"] + doc["byline"]) + "</header>"
    lead = render_markdown(doc["lead"], figure_base=project.docs) if doc["lead"] else ""
    toc = toc_html(doc["sections"], pages) if doc["toc"] else ""
    body = render_markdown(doc["body"], figure_base=project.docs, cell_hook=break_code)
    body = describe_figures(body, doc["figures"])
    body = tables_by_order(body, doc["tables"], print_table)
    css = print_style(TITLE, PRINT_CSS)
    return print_document(TITLE, css, title_block + lead + toc + body)


def page_texts(pdf):
    from pypdf import PdfReader
    return [" ".join(page.extract_text().split()) for page in PdfReader(pdf).pages]


def heading_pages(texts, sections):
    """1-based page of each ## heading, searched in document order."""
    pages, cursor = [], 0
    for section in sections:
        needle = " ".join(section["plain"].split())
        page = next((i for i in range(cursor, len(texts)) if needle in texts[i]), None)
        pages.append(page + 1 if page is not None else None)
        if page is not None:
            cursor = page
    return pages


def build_pdf(doc, project, browser):
    with tempfile.TemporaryDirectory(prefix="vocalscope-mimari-", ignore_cleanup_errors=True) as work:
        work = Path(work)
        page, draft = work / "report.html", work / "draft.pdf"
        pages = None
        for _ in range(3):  # contents page numbers: print, read headings, reprint until stable
            page.write_text(print_html(doc, project, pages), encoding="utf-8", newline="\n")
            print_pdf(page, draft, browser)
            if not doc["toc"]:
                break
            found = heading_pages(page_texts(draft), doc["sections"])
            if found == pages:
                break
            pages = found
        markers = [(s["plain"], s["plain"], [(c["plain"], c["plain"]) for c in s["children"]])
                   for s in doc["sections"]]
        project.pdf.parent.mkdir(parents=True, exist_ok=True)
        warnings = finish_pdf(draft, output=project.pdf, link_base=work, title=TITLE, author=AUTHOR,
                              subject=SUBJECT, outline_titles=[], plate_markers=markers)
    return warnings


# ---------------------------------------------------------------------------
# Çalışma alanı sayfası (docs/calisma-alani/mimari.html)
# ---------------------------------------------------------------------------

def relink(html):
    """Report links are relative to docs/; the page lives one folder deeper."""
    def fix(match):
        target = match[1]
        if target.startswith(("#", "/")) or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            return match[0]
        return f'<a href="../{target}"'
    return re.sub(r'<a href="([^"]+)"', fix, html)


def site_figures(html, figures):
    found = iter(figures)

    def replace(match):
        figure = next(found)
        number = re.match(r"Figure (\d+)\.", re.sub(r"<[^>]+>", "", match[4] or ""))
        ident = f' id="sekil-{number[1]}"' if number else ""
        url = esc("../" + figure["path"])
        label = f"Figure {number[1]}" if number else "Figure"
        caption = match[4] or ""
        return (f'<figure{ident}><a class="figure-image" href="{url}">'
                f'<img src="{match[1]}" alt="{esc(figure["desc"])}" loading="lazy"></a>'
                f'<figcaption><span>{caption}</span><a class="original" href="{url}">{label} · tam boy SVG</a>'
                f'</figcaption></figure>')
    return FIGURE_HTML.sub(replace, html)


def site_table(caption, columns, inner, widths, number):
    ident = f"tablo-{number}" if number else None
    head = f'<p class="table-caption" id="{ident}">{caption}</p>' if caption is not None and ident else (
        f'<p class="table-caption">{caption}</p>' if caption is not None else "")
    label = f'aria-labelledby="{ident}"' if ident else f'aria-label="Table"'
    return (f'<div class="table-block">{head}<div class="table-scroll" tabindex="0" role="region" {label}>'
            f'<table class="cols-{columns}">{colgroup(widths)}{inner}</table></div></div>')


def site_code(html):
    return re.sub(r"<pre>", '<pre tabindex="0" role="region" aria-label="Kod örneği">', html)


def site_sections(html, sections):
    parts = re.split(r'(?=<h2 id=")', html)
    lead, out = parts[0], []
    for part, section in zip(parts[1:], sections):
        out.append(f'<section class="report-section" aria-labelledby="{section["id"]}">{part.strip()}\n'
                   f'<a class="back" href="#dizin">Bölüm dizinine dön ↑</a></section>')
    return lead, "\n".join(out)


def site_link(project, target):
    return os.path.relpath(target, project.site).replace("\\", "/")


def site_page(doc, project):
    body = render_markdown(doc["body"], embed_images=False, image_prefix="../", cell_hook=break_code)
    body = relink(body)
    body = site_figures(body, doc["figures"])
    body = tables_by_order(body, doc["tables"], site_table)
    body = site_code(body)
    lead_html, sections_html = site_sections(body, doc["sections"])
    if doc["lead"]:
        lead_html = site_code(relink(render_markdown(doc["lead"], embed_images=False, image_prefix="../"))) + lead_html
    md_link, pdf_link = site_link(project, project.source), site_link(project, project.pdf)

    directory = []
    for section in doc["sections"]:
        number = re.match(r"(\d+)\.\s+(.*)", section["title"])
        n, title = (number[1], number[2]) if number else ("·", section["title"])
        directory.append(f'<li><a href="#{section["id"]}"><span>{esc(n)}</span> {inline(title)}</a></li>')
    summary = (f'{len(doc["sections"])} bölüm, {len(doc["figures"])} şekil ve {len(doc["tables"])} tablo. '
               "Bir şekle dokunduğunda özgün SVG dosyası tam boy açılır.")
    byline = "".join(f'<p class="byline">{inline(line)}</p>' for line in doc["byline"])
    hero_figure = ""
    if doc["figures"]:
        first = doc["figures"][0]
        hero_figure = (f'<figure class="hero-example"><a href="#sekil-1"><img src="{esc("../" + first["path"])}" '
                       f'alt="{esc(first["desc"])}"></a><figcaption><a href="#sekil-1">Şekil 1 · '
                       f'{esc(first["alt"])} →</a></figcaption></figure>')
    title = re.sub(r"^VocalScope · ", "", doc["title"])
    page = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mimariyi ve araçları incelemek · VocalScope</title>
<link rel="stylesheet" href="alan.css"><link rel="stylesheet" href="tasarim.css"><link rel="stylesheet" href="mimari.css"></head>
<body><a class="skip-link" href="#icerik">İçeriğe geç</a>
<header class="site-header"><div class="masthead"><a class="brand" href="index.html">VocalScope</a><nav aria-label="Çalışma alanı">
<a href="index.html">Sistem gereksinimleri</a><a href="dogrulama.html">Doğrulama ve iş planı</a><a href="tasarim.html">Sistem tasarımı</a><a aria-current="page" href="mimari.html">Mimari ve araçlar</a></nav></div></header>
<main id="icerik" class="container"><div class="design-hero architecture-hero"><div><p class="eyebrow">{esc(doc["edition"])}</p>
<h1>{inline(title)}</h1>{byline}
<p class="intro">Uygulamanın katmanlarını, bileşenlerini ve geliştirme araçlarını raporun kendi sırasıyla oku. Bölümler arasında dizinden geçebilir, her şekli tam boy açabilirsin.</p>
<p class="hero-actions"><a href="#dizin">Bölümlere geç ↓</a><a href="{esc(pdf_link)}">Raporu aç (PDF)</a><a href="{esc(md_link)}">Kaynak metin (Markdown)</a></p></div>
{hero_figure}</div>
<nav id="dizin" class="directory" aria-labelledby="dizin-baslik"><h2 id="dizin-baslik">Bölüm dizini</h2>
<p>{esc(summary)}</p>
<ol>{"".join(directory)}</ol></nav>
<div class="report">
{lead_html.strip()}
{sections_html}
</div>
<section id="kaynaklar" class="study"><h2>Raporun kaynakları</h2><ul class="source-links">
<li><a href="{esc(md_link)}">Ana rapor (Markdown)</a></li><li><a href="{esc(pdf_link)}">Ders nüshası (PDF)</a></li>
<li><a href="../mimari/sekiller/README.md">Şekillerin açıklaması</a></li>
<li><a href="../../tools/render_architecture.py">Şekillerin çizim kaynağı</a></li>
<li><a href="../../tools/publish_architecture.py">Bu sayfayı ve PDF'i üreten betik</a></li></ul></section></main>
<footer class="site-footer"><div class="container">{esc(TITLE)} · {esc(doc["edition"])}</div></footer></body></html>
"""
    project.site.mkdir(parents=True, exist_ok=True)
    (project.site / "mimari.html").write_text(page, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--browser", help="Chrome, Chromium veya Edge çalıştırılabilir dosyası.")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="docs/ klasörünü içeren depo kökü (varsayılan: bu deponun kökü).")
    parser.add_argument("--source", type=Path, help=f"Markdown kaynağı (varsayılan: <kök>/docs/{SOURCE_NAME}).")
    parser.add_argument("--html-out", type=Path, help="Baskı HTML'ini bu dosyaya yaz ve PDF üretme (hata ayıklama).")
    parser.add_argument("--pdf-out", type=Path, help="PDF çıktısının yolu (varsayılan: <kök>/docs/04-…-araclar.pdf).")
    parser.add_argument("--site-only", action="store_true", help="Yalnız docs/calisma-alani/mimari.html sayfasını üret.")
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    try:
        project = Project(args.root, args.source, args.pdf_out)
        doc = parse_source(project)
        site_page(doc, project)
        print(f"Çalışma alanı sayfası yazıldı: {project.site / 'mimari.html'}")
        if args.site_only:
            pass
        elif args.html_out:
            args.html_out.write_text(print_html(doc, project), encoding="utf-8", newline="\n")
            print(f"Baskı HTML'i yazıldı: {args.html_out}")
        else:
            warnings = build_pdf(doc, project, browser_path(args.browser))
            from pypdf import PdfReader
            reader = PdfReader(project.pdf)

            def count(outline):
                return sum(count(item) if isinstance(item, list) else 1 for item in outline)
            print(f"PDF yazıldı: {project.pdf} · {len(reader.pages)} sayfa · anahatta {count(reader.outline)} öğe"
                  + (f" · {len(warnings)} uyarı" if warnings else ""))
    except (ValueError, FileNotFoundError, RuntimeError) as error:
        print(f"Hata: {error}", file=sys.stderr)
        return 1
    print(f"{len(doc['sections'])} bölüm, {len(doc['figures'])} şekil, {len(doc['tables'])} tablo yayımlandı.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
