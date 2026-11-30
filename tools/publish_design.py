"""Sistem tasarımının Markdown kaynağından çevrimdışı okuma alanını ve ders PDF'ini üretir."""

import argparse
import base64
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publish_common import (browser_path, check_sequences, esc, finish_pdf, inline,  # noqa: E402
                            print_document, print_pdf, print_style, render_markdown, table_cells)


ROOT = Path(__file__).resolve().parents[1]
SVG_NS = "{http://www.w3.org/2000/svg}"
TITLE = "VocalScope · System Design Report"
AUTHOR = "Sude Yıldırım ve Yasin Taha Eker"
# A plate code is U01–U15 / E01–E02, optionally with a letter suffix (U04b, U04c, …).
CODE = r"[UE]\d\d[b-z]?"
CODE_RE = re.compile(rf"\b({CODE})\b")
PLATE_HEADING = re.compile(rf"(?m)^### ({CODE}) · (.+)$")
BASE_CODES = [f"U{n:02}" for n in range(1, 16)] + ["E01", "E02"]
# Figures at least this much wider than tall print on a landscape page, others on a portrait page.
LANDSCAPE_RATIO = 1.35
# Plain-language names of the non-UML views in the atlas directory sentence.
EXTRA_VIEW_NAMES = {"Varlık–ilişki": "fiziksel veri ilişkileri", "Veri akışı": "dış hizmete veri akışı"}


class Project:
    """File locations; ``root`` is the repository (or a test copy of it)."""

    def __init__(self, root, source=None):
        self.root = Path(root)
        self.docs = self.root / "docs"
        self.source = Path(source) if source else self.docs / "03-sistem-tasarimi.md"
        self.base = self.source.parent  # figure paths in the Markdown are relative to it
        self.site = self.docs / "calisma-alani"
        self.trace_source = self.docs / "02-dogrulama-ve-is-plani.md"
        self.uml = self.base / "tasarim" / "uml"


def code_stem(code):
    """U04b -> '04b' (tasarim/uml/04b.svg), E01 -> 'E01'."""
    return code[1:] if code.startswith("U") else code


def stem_code(stem):
    return "U" + stem if stem[:1].isdigit() else stem


def svg_ratio(svg, path):
    box = svg.get("viewBox")
    if box:
        _, _, width, height = (float(v) for v in box.replace(",", " ").split())
    else:
        width, height = (float(re.match(r"[\d.]+", svg.get(name, ""))[0]) for name in ("width", "height"))
    if width <= 0 or height <= 0:
        raise ValueError(f"SVG boyutu geçersiz: {path}")
    return width / height


def validate_codes(plates, rows, project):
    codes = [plate["code"] for plate in plates]
    errors = []
    duplicates = sorted({code for code in codes if codes.count(code) > 1})
    if duplicates:
        errors.append("Aynı kod birden fazla levhada: " + ", ".join(duplicates))
    missing = [code for code in BASE_CODES if code not in codes]
    if missing:
        errors.append("Temel diyagramlar eksik: " + ", ".join(missing))
    drawings = {stem_code(path.stem) for path in project.uml.glob("*.svg")}
    if set(codes) - drawings:
        errors.append("Teknik çizimi olmayan levha: " + ", ".join(sorted(set(codes) - drawings)))
    if drawings - set(codes):
        errors.append("Levhası olmayan teknik çizim: " + ", ".join(sorted(drawings - set(codes))))
    bases = [code for code in codes if len(code) == 3]
    if bases != sorted(bases, key=lambda code: ("UE".index(code[0]), int(code[1:]))):
        errors.append("Temel kodlar U01…U15, E01… sırasında değil: " + ", ".join(bases))
    for index, code in enumerate(codes):
        if len(code) == 4:
            expected = code[:3] if code[3] == "b" else code[:3] + chr(ord(code[3]) - 1)
            previous = codes[index - 1] if index else None
            if previous != expected:
                errors.append(f"{code} levhası {expected} levhasının hemen ardından gelmeli.")
    referenced = {code for row in rows for code in CODE_RE.findall(row[2])}
    if referenced - set(codes):
        errors.append("Tablo 4'te levhası olmayan kod: " + ", ".join(sorted(referenced - set(codes))))
    if errors:
        raise ValueError("Diyagram dizini tutarsız:\n- " + "\n- ".join(errors))


