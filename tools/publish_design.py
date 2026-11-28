"""Sistem tasarımının Markdown kaynağından çevrimdışı okuma alanını ve ders PDF'ini üretir."""

import argparse
import base64
import html
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SOURCE = DOCS / "03-sistem-tasarimi.md"
SITE = DOCS / "calisma-alani"
TRACE_SOURCE = DOCS / "02-dogrulama-ve-is-plani.md"
SVG_NS = "{http://www.w3.org/2000/svg}"


def esc(value):
    return html.escape(value, quote=True)


def inline(value):
    value = esc(value)
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', value)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)


def table_cells(line):
    return [part.strip() for part in line.strip().strip("|").split("|")]


def parse_source():
    source = SOURCE.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^### ((?:U|E)\d\d) · (.+)$", source)
    body = parts[0].strip()
    rows = [table_cells(line) for line in body.splitlines() if line.startswith("| IHT-")]
    baseline = [table_cells(line) for line in TRACE_SOURCE.read_text(encoding="utf-8").splitlines()
                if line.startswith("| IHT-")]
    if [[r[0], r[1], r[3], r[4]] for r in rows] != [r[:4] for r in baseline]:
        raise ValueError("Tablo 4 ile Aşama 2 izleri uyuşmuyor.")
    plates = []
    for n in range(1, len(parts), 3):
        code, kind, description = parts[n:n + 3]
        paragraphs = description.strip().split("\n\n")
        question, reading, alternative = paragraphs[:3]
        figures = []
        for index in (3, 5):
            alt, path = re.fullmatch(r"!\[(.+)\]\((.+)\)", paragraphs[index]).groups()
            label = paragraphs[index + 1]
            ordinal = len(plates) * 2 + len(figures) + 1
            if not label.startswith(f"Şekil {ordinal}. "):
                raise ValueError(f"{code} için şekil dizisi bozuk.")
            svg = ET.parse(DOCS / path).getroot()
            accessible = svg.findtext(SVG_NS + "desc")
            if not accessible:
                raise ValueError(f"SVG açıklaması eksik: {path}")
            figures.append(dict(alt=alt, path=path, label=label, desc=accessible))
        related = [row for row in rows if code in re.findall(r"[UE]\d\d", row[2])]
        if not related or len(paragraphs) != 7:
            raise ValueError(f"Eksik açıklama veya iz: {code}")
        plates.append(dict(code=code, kind=kind, question=question.strip("*"), reading=reading,
                           alternative=alternative, figures=figures, rows=related))
    if [p["code"] for p in plates] != [f"U{n:02}" for n in range(1, 16)] + ["E01", "E02"]:
        raise ValueError("Diyagram dizini eksik.")
    return body, plates


def atlas_figure(fig, label):
    url = "../" + fig["path"]
    return (f'<figure><figcaption><strong>{esc(label)}</strong><span>{esc(fig["label"])}</span></figcaption>'
            f'<a href="{esc(url)}" aria-label="{esc(label + " · " + fig["alt"] + " · tam boy SVG")}">'
            f'<img src="{esc(url)}" alt="{esc(fig["desc"])}" loading="lazy"></a>'
            f'<a class="original" href="{esc(url)}">{esc(label)} · tam boy SVG</a></figure>')


def write_atlas(plates, edition):
    directory = []
    panels = []
    for plate in plates:
        code = plate["code"]
        anchor = code.lower()
        directory.append(f'<li><a href="#{anchor}"><span>{code}</span> {esc(plate["kind"])}</a></li>')
        trace = "".join(f'<li><a href="dogrulama.html#{r[1]}">{r[1]} · {r[3]} · {r[4]}</a></li>'
                        for r in plate["rows"])
        technical, reader = plate["figures"]
        panels.append(
            f'<section class="study" id="{anchor}" aria-labelledby="baslik-{anchor}">'
            f'<p class="eyebrow">{code} · {esc(plate["kind"])}</p><h2 id="baslik-{anchor}">{esc(plate["question"])}</h2>'
            f'<p class="reading">{inline(plate["reading"])}</p><div class="pair">'
            f'{atlas_figure(reader, "Okur görseli")}{atlas_figure(technical, "Teknik çizim")}</div>'
            f'<p class="variant">{inline(plate["alternative"])}</p><details><summary>İlgili gereksinimler ve kabul senaryoları</summary>'
            f'<ul class="traces">{trace}</ul></details><a class="back" href="#dizin">Diyagram dizinine dön ↑</a></section>')
    cover_image = "../" + plates[4]["figures"][1]["path"]
    atlas = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sistem tasarımını incelemek · VocalScope</title><link rel="stylesheet" href="alan.css"><link rel="stylesheet" href="tasarim.css"></head>
