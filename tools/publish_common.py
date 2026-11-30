"""Markdown raporlarından ders PDF'i ve çevrimdışı sayfa üreten betiklerin ortak parçaları.

Bu modül belge özelinde bir şey bilmez: Markdown alt kümesini HTML'e çevirir, baskı
stilini üretir, Chrome/Edge ile PDF basar, PDF'e anahat ve üst veri ekler ve şekil ile
tablo numaralarını denetler.
"""

import base64
import html
import mimetypes
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit


# ---------------------------------------------------------------------------
# Satır içi biçim
# ---------------------------------------------------------------------------

def esc(value):
    return html.escape(value, quote=True)


def inline(value):
    """Escape text, then render `code`, [links](url), **bold** and *italic*."""
    codes = []

    def keep_code(match):
        codes.append(f"<code>{match[1]}</code>")
        return f"\x00{len(codes) - 1}\x00"

    value = esc(value)
    value = re.sub(r"`([^`]+)`", keep_code, value)
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])", r"<em>\1</em>", value)
    return re.sub("\x00(\\d+)\x00", lambda match: codes[int(match[1])], value)


def table_cells(line):
    return [part.strip() for part in line.strip().strip("|").split("|")]


# ---------------------------------------------------------------------------
# Blok düzeyi Markdown
# ---------------------------------------------------------------------------