def parse_source(project):
    source = project.source.read_text(encoding="utf-8")
    sequence_errors = check_sequences(source)
    if sequence_errors:
        raise ValueError("Şekil veya tablo numaraları tutarsız:\n- " + "\n- ".join(sequence_errors))
    parts = PLATE_HEADING.split(source)
    body = parts[0].strip()
    rows = [table_cells(line) for line in body.splitlines() if line.startswith("| IHT-")]
    baseline = [table_cells(line) for line in project.trace_source.read_text(encoding="utf-8").splitlines()
                if line.startswith("| IHT-")]
    if [[r[0], r[1], r[3], r[4]] for r in rows] != [r[:4] for r in baseline]:
        raise ValueError("Tablo 4 ile Aşama 2 izleri uyuşmuyor.")
    plates = []
    ordinal = 0
    for n in range(1, len(parts), 3):
        code, kind, description = parts[n:n + 3]
        paragraphs = description.strip().split("\n\n")
        if len(paragraphs) not in (5, 7):
            raise ValueError(f"{code}: levha 7 paragraf (teknik çizim ve okur görseli) veya 5 paragraf "
                             f"(yalnız teknik çizim) olmalı, {len(paragraphs)} paragraf var.")
        question, reading, alternative = paragraphs[:3]
        if not re.fullmatch(r"\*\*[^*].*\*\*", question):
            raise ValueError(f"{code}: ilk paragraf kalın yazılmış soru olmalı.")
        figures = []
        for index in range(3, len(paragraphs), 2):
            image = re.fullmatch(r"!\[(.+)\]\((.+)\)", paragraphs[index])
            if not image:
                raise ValueError(f"{code}: {index + 1}. paragraf ![alt](yol.svg) biçiminde görsel olmalı.")
            alt, path = image.groups()
            label = paragraphs[index + 1]
            ordinal += 1
            if not label.startswith(f"Figure {ordinal}. "):
                raise ValueError(f"{code} için şekil dizisi bozuk: 'Figure {ordinal}. ' bekleniyordu.")
            svg = ET.parse(project.base / path).getroot()
            accessible = svg.findtext(SVG_NS + "desc")
            if not accessible:
                raise ValueError(f"SVG açıklaması eksik: {path}")
            figures.append(dict(alt=alt, path=path, label=label, desc=accessible,
                                ratio=svg_ratio(svg, path)))
        technical = f"tasarim/uml/{code_stem(code)}.svg"
        if figures[0]["path"] != technical:
            raise ValueError(f"{code}: ilk görsel {technical} olmalı.")
        related = [row for row in rows if code in CODE_RE.findall(row[2])]
        if not related:
            raise ValueError(f"{code}: Tablo 4'ün karar ve görsel sütununda hiçbir satırda geçmiyor.")
        plates.append(dict(code=code, kind=kind, question=question.strip("*"), reading=reading,
                           alternative=alternative, figures=figures, rows=related))
    validate_codes(plates, rows, project)
    return body, plates


def atlas_figure(fig, label):
    url = "../" + fig["path"]
    return (f'<figure><figcaption><strong>{esc(label)}</strong><span>{esc(fig["label"])}</span></figcaption>'
            f'<a href="{esc(url)}" aria-label="{esc(label + " · " + fig["alt"] + " · tam boy SVG")}">'
            f'<img src="{esc(url)}" alt="{esc(fig["desc"])}" loading="lazy"></a>'
            f'<a class="original" href="{esc(url)}">{esc(label)} · tam boy SVG</a></figure>')