<body><a class="skip-link" href="#icerik">İçeriğe geç</a>
<header class="site-header"><div class="masthead"><a class="brand" href="index.html">VocalScope</a><nav aria-label="Çalışma alanı">
<a href="index.html">Sistem gereksinimleri</a><a href="dogrulama.html">Doğrulama ve iş planı</a><a aria-current="page" href="tasarim.html">Sistem tasarımı</a></nav></div></header>
<main id="icerik" class="container"><div class="design-hero"><div><p class="eyebrow">{esc(edition)}</p>
<h1>Bir ses kaydının izini sür</h1><p class="intro">Kaydettiğinde, bir aralığı dinlediğinde veya geçmişini açtığında içeride ne oluyor? Her soruyu önce bir örnekle, sonra aynı olayın teknik çizimiyle inceleyebilirsin.</p>
<p class="hero-actions"><a href="#dizin">Diyagramları incele ↓</a><a href="../03-sistem-tasarimi.pdf">Raporu aç (PDF)</a></p></div>
<figure class="hero-example"><a href="#u05"><img src="{cover_image}" alt="Aynı ilk okuyuşun iki inceleme notu ve ikinci bir okuyuşla karşılaştırması"></a>
<figcaption><a href="#u05">Örnek · İki inceleme geçmişimde kaç deneme eder? →</a></figcaption></figure></div>
<nav id="dizin" class="directory" aria-labelledby="dizin-baslik"><h2 id="dizin-baslik">Diyagram dizini</h2>
<p>14 UML türü için 15 görünüm, ayrıca fiziksel veri ilişkileri ve dış hizmete veri akışı. Her görselin düzenlenebilir özgün dosyasını tam boy açabilirsin.</p>
<ol>{"".join(directory)}</ol></nav>{"".join(panels)}
<section id="kaynaklar" class="study"><h2>Tasarımın kaynakları</h2><ul class="source-links">
<li><a href="../03-sistem-tasarimi.md">Ana rapor (Markdown)</a></li><li><a href="../03-sistem-tasarimi.pdf">Ders nüshası (PDF)</a></li>
<li><a href="../tasarim/sozlesmeler/veri-sozlugu.md">Veri sözlüğü</a></li><li><a href="../tasarim/sozlesmeler/veri-modeli.sql">Fiziksel şema (SQL)</a></li>
<li><a href="../tasarim/sozlesmeler/openapi.yaml">Servis sözleşmesi (OpenAPI)</a></li>
<li><a href="../../tools/render_uml.py">Teknik şekillerin çizim kaynağı</a></li></ul></section></main>
<footer class="site-footer"><div class="container">VocalScope · Sistem Tasarım Raporu · {esc(edition)}</div></footer></body></html>"""
    (SITE / "tasarim.html").write_text(atlas, encoding="utf-8")


def body_html(body):
    blocks = []
    for paragraph in body.split("\n\n"):
        if paragraph.startswith("# "):
            blocks.append(f"<h1>{inline(paragraph[2:])}</h1>")
        elif paragraph.startswith("## "):
            number = paragraph[3:].split(".", 1)[0]
            blocks.append(f'<h2 id="bolum-{number}">{inline(paragraph[3:])}</h2>')
        elif re.match(r"^Tablo \d+\.\s", paragraph):
            blocks.append(f'<p class="table-caption">{inline(paragraph)}</p>')
        elif paragraph.startswith("|"):
            rows = [table_cells(line) for line in paragraph.splitlines()]
            num = len(rows[0])
            table = f'<table class="cols-{num}"><thead><tr>'
            table += "".join(f"<th>{inline(cell)}</th>" for cell in rows[0]) + "</tr></thead><tbody>"
            for row in rows[2:]:
                cells = []
                for cell in row:
                    rendered = inline(cell)
                    if num in (4, 5):
                        rendered = re.sub(r"\b([UE]\d\d)\b",
                                          lambda m: f'<a href="#{m[1].lower()}">{m[1]}</a>', rendered)
                    cells.append("<td>" + rendered + "</td>")
                table += "<tr>" + "".join(cells) + "</tr>"
            blocks.append(table + "</tbody></table>")
        else:
            blocks.append("<p>" + "<br>".join(inline(line.strip()) for line in paragraph.splitlines()) + "</p>")
    return "\n".join(blocks)


PRINT_STYLE = """
@page { size:A4 portrait; margin:19mm 19mm 21mm; @bottom-left {content:'VocalScope · Sistem Tasarım Raporu';}
  @bottom-right {content:counter(page);} }
