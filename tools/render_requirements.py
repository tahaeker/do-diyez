"""Render the system requirements Markdown as a selectable-text A4 PDF."""

import argparse
from hashlib import sha256
from html import escape
from io import BytesIO
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, TableStyle


SOURCE = Path(__file__).resolve().parents[1] / "docs" / "02-sistem-gereksinimleri.md"
FONT = "RequirementsTimes"
INK = colors.HexColor("#202020")
HEADING = re.compile(r"^(#{1,3})\s+(.*)$")
CAPTION = re.compile(r"^Tablo\s+\d+\.\s")
REQUIREMENT = re.compile(r"^\*\*(?:FR|OLC|VER|SRV|NFR|KST)-\d+\b")
LIST_ITEM = re.compile(r"^([-+*]|\d+[.)])\s+(.*)$")
INLINE = re.compile(
    r"\\(?P<literal>[\\*_\[\]|])"
    r"|\[(?P<label>[^\]]+)\]\((?P<url><[^>]+>|[^\s)]+)\)"
    r"|\*\*(?P<bold>.+?)\*\*|__(?P<bold_under>.+?)__"
    r"|\*(?P<italic>[^*]+)\*|(?<!\w)_(?P<italic_under>[^_]+)_(?!\w)"
)


def register_fonts(folder):
    files = {
        "": "times.ttf",
        "-Bold": "timesbd.ttf",
        "-Italic": "timesi.ttf",
        "-BoldItalic": "timesbi.ttf",
    }
    for suffix, filename in files.items():
        path = folder / filename
        if not path.is_file():
            raise ValueError(f"Times New Roman font dosyası bulunamadı: {path}")
        pdfmetrics.registerFont(TTFont(FONT + suffix, str(path)))
    pdfmetrics.registerFontFamily(
        FONT, normal=FONT, bold=FONT + "-Bold", italic=FONT + "-Italic",
        boldItalic=FONT + "-BoldItalic",
    )


def inline_markup(text):
    parts = []
    end = 0
    for match in INLINE.finditer(text):
        parts.append(escape(text[end:match.start()]))
        if match["literal"]:
            parts.append(escape(match["literal"]))
        elif match["label"]:
            label = inline_markup(match["label"])
            url = match["url"].strip("<>")
            target = urlsplit(url)
            if not target.scheme or target.scheme in {"https", "http", "mailto"}:
                label = f'<link href="{escape(url, quote=True)}"><u>{label}</u></link>'
            parts.append(label)
        elif match["bold"] or match["bold_under"]:
            inner = inline_markup(match["bold"] or match["bold_under"])
            parts.append(f"<b>{inner}</b>")
        else:
            inner = inline_markup(match["italic"] or match["italic_under"])
            parts.append(f"<i>{inner}</i>")
        end = match.end()
    parts.append(escape(text[end:]))
    return "".join(parts)


def make_styles():
    body = ParagraphStyle(
        "Body", fontName=FONT, textColor=INK, fontSize=12, leading=18,
        spaceAfter=8, allowWidows=0, allowOrphans=0,
    )
    return {
        "body": body,
        "h1": ParagraphStyle(
            "Title", parent=body, fontName=FONT + "-Bold",
            spaceAfter=12, keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "Section", parent=body, fontName=FONT + "-Bold",
            spaceBefore=12, spaceAfter=4, keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "Subsection", parent=body, fontName=FONT + "-Bold",
            spaceBefore=7, spaceAfter=4, keepWithNext=True,
        ),
        "caption": ParagraphStyle(
            "TableCaption", parent=body, fontName=FONT + "-Bold",
            spaceBefore=6, spaceAfter=5, keepWithNext=True,
        ),
        "cell": ParagraphStyle("Cell", parent=body, spaceAfter=0),
        "th": ParagraphStyle("TableHeader", parent=body, fontName=FONT + "-Bold", spaceAfter=0),
        "list": ParagraphStyle(
            "ListItem", parent=body, leftIndent=23, bulletIndent=2,
            bulletFontName=FONT, bulletFontSize=12, spaceAfter=3,
        ),
    }


def table_cells(line):
    line = line.strip().removeprefix("|")
    if line.endswith("|") and not line.endswith(r"\|"):
        line = line[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]


def starts_table(lines, index):
    if index + 1 >= len(lines) or "|" not in lines[index]:
        return False
    header = table_cells(lines[index])
    separator = table_cells(lines[index + 1])
    return len(header) in (2, 3) and len(header) == len(separator) and all(
        re.fullmatch(r":?-{3,}:?", cell) for cell in separator
    )