def join_tr(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " ve " + items[-1]


def directory_summary(plates):
    """Directory sentence computed from the plates, e.g. '14 UML türü için 15 görünüm, …'."""
    uml = [plate for plate in plates if plate["code"].startswith("U")]
    families = {plate["kind"].split(" · ")[0] for plate in uml}
    extras = []
    for plate in plates:
        if plate["code"].startswith("E"):
            family = plate["kind"].split(" · ")[0]
            name = EXTRA_VIEW_NAMES.get(family, family[:1].lower() + family[1:])
            if name not in extras:
                extras.append(name)
    text = f"{len(families)} UML türü için {len(uml)} görünüm"
    if extras:
        text += ", ayrıca " + join_tr(extras)
    text += "."
    single = sum(len(plate["figures"]) == 1 for plate in plates)
    if single:
        text += (f" {len(plates) - single} görünümde okur görseli ile teknik çizim yan yana, "
                 f"{single} görünümde yalnız teknik çizim yer alır.")
    return text + " Her görselin düzenlenebilir özgün dosyasını tam boy açabilirsin."


def write_atlas(plates, edition, site):
    directory = []
    panels = []
    for plate in plates:
        code = plate["code"]
        anchor = code.lower()
        directory.append(f'<li><a href="#{anchor}"><span>{code}</span> {esc(plate["kind"])}</a></li>')
        trace = "".join(f'<li><a href="dogrulama.html#{r[1]}">{r[1]} · {r[3]} · {r[4]}</a></li>'
                        for r in plate["rows"])
        technical = atlas_figure(plate["figures"][0], "Technical drawing")
        if len(plate["figures"]) == 2:
            pair = f'<div class="pair">{atlas_figure(plate["figures"][1], "Reader visual")}{technical}</div>'
        else:
            pair = f'<div class="pair single">{technical}</div>'
        panels.append(
            f'<section class="study" id="{anchor}" aria-labelledby="baslik-{anchor}">'
            f'<p class="eyebrow">{code} · {esc(plate["kind"])}</p><h2 id="baslik-{anchor}">{esc(plate["question"])}</h2>'
            f'<p class="reading">{inline(plate["reading"])}</p>{pair}'
            f'<p class="variant">{inline(plate["alternative"])}</p><details><summary>İlgili gereksinimler ve kabul senaryoları</summary>'
            f'<ul class="traces">{trace}</ul></details><a class="back" href="#dizin">Diyagram dizinine dön ↑</a></section>')
    hero = next((p for p in plates if p["code"] == "U05" and len(p["figures"]) == 2), None)
    if hero:
        hero_alt = "Aynı ilk okuyuşun iki inceleme notu ve ikinci bir okuyuşla karşılaştırması"
        hero_caption = "Örnek · İki inceleme geçmişimde kaç deneme eder? →"
    else:
        hero = next((p for p in plates if len(p["figures"]) == 2), plates[0])
        hero_alt, hero_caption = hero["figures"][-1]["desc"], f'Örnek · {hero["question"]} →'
    cover_image = "../" + hero["figures"][-1]["path"]
    hero_anchor = hero["code"].lower()
    atlas = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sistem tasarımını incelemek · VocalScope</title><link rel="stylesheet" href="alan.css"><link rel="stylesheet" href="tasarim.css"></head>
<body><a class="skip-link" href="#icerik">İçeriğe geç</a>
<header class="site-header"><div class="masthead"><a class="brand" href="index.html">VocalScope</a><nav aria-label="Çalışma alanı">
<a href="index.html">Sistem gereksinimleri</a><a href="dogrulama.html">Doğrulama ve iş planı</a><a aria-current="page" href="tasarim.html">Sistem tasarımı</a><a href="mimari.html">Mimari ve araçlar</a></nav></div></header>
<main id="icerik" class="container"><div class="design-hero"><div><p class="eyebrow">{esc(edition)}</p>
<h1>Bir ses kaydının izini sür</h1><p class="intro">Kaydettiğinde, bir aralığı dinlediğinde veya geçmişini açtığında içeride ne oluyor? Her soruyu önce bir örnekle, sonra aynı olayın teknik çizimiyle inceleyebilirsin.</p>
<p class="hero-actions"><a href="#dizin">Diyagramları incele ↓</a><a href="../03-sistem-tasarimi.pdf">Raporu aç (PDF)</a></p></div>
<figure class="hero-example"><a href="#{hero_anchor}"><img src="{esc(cover_image)}" alt="{esc(hero_alt)}"></a>
<figcaption><a href="#{hero_anchor}">{esc(hero_caption)}</a></figcaption></figure></div>
<nav id="dizin" class="directory" aria-labelledby="dizin-baslik"><h2 id="dizin-baslik">Diyagram dizini</h2>
<p>{esc(directory_summary(plates))}</p>
<ol>{"".join(directory)}</ol></nav>{"".join(panels)}
<section id="kaynaklar" class="study"><h2>Tasarımın kaynakları</h2><ul class="source-links">
<li><a href="../03-sistem-tasarimi.md">Ana rapor (Markdown)</a></li><li><a href="../03-sistem-tasarimi.pdf">Ders nüshası (PDF)</a></li>
<li><a href="../tasarim/sozlesmeler/veri-sozlugu.md">Veri sözlüğü</a></li><li><a href="../tasarim/sozlesmeler/veri-modeli.sql">Fiziksel şema (SQL)</a></li>
<li><a href="../tasarim/sozlesmeler/openapi.yaml">Servis sözleşmesi (OpenAPI)</a></li>
<li><a href="../../tools/render_uml.py">Teknik şekillerin çizim kaynağı</a></li></ul></section></main>
<footer class="site-footer"><div class="container">VocalScope · Sistem Tasarım Raporu · {esc(edition)}</div></footer></body></html>"""
    (site / "tasarim.html").write_text(atlas, encoding="utf-8", newline="\n")


def code_links(codes):
    """Table cell hook: in the 4- and 5-column tables, link plate codes to their plates."""
    def link(rendered, columns):
        if columns not in (4, 5):
            return rendered
        return CODE_RE.sub(lambda m: f'<a href="#{m[1].lower()}">{m[1]}</a>' if m[1] in codes else m[0], rendered)
    return link


PLATE_TEXT_CSS = """
.plate-text {break-inside:avoid;margin-top:8pt;}
.plate-text h3 {font-size:13pt;margin:10pt 0 4pt;}
.plate-text .evidence {font-size:11pt;border-top:.5pt solid #b4c2c2;padding-top:3pt;}
"""


def design_document(body, plates, project):
    codes = {plate["code"] for plate in plates}
    blocks = [render_markdown(body, figure_base=project.base, cell_hook=code_links(codes))]
    for plate in plates:
        evidence = ", ".join(row[1] for row in plate["rows"])
        # Okuma metni şekil sayfasından önce akan bir blokta durur. Böylece şekil
        # sayfasının tamamı çizime kalır ve basılı yazı okunur boyutta kalır.
        blocks.append(f'<section class="plate-text"><h3>{plate["code"]} · {esc(plate["kind"])}</h3>'
                      f'<p><strong>{esc(plate["question"])}</strong></p>'
                      f'<p>{inline(plate["reading"])}</p><p>{inline(plate["alternative"])}</p>'
                      f'<p class="evidence">Linked in Table 4 · {evidence}</p></section>')
        for index, fig in enumerate(plate["figures"]):
            src = base64.b64encode((project.base / fig["path"]).read_bytes()).decode("ascii")
            name = "Technical drawing" if index == 0 else "Reader visual"
            identifier = plate["code"].lower() + ("-okur" if index else "")
            page = "plate" if fig["ratio"] >= LANDSCAPE_RATIO else "plate plate-tall"
            blocks.append(f'<section class="{page}" id="{identifier}"><p class="kind">{plate["code"]} · {esc(plate["kind"])} · {name}</p>'
                          f'<p class="caption">{esc(fig["label"])}</p>'
                          f'<img src="data:image/svg+xml;base64,{src}" alt="{esc(fig["desc"])}"></section>')
    return print_document(TITLE, print_style(TITLE, PLATE_TEXT_CSS), "".join(blocks))


def plate_markers(plates):
    markers = []
    for plate in plates:
        head = f'{plate["code"]} · {plate["kind"]}'
        children = [("Reader visual", head + " · Reader visual")] if len(plate["figures"]) == 2 else []
        markers.append((head, head + " · Technical drawing", children))
    return markers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas-only", action="store_true", help="Yalnız çevrimdışı HTML alanını güncelle.")
    parser.add_argument("--browser", help="Chrome, Chromium veya Edge çalıştırılabilir dosyası.")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="docs/ klasörünü içeren depo kökü (varsayılan: bu deponun kökü).")
    parser.add_argument("--source", type=Path,
                        help="Markdown kaynağı (varsayılan: <kök>/docs/03-sistem-tasarimi.md).")
    parser.add_argument("--html-out", type=Path, help="Baskı HTML'ini bu dosyaya yaz ve PDF üretme (hata ayıklama).")
    parser.add_argument("--pdf-out", type=Path, help="PDF çıktısının yolu (varsayılan: kaynağın yanındaki .pdf).")
    args = parser.parse_args()
    project = Project(args.root, args.source)
    body, plates = parse_source(project)
    edition = re.search(r"^\*\*(Phase 3 · .+?)\*\*", body, re.MULTILINE)
    if not edition:
        raise ValueError("Kaynakta **Aşama 3 · …** sürüm satırı yok.")
    edition = edition.group(1)
    write_atlas(plates, edition, project.site)
    if args.html_out:
        args.html_out.write_text(design_document(body, plates, project), encoding="utf-8", newline="\n")
    elif not args.atlas_only:
        with tempfile.TemporaryDirectory(prefix="vocalscope-tasarim-", ignore_cleanup_errors=True) as work:
            work = Path(work)
            draft = work / "draft.pdf"
            page = work / "report.html"
            page.write_text(design_document(body, plates, project), encoding="utf-8", newline="\n")
            print_pdf(page, draft, browser_path(args.browser))
            finish_pdf(draft, output=args.pdf_out or project.source.with_suffix(".pdf"), link_base=work,
                       title=TITLE, author=AUTHOR, subject=edition,
                       outline_titles=re.findall(r"^## (.+)$", body, re.MULTILINE),
                       plate_markers=plate_markers(plates))
    single = sum(len(plate["figures"]) == 1 for plate in plates)
    print(f"{len(plates)} diyagram görünümü yayımlandı ({len(plates) - single} görsel çifti, "
          f"{single} yalnız teknik çizim).")


if __name__ == "__main__":
    main()