@page plate { size:A4 landscape; margin:13mm 16mm 14mm; @bottom-left {content:'VocalScope · Sistem Tasarım Raporu';}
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


def print_document(body, plates):
    blocks = [body_html(body)]
    for plate in plates:
        for index, fig in enumerate(plate["figures"]):
            src = base64.b64encode((DOCS / fig["path"]).read_bytes()).decode("ascii")
            name = "Teknik çizim" if index == 0 else "Okur görseli"
            expl = plate["reading"] if index == 0 else plate["alternative"]
            identifier = plate["code"].lower() + ("-okur" if index else "")
            evidence = ", ".join(row[1] for row in plate["rows"])
            blocks.append(f'<section class="plate" id="{identifier}"><p class="kind">{plate["code"]} · {esc(plate["kind"])} · {name}</p>'
                          f'<h2>{esc(plate["question"])}</h2><p class="caption">{esc(fig["label"])}</p>'
                          f'<img src="data:image/svg+xml;base64,{src}" alt="{esc(fig["desc"])}">'
                          f'<p>{inline(expl)}</p><p class="evidence">Tablo 4 ile bağlantı · {evidence}</p></section>')
    return (f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>VocalScope · Sistem Tasarım Raporu</title>'
            f'<style>{PRINT_STYLE}</style></head><body>' + "".join(blocks) + "</body></html>")


def browser_path(explicit):
    if explicit:
        return explicit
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


def finish_pdf(draft, output, body, plates, edition):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    reader = PdfReader(draft)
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
                relative = os.path.relpath(resolved, unquote(draft.parent.as_uri()[7:])).replace("\\", "/")
                action[NameObject("/URI")] = TextStringObject(relative)
    page_texts = [" ".join(page.extract_text().split()) for page in reader.pages]
    for title in re.findall(r"^## (.+)$", body, re.MULTILINE):
        match = next(i for i, contents in enumerate(page_texts) if title in contents)
        chapter = writer.add_outline_item(title, match)
    first_plate = next(i for i, page in enumerate(reader.pages) if page.mediabox.width > page.mediabox.height)
    for i, plate in enumerate(plates):
        figure_page = first_plate + 2 * i
        mark = writer.add_outline_item(f'{plate["code"]} · {plate["kind"]}', figure_page, parent=chapter)
        writer.add_outline_item("Okur görseli", figure_page + 1, parent=mark)
    writer.add_metadata({"/Title": "VocalScope · Sistem Tasarım Raporu", "/Author": "Sude Yıldırım ve Yasin Taha Eker",
                         "/Subject": edition})
    writer.write(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas-only", action="store_true", help="Yalnız çevrimdışı HTML alanını güncelle.")
    parser.add_argument("--browser", help="Chrome, Chromium veya Edge çalıştırılabilir dosyası.")
    args = parser.parse_args()
    body, plates = parse_source()
    edition = re.search(r"^\*\*(Aşama 3 · .+?)\*\*", body, re.MULTILINE).group(1)
    write_atlas(plates, edition)
    if not args.atlas_only:
        with tempfile.TemporaryDirectory(prefix="vocalscope-tasarim-") as work:
            work = Path(work)
            draft = work / "draft.pdf"
            page = work / "report.html"
            page.write_text(print_document(body, plates), encoding="utf-8")
            subprocess.run([browser_path(args.browser), "--headless", "--disable-gpu", "--no-first-run",
                            "--no-default-browser-check", "--no-pdf-header-footer", f"--user-data-dir={work / 'profile'}",
                            f"--print-to-pdf={draft}", page.as_uri()], check=True, capture_output=True, timeout=180)
            finish_pdf(draft, DOCS / "03-sistem-tasarimi.pdf", body, plates, edition)
    print(f"{len(plates)} diyagram çifti yayımlandı.")


if __name__ == "__main__":
    main()