FENCE = re.compile(r"(?ms)^```([^\n]*)\n(.*?)^```[ \t]*$")
LIST_ITEM = re.compile(r"^( *)(-|\d+\.) (.*)$")
TABLE_CAPTION = re.compile(r"^Tablo \d+\.\s")
FIGURE_CAPTION = re.compile(r"^Şekil \d+\. ")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
TABLE_RULE = re.compile(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?")


def split_blocks(text):
    """Return [('code', language, content) | ('para', text)] in document order.

    Text outside fenced code blocks is split on blank lines exactly like
    ``text.split("\\n\\n")``; whitespace-only paragraphs are dropped.
    """
    blocks = []

    def paragraphs(chunk):
        chunk = chunk.strip("\n")
        if chunk:
            blocks.extend(("para", part) for part in chunk.split("\n\n") if part.strip())

    position = 0
    for match in FENCE.finditer(text):
        paragraphs(text[position:match.start()])
        blocks.append(("code", match[1].strip(), match[2]))
        position = match.end()
    paragraphs(text[position:])
    return blocks


def heading_id(text):
    """'1. Başlık' -> 'bolum-1', '3.2 Alt başlık' -> 'bolum-3-2', otherwise a slug."""
    number = re.match(r"\d+(?:\.\d+)*", text)
    if number:
        return "bolum-" + number[0].replace(".", "-")
    ascii_text = text.replace("I", "ı").replace("İ", "i").lower().translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return "bolum-" + (slug or "baslik")


def is_list(paragraph):
    lines = paragraph.splitlines()
    return bool(LIST_ITEM.match(lines[0])) and not lines[0].startswith(" ")


def list_html(paragraph):
    """Render '- ' / '1. ' items; items indented by two or more spaces nest one level."""
    items, last = [], None
    for line in paragraph.splitlines():
        match = LIST_ITEM.match(line)
        if match:
            item = dict(ordered=match[2] != "-", number=match[2].rstrip("."), text=match[3], children=[])
            if len(match[1]) >= 2 and items:
                items[-1]["children"].append(item)
            else:
                items.append(item)
            last = item
        elif last is not None:
            last["text"] += " " + line.strip()

    def render(group):
        first = group[0]
        tag = "ol" if first["ordered"] else "ul"
        start = f' start="{first["number"]}"' if first["ordered"] and first["number"] != "1" else ""
        body = "".join("<li>" + inline(item["text"]) + (render(item["children"]) if item["children"] else "") + "</li>"
                       for item in group)
        return f"<{tag}{start}>{body}</{tag}>"

    return render(items)


def table_html(paragraph, cell_hook=None):
    rows = [table_cells(line) for line in paragraph.splitlines()]
    lines = paragraph.splitlines()
    body_rows = rows[2:] if len(lines) > 1 and TABLE_RULE.fullmatch(lines[1].strip()) else rows[1:]
    num = len(rows[0])
    table = f'<table class="cols-{num}"><thead><tr>'
    table += "".join(f"<th>{inline(cell)}</th>" for cell in rows[0]) + "</tr></thead><tbody>"
    for row in body_rows:
        cells = []
        for cell in row:
            rendered = inline(cell)
            if cell_hook:
                rendered = cell_hook(rendered, num)
            cells.append("<td>" + rendered + "</td>")
        table += "<tr>" + "".join(cells) + "</tr>"
    return table + "</tbody></table>"


def image_src(path, *, figure_base=None, embed_images=True, image_prefix=""):
    """Data URI (print) or prefixed relative path (web) for a Markdown image path."""
    if re.match(r"^[a-z]+:", path):
        return path
    if not embed_images:
        return image_prefix + path
    if figure_base is None:
        raise ValueError(f"Görseli gömmek için figure_base gerekli: {path}")
    file = Path(figure_base) / unquote(path)
    mime = "image/svg+xml" if file.suffix.lower() == ".svg" else (mimetypes.guess_type(file.name)[0] or "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(file.read_bytes()).decode("ascii")


def render_markdown(text, *, figure_base=None, heading_ids=True, embed_images=True, image_prefix="", cell_hook=None):
    """Render the project's Markdown subset to HTML blocks joined by newlines.

    Supported blocks: '#'…'####' headings (## and deeper get ids when heading_ids),
    '- ' and '1. ' lists with one nesting level (2-space indent), fenced ``` code,
    pipe tables (class cols-N, optional ``cell_hook(html, ncols)``), 'Tablo N.' table
    captions, and figures: a paragraph that is only ``![alt](path)`` followed by a
    paragraph starting 'Şekil N. ' becomes <figure><img><figcaption>. Images are
    embedded as data URIs (``embed_images``, resolved against ``figure_base``) or
    referenced as ``image_prefix + path``. Other paragraphs keep their soft line
    breaks as <br>.
    """
    blocks = split_blocks(text)
    out = []
    index = 0
    while index < len(blocks):
        block = blocks[index]
        index += 1
        if block[0] == "code":
            language = f' class="language-{esc(block[1])}"' if block[1] else ""
            out.append(f"<pre><code{language}>{esc(block[2].rstrip(chr(10)))}</code></pre>")
            continue
        paragraph = block[1]
        heading = re.match(r"^(#{1,4}) (.+)$", paragraph)
        if heading and "\n" not in paragraph.strip():
            level, title = len(heading[1]), heading[2]
            ident = f' id="{esc(heading_id(title))}"' if heading_ids and level > 1 else ""
            out.append(f"<h{level}{ident}>{inline(title)}</h{level}>")
        elif TABLE_CAPTION.match(paragraph):
            out.append(f'<p class="table-caption">{inline(paragraph)}</p>')
        elif paragraph.startswith("|"):
            out.append(table_html(paragraph, cell_hook))
        elif image := IMAGE.fullmatch(paragraph.strip()):
            alt, path = image.groups()
            caption = ""
            if index < len(blocks) and blocks[index][0] == "para" and FIGURE_CAPTION.match(blocks[index][1]):
                caption = f"<figcaption>{inline(blocks[index][1])}</figcaption>"
                index += 1
            src = image_src(path, figure_base=figure_base, embed_images=embed_images, image_prefix=image_prefix)
            out.append(f'<figure><img src="{esc(src)}" alt="{esc(alt)}">{caption}</figure>')
        elif is_list(paragraph):
            out.append(list_html(paragraph))
        else:
            out.append("<p>" + "<br>".join(inline(line.strip()) for line in paragraph.splitlines()) + "</p>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Baskı stili ve belge
# ---------------------------------------------------------------------------

_BASE_STYLE = """
@page { size:A4 portrait; margin:19mm 19mm 21mm; @bottom-left {content:'@FOOTER@';}
  @bottom-right {content:counter(page);} }
@page plate { size:A4 landscape; margin:13mm 16mm 14mm; @bottom-left {content:'@FOOTER@';}
  @bottom-right {content:counter(page);} }
@page { @bottom-left {font:10pt 'Times New Roman';color:#444;} @bottom-right {font:10pt 'Times New Roman';color:#444;} }
* {box-sizing:border-box;} html {print-color-adjust:exact;-webkit-print-color-adjust:exact;}
body {margin:0;color:#171d20;font:12pt/1.5 'Times New Roman',Times,serif;}
h1,h2,h3,p {margin:0 0 6pt;} h1,h2,h3 {break-after:avoid;page-break-after:avoid;}
h1 {font-size:23pt;line-height:1.15;color:#142e36;margin-bottom:12pt;} h2 {font-size:15pt;margin-top:13pt;line-height:1.3;}
p {widows:2;orphans:2;} a {color:#1b4c57;text-decoration:none;} strong {font-weight:bold;}
table {width:100%;table-layout:fixed;border-collapse:collapse;margin:0 0 8pt;line-height:1.5;}
td,th {padding:3pt 5pt;border-bottom:.5pt solid #a9b9b9;vertical-align:top;text-align:left;overflow-wrap:break-word;}
th {background:#eaf0ee;} thead {display:table-header-group;} tr {break-inside:avoid;}
.cols-3 th:first-child {width:22%;} .cols-3 th:nth-child(2) {width:46%;}
.cols-5 th:nth-child(1) {width:19%;} .cols-5 th:nth-child(2) {width:18%;} .cols-5 th:nth-child(3) {width:36%;}
.cols-5 th:nth-child(4) {width:15%;} .cols-5 th:nth-child(5) {width:12%;}
.cols-4 th:nth-child(odd) {width:34%;} .cols-4 th:nth-child(even) {width:16%;}
.table-caption {font-weight:bold;break-after:avoid;margin:8pt 0 3pt;}
.plate {page:plate;break-before:page;break-inside:avoid;height:180mm;display:flex;flex-direction:column;}
.plate .kind {color:#344f56;margin:0;} .plate h2 {font-size:17pt;margin:0 0 3pt;}
.plate .caption {font-weight:bold;margin-bottom:3pt;}
.plate img {display:block;flex:1 1 0;min-height:0;width:100%;object-fit:contain;margin:2mm 0;}
.plate .evidence {margin-top:2mm;border-top:.5pt solid #b4c2c2;padding-top:3pt;}
.plate a {text-decoration:underline;}
"""

# Rules added after the v1.0 style; the block above is kept byte-for-byte so that
# documents that use none of the new elements print exactly as before.
_EXTENDED_STYLE = """@page plate-tall { size:A4 portrait; margin:13mm 16mm 14mm; @bottom-left {content:'@FOOTER@';}
  @bottom-right {content:counter(page);} }
.plate-tall {page:plate-tall;height:262mm;}
h3 {font-size:13pt;margin-top:10pt;line-height:1.3;} h4 {font-size:12pt;margin:8pt 0 4pt;break-after:avoid;page-break-after:avoid;}
ul,ol {margin:0 0 6pt;padding-left:7mm;} li {margin:0 0 2pt;} li > ul, li > ol {margin:2pt 0 0;}
code {font-family:Consolas,'Courier New',monospace;font-size:10pt;}
pre {margin:0 0 8pt;padding:4pt 6pt;border:.5pt solid #c4cfcf;background:#f4f7f6;white-space:pre-wrap;overflow-wrap:anywhere;
  font:9.5pt/1.35 Consolas,'Courier New',monospace;break-inside:avoid;page-break-inside:avoid;}
pre code {font-size:inherit;}
figure {margin:6pt 0 10pt;max-width:100%;break-inside:avoid;page-break-inside:avoid;}
figure img {display:block;width:100%;height:auto;max-height:205mm;object-fit:contain;margin:0 auto;}
figcaption {font-weight:bold;margin-top:3pt;}
"""


def _css_string(value):
    return value.replace("\\", "\\\\").replace("'", "\\'")


def print_style(footer_text, extra_css=""):
    """A4 portrait print CSS with footer text, page numbers and named pages.

    Named pages: ``plate`` (A4 landscape) and ``plate-tall`` (A4 portrait); a
    ``<section class="plate">`` fills one landscape page, adding ``plate-tall``
    moves it to a portrait page. Images inside plates and figures are scaled with
    object-fit: contain, so they are never clipped.
    """
    footer = _css_string(footer_text)
    return (_BASE_STYLE + _EXTENDED_STYLE).replace("@FOOTER@", footer) + extra_css


def print_document(title, css, body):
    return (f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f'<style>{css}</style></head><body>' + body + "</body></html>")


def browser_path(override=None):
    if override:
        return override
    for command in ("google-chrome", "chromium", "chromium-browser", "msedge"):
        if found := shutil.which(command):
            return found
    folders = [os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", "")]
    for folder in folders:
        for suffix in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            path = Path(folder) / suffix
            if path.is_file():
                return str(path)
    raise FileNotFoundError("Chrome veya Edge'in yolunu --browser ile belirtin.")


def print_pdf(html_path, pdf_path, browser):
    """Print an HTML file to PDF with a headless Chromium browser (fresh profile)."""
    html_path, pdf_path = Path(html_path).resolve(), Path(pdf_path).resolve()
    with tempfile.TemporaryDirectory(prefix="vocalscope-profil-", ignore_cleanup_errors=True) as profile:
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                        "--no-pdf-header-footer", f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}",
                        html_path.as_uri()], check=True, capture_output=True, timeout=180)
    if not pdf_path.is_file():
        raise RuntimeError(f"Tarayıcı PDF üretmedi: {pdf_path}")


def finish_pdf(pdf_path, *, title, author, subject, outline_titles, plate_markers=None, output=None, link_base=None):
    """Make file links relative, add the outline and metadata; return warnings.

    ``outline_titles`` are top-level entries located by searching each page's text.
    ``plate_markers`` entries are ``(label, search_text)`` or
    ``(label, search_text, [(child_label, child_search_text), ...])``; they are nested
    under the last outline title and searched in order, each from the page of the
    previous marker on. Not-found entries produce a warning instead of an error.
    ``link_base`` is the directory the print HTML lived in (default: the PDF's folder).
    """
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    pdf_path = Path(pdf_path)
    base = Path(link_base) if link_base else pdf_path.parent
    reader = PdfReader(pdf_path)
    writer = PdfWriter(clone_from=reader)
    for page in writer.pages:
        for annotation in page.get("/Annots", []):
            action = annotation.get_object().get("/A")
            if not action or not action.get("/URI"):
                continue
            uri = urlsplit(str(action["/URI"]))
            if uri.scheme == "file":
                # The browser resolves links against the temporary print document.
                # Keep repository links portable when copying the PDF beside its source.
                resolved = unquote(uri.path).replace("\\", "/")
                relative = os.path.relpath(resolved, unquote(base.resolve().as_uri()[7:])).replace("\\", "/")
                action[NameObject("/URI")] = TextStringObject(relative)
    page_texts = [" ".join(page.extract_text().split()) for page in reader.pages]
    warnings = []

    def find(text, start=0):
        needle = " ".join(text.split())
        return next((i for i in range(start, len(page_texts)) if needle in page_texts[i]), None)

    chapter = None
    for heading in outline_titles:
        page = find(heading)
        if page is None:
            warnings.append(f"Anahat başlığı PDF metninde bulunamadı: {heading}")
            continue
        chapter = writer.add_outline_item(heading, page)
    cursor = 0
    for marker in plate_markers or []:
        label, search, children = (tuple(marker) + ([],))[:3]
        page = find(search, cursor)
        if page is None:
            warnings.append(f"Levha PDF metninde bulunamadı: {label} ({search})")
            continue
        cursor = page
        mark = writer.add_outline_item(label, page, parent=chapter)
        for child_label, child_search in children:
            child = find(child_search, cursor)
            if child is None:
                warnings.append(f"Levha sayfası PDF metninde bulunamadı: {label} · {child_label}")
                continue
            cursor = child
            writer.add_outline_item(child_label, child, parent=mark)
    writer.add_metadata({"/Title": title, "/Author": author, "/Subject": subject})
    writer.write(output or pdf_path)
    for warning in warnings:
        print("Uyarı: " + warning, file=sys.stderr)
    return warnings


# ---------------------------------------------------------------------------
# Numara denetimleri
# ---------------------------------------------------------------------------

def _citations(kind, text, skip=None):
    """Numbers cited as 'Şekil 3', 'Şekil 3 ve Şekil 4', 'Şekil 3 ve 4', 'Tablo 2'de'."""
    found = set()
    for match in re.finditer(rf"\b{kind} (\d+)((?:\s*(?:,|ve)\s*(?:{kind} )?\d+)*)(?!\d)", text):
        numbers = [int(match[1])] + [int(n) for n in re.findall(r"\d+", match[2])]
        found.update(n for n in numbers if n != skip)
    return found


def check_sequences(text):
    """Return errors for non-contiguous or uncited 'Şekil N.' / 'Tablo N.' captions.

    A caption is a paragraph starting 'Şekil N. ' or 'Tablo N. '. Numbers must run
    1..N in document order and each must be cited somewhere outside its own caption.
    Fenced code blocks are ignored.
    """
    errors = []
    paragraphs = [block[1] for block in split_blocks(text) if block[0] == "para"]
    for kind in ("Şekil", "Tablo"):
        caption = re.compile(rf"^{kind} (\d+)\.\s")
        numbers, cited = [], set()
        for paragraph in paragraphs:
            match = caption.match(paragraph)
            own = int(match[1]) if match else None
            if match:
                numbers.append(own)
                cited |= _citations(kind, paragraph[match.end():], skip=own)
            else:
                cited |= _citations(kind, paragraph)
        if numbers != list(range(1, len(numbers) + 1)):
            errors.append(f"{kind} numaraları 1..{len(numbers)} sırasında değil: {numbers}")
        for number in sorted(set(numbers) - cited):
            errors.append(f"{kind} {number} metinde anılmıyor.")
    return errors