def read_table(lines, index, styles, width):
    header = table_cells(lines[index])
    index += 2
    data = [[Paragraph(inline_markup(cell), styles["th"]) for cell in header]]
    while index < len(lines) and "|" in lines[index] and lines[index].strip():
        cells = table_cells(lines[index])
        cells = (cells + [""] * len(header))[:len(header)]
        data.append([Paragraph(inline_markup(cell), styles["cell"]) for cell in cells])
        index += 1

    fractions = (0.28, 0.72) if len(header) == 2 else (0.17, 0.36, 0.47)
    style = TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f0f0f0")),
        ("LINEABOVE", (0, 0), (-1, 0), 0.6, INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.35, colors.HexColor("#b5b5b5")),
    ])
    return LongTable(
        data, colWidths=[width * fraction for fraction in fractions],
        repeatRows=1, splitByRow=1, splitInRow=1, style=style, hAlign="LEFT",
        spaceAfter=10,
    ), index


class RequirementsDocument(SimpleDocTemplate):
    """Attach the outline to the physical pages holding the headings."""

    def afterFlowable(self, flowable):
        if hasattr(flowable, "outline"):
            title, key, level = flowable.outline
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level)


class RequirementParagraph(Paragraph):
    """Keep a requirement's identifier and its acceptance rule on one page."""

    def split(self, availWidth, availHeight):
        return []


def make_story(markdown, width):
    styles = make_styles()
    lines = markdown.splitlines()
    story = []
    index = 0
    outline_depth = 0
    title = None
    while index < len(lines):
        line = lines[index]
        heading = HEADING.match(line)
        item = LIST_ITEM.match(line)
        if not line.strip():
            index += 1
        elif heading:
            marker, label = heading.groups()
            level = len(marker)
            paragraph = Paragraph(inline_markup(label), styles[f"h{level}"])
            plain = paragraph.getPlainText()
            if title is None:
                title = plain
            outline_level = min(level - 1, outline_depth)
            paragraph.outline = plain, f"section-{index}", outline_level
            outline_depth = outline_level + 1
            story.append(paragraph)
            index += 1
        elif starts_table(lines, index):
            table, index = read_table(lines, index, styles, width)
            story.append(table)
        elif item:
            marker, item_text = item.groups()
            bullet = marker if marker[0].isdigit() else "•"
            story.append(Paragraph(inline_markup(item_text), styles["list"], bulletText=bullet))
            index += 1
        else:
            paragraph_lines = [line.strip()]
            index += 1
            while (
                index < len(lines) and lines[index].strip()
                and not HEADING.match(lines[index])
                and not LIST_ITEM.match(lines[index])
                and not starts_table(lines, index)
            ):
                paragraph_lines.append(lines[index].strip())
                index += 1
            text = " ".join(paragraph_lines)
            style = styles["caption"] if CAPTION.match(text) else styles["body"]
            paragraph_type = RequirementParagraph if REQUIREMENT.match(text) else Paragraph
            story.append(paragraph_type(inline_markup(text), style))
    if not story:
        raise ValueError("Markdown kaynağı boş.")
    return story, title


def publish(source, output, font_folder):
    raw = source.read_bytes()
    register_fonts(font_folder)
    buffer = BytesIO()
    doc = RequirementsDocument(
        buffer, pagesize=A4, leftMargin=58, rightMargin=58,
        topMargin=54, bottomMargin=52, pageCompression=1, lang="tr-TR",
        creator="VocalScope", initialFontName=FONT, initialFontSize=12, initialLeading=18,
    )
    markdown = raw.decode("utf-8-sig")
    story, title = make_story(markdown, doc.width - 12)
    doc.title = title or source.stem
    author = re.search(r"^Proje ekibi:\s*(.+?)\.?$", markdown, re.MULTILINE)
    if author:
        doc.author = author.group(1).strip()
    doc.subject = f"Markdown SHA256: {sha256(raw).hexdigest()}"

    def page_number(canvas, document):
        canvas.saveState()
        canvas.setFillColor(INK)
        canvas.setFont(FONT, 12)
        if document.page > 1:
            canvas.drawString(document.leftMargin + 6, A4[1] - 32, "VocalScope")
            canvas.drawRightString(A4[0] - document.rightMargin - 6, A4[1] - 32, "Sistem Gereksinimleri Raporu")
            canvas.setStrokeColor(colors.HexColor("#b5b5b5"))
            canvas.setLineWidth(0.4)
            canvas.line(document.leftMargin + 6, A4[1] - 41, A4[0] - document.rightMargin - 6, A4[1] - 41)
        canvas.drawRightString(A4[0] - document.rightMargin - 6, 28, str(document.page))
        canvas.restoreState()

    doc.build(story, onFirstPage=page_number, onLaterPages=page_number)
    output.write_bytes(buffer.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE, help="Markdown kaynağı")
    parser.add_argument("--output", type=Path, help="PDF yolu, varsayılan olarak kaynağın yanında")
    parser.add_argument(
        "--font-dir", type=Path,
        default=Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
        help="Times New Roman dosyalarının bulunduğu klasör",
    )
    args = parser.parse_args()
    output = args.output or args.source.with_suffix(".pdf")
    if output.resolve() == args.source.resolve():
        parser.error("PDF çıktı yolu Markdown kaynağından farklı olmalı.")
    try:
        publish(args.source, output, args.font_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(output)


if __name__ == "__main__":
    main()
