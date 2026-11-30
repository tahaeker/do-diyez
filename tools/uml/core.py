"""UML şekilleri için ortak çizim çekirdeği.

Bu modül renk paletini, hedef klasörü, ``Diagram`` sınıfını ve şekil ailelerinin
paylaştığı yardımcıları içerir. Var olan yöntemlerin çıktısı bayt düzeyinde
korunur. Yeni yardımcılar yalnız kullanıldıklarında ek ``<marker>`` tanımı ekler.

Kısa örnek::

    from .core import Diagram, BLUE, TEAL

    d = Diagram("04b", "Sınıf", "Örnek", "Açıklama", 400, width=1200)
    h = d.typed_class(40, 110, 260, "Deneme", ["+ kimlik : UUID"], ["+ sakla() : void"])
    d.composition([(300, 140), (420, 140)], end_mult="0..*", start_mult="1")
    d.write()
"""

import sys
import unicodedata
from math import hypot
from pathlib import Path
from xml.sax.saxutils import escape


DEFAULT_TARGET = Path(__file__).resolve().parents[2] / "docs" / "tasarim" / "uml"
TARGET = DEFAULT_TARGET
INK = "#192c42"
LINE = "#344e6e"
MUTED = "#4a5f76"
PAPER = "#fcfdff"
WHITE = "#ffffff"
BLUE = "#eaf3fd"
TEAL = "#e8f6f2"
AMBER = "#fff3dc"
RED = "#fff0ee"
BOUNDARY = "#9b3a2f"

LINT = {"strict": False, "warnings": 0, "enabled": True}


def set_target(path=None):
    """Çıktı klasörünü değiştirir. ``None`` varsayılan docs/tasarim/uml klasörüne döner.

    Örnek: ``core.set_target(tmp_path)`` sonrası ``Diagram.write()`` oraya yazar.
    """
    global TARGET
    TARGET = Path(path) if path is not None else DEFAULT_TARGET
    return TARGET


def set_strict(flag=True):
    """``--strict`` bayrağı. Uyarıları yine yazar, çıkış kararını render_uml.py verir."""
    LINT["strict"] = bool(flag)


def lint_warning_count():
    """Bu süreçte yazılan lint uyarılarının sayısını döndürür."""
    return LINT["warnings"]


def reset_lint():
    """Uyarı sayacını sıfırlar (testler için)."""
    LINT["warnings"] = 0


# ---------------------------------------------------------------------------
# Metin ölçüsü
# ---------------------------------------------------------------------------

_ASCII = "".join(chr(c) for c in range(32, 127))
_REGULAR = [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
]
_BOLD = [
    278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611,
    975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556,
    333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
    611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584,
]
_EXTRA = {
    "ı": (278, 278), "«": (556, 556), "»": (556, 556), "·": (278, 278), "’": (222, 278),
    "‘": (222, 278), "“": (333, 500), "”": (333, 500), "–": (556, 556), "—": (1000, 1000),
    "…": (1000, 1000), "→": (1000, 1000), "←": (1000, 1000), "↔": (1000, 1000),
    "≤": (549, 549), "≥": (549, 549), "≠": (549, 549), "−": (584, 584), "×": (584, 584),
    "°": (400, 400), "±": (584, 584), "µ": (556, 611), "€": (556, 556), "…": (1000, 1000),
}
_WIDTHS = ({c: w for c, w in zip(_ASCII, _REGULAR)}, {c: w for c, w in zip(_ASCII, _BOLD)})


def text_width(value, size=19, weight=400):
    """Arial için metin genişliğini piksel olarak tahmin eder.

    Helvetica/Arial AFM genişliklerini kullanır. Türkçe harfler (ç, ğ, ı, İ, ö, ş, ü)
    taban harfin genişliğini alır. Tanınmayan karakter normalde 0.56, kalınsa 0.6 em sayılır.

    Örnek: ``text_width("Kayıt sahibi", 17, 700)`` → yaklaşık 98.
    """
    bold = int(weight) >= 600
    table = _WIDTHS[1 if bold else 0]
    total = 0
    for ch in str(value):
        if ch in table:
            total += table[ch]
        elif ch in _EXTRA:
            total += _EXTRA[ch][1 if bold else 0]
        else:
            base = unicodedata.normalize("NFD", ch)
            if base and base[0] in table:
                total += table[base[0]]
            elif unicodedata.combining(ch):
                continue
            else:
                total += 600 if bold else 560
    return total * size / 1000


def text_block_width(values, size=19, weight=400):
    """Birden çok satırın en geniş olanının genişliği."""
    return max((text_width(v, size, weight) for v in values), default=0)


def fit_width(values, size=19, weight=700, pad=14, min_w=0):
    """Satırları iki yanda ``pad`` boşlukla taşıyan kutu genişliği (tam sayı)."""
    if isinstance(values, str):
        values = [values]
    return max(min_w, int(round(text_block_width(values, size, weight) + 2 * pad)))


def line_step(size):
    """Satır aralığı: yazı boyunun yaklaşık 1.35 katı."""
    return int(round(size * 1.35))


def fit_box(values, size=19, weight=700, pad_x=14, pad_y=10, step=None, min_w=0, min_h=0):
    """Metne göre kutu ölçüsü döndürür: ``(w, h)``.

    Örnek: ``w, h = fit_box(["Analiz", "işleyicisi"], 17)``
    """
    if isinstance(values, str):
        values = [values]
    step = step or line_step(size)
    w = fit_width(values, size, weight, pad_x, min_w)
    h = int(round(size * 0.8 + step * (len(values) - 1) + 2 * pad_y))
    return w, max(min_h, h)


def wrap(value, max_w, size=16, weight=400):
    """Metni ``max_w`` pikseli aşmayacak satırlara böler (sözcük sınırında)."""
    words = str(value).split()
    out, cur = [], ""
    for word in words:
        trial = f"{cur} {word}" if cur else word
        if cur and text_width(trial, size, weight) > max_w:
            out.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        out.append(cur)
    return out


def _as_lines(values):
    if values is None:
        return []
    if isinstance(values, str):
        return [values]
    return list(values)


def _longest_mid(points):
    """En uzun parçanın orta noktası ve yatay olup olmadığı."""
    best = None
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = hypot(x2 - x1, y2 - y1)
        if best is None or length > best[0]:
            best = (length, (x1 + x2) / 2, (y1 + y2) / 2, abs(x2 - x1) >= abs(y2 - y1))
    return best[1], best[2], best[3]


def _unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = hypot(dx, dy) or 1
    return dx / length, dy / length


def _num(v):
    """Koordinatı gereksiz ondalık olmadan yazar."""
    v = round(v, 2)
    return int(v) if v == int(v) else v


# ---------------------------------------------------------------------------
# Ek işaretçiler (yalnız kullanıldıklarında defs içine eklenir)
# ---------------------------------------------------------------------------

BASE_MARKERS = {"ok", "dolu", "genel"}


def _marker(mid, view, ref_x, ref_y, body):
    w, h = view
    return (
        f'  <marker id="{mid}" viewBox="0 0 {w} {h}" refX="{ref_x}" refY="{ref_y}" '
        f'markerWidth="{w}" markerHeight="{h}" markerUnits="userSpaceOnUse" orient="auto">\n'
        f"    {body}\n  </marker>"
    )


def _crow_parts(card):
    """Kaz ayağı ucu; varlık kenarı x=24'te, çizgi soldan gelir."""
    bar = lambda x: f"M {x} 2 L {x} 14"
    crow = lambda x: f"M {x} 8 L 24 1 M {x} 8 L 24 15"
    if card == "1":
        return [bar(13), bar(18)], None
    if card == "0..1":
        return [bar(18)], (9, 8)
    if card == "1..*":
        return [crow(12), bar(7)], None
    if card == "0..*":
        return [crow(14)], (7, 8)
    raise ValueError(f"bilinmeyen kardinalite: {card}")


def _crow_marker(card, start):
    paths, circle = _crow_parts(card)
    if start:
        # Başlangıç ucu için x ekseninde yansıt: varlık kenarı x=0'a gelir.
        def mirror(d):
            toks = d.split()
            return " ".join(str(24 - int(t)) if i % 3 == 1 else t for i, t in enumerate(toks))
        paths = [mirror(p) for p in paths]
        circle = (24 - circle[0], circle[1]) if circle else None
    body = f'<path d="{" ".join(paths)}" fill="none" stroke="{LINE}" stroke-width="1.6" stroke-linecap="round"/>'
    if circle:
        body += f'\n    <circle cx="{circle[0]}" cy="{circle[1]}" r="4" fill="{WHITE}" stroke="{LINE}" stroke-width="1.6"/>'
    return _marker(_crow_id(card, start), (24, 16), 1 if start else 23, 8, body)


_CARD_KEY = {"1": "1", "0..1": "01", "1..*": "1n", "0..*": "0n", "*": "0n"}


def _crow_id(card, start):
    return f"kaz_{_CARD_KEY[card]}_{'bas' if start else 'son'}"


EXTRA_MARKERS = {
    "elmas_dolu": _marker("elmas_dolu", (22, 12), 1, 6,
                          f'<path d="M 1 6 L 11 1 L 21 6 L 11 11 Z" fill="{LINE}" stroke="{LINE}" stroke-width="1.4" stroke-linejoin="round"/>'),
    "elmas_bos": _marker("elmas_bos", (22, 12), 1, 6,
                         f'<path d="M 1 6 L 11 1 L 21 6 L 11 11 Z" fill="{WHITE}" stroke="{LINE}" stroke-width="1.6" stroke-linejoin="round"/>'),
    "ok_bas": _marker("ok_bas", (12, 12), 1, 6,
                      f'<path d="M 11 1 L 1 6 L 11 11" fill="none" stroke="{LINE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'),
}
for _card in ("1", "0..1", "1..*", "0..*"):
    for _start in (True, False):
        EXTRA_MARKERS[_crow_id(_card, _start)] = _crow_marker(_card, _start)


def _warn(msg):
    LINT["warnings"] += 1
    try:
        print(msg, file=sys.stderr)
    except UnicodeEncodeError:
        print(msg.encode("ascii", "backslashreplace").decode("ascii"), file=sys.stderr)


class Diagram:
    def __init__(self, number, kind, title, desc, height, width=880):
        code = number if number.startswith("E") else f"UML-{number}"
        self.width = width
        self.height = height
        self._texts = []
        self._boxes = []
        self._extra_markers = []
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="baslik aciklama" xml:lang="tr">',
            f'<title id="baslik">{code} · {escape(kind)} · {escape(title)}</title>',
            f'<desc id="aciklama">{escape(desc)}</desc>',
            f'''<defs>
  <marker id="ok" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 11 6 L 1 11" fill="none" stroke="{LINE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
  <marker id="dolu" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 13 7 L 1 13 Z" fill="{LINE}"/>
  </marker>
  <marker id="genel" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 15 8 L 1 15 Z" fill="{WHITE}" stroke="{LINE}" stroke-width="1.6" stroke-linejoin="round"/>
  </marker>
</defs>
<g font-family="Arial, Helvetica, sans-serif" fill="{INK}" stroke-linejoin="round">''',
        ]
        self.number = number
        self.rect(0, 0, width, height, PAPER, stroke="none")
        upper_kind = kind.replace("i", "İ").upper()
        self.text(25, 29, f"{code} · {upper_kind}", size=15, weight=700, color=MUTED)
        self.text(25, 60, title, size=29, weight=700)
        self.line([(25, 77), (width - 25, 77)], color="#cfdae7", width=1)

    # -- izleme (lint) ------------------------------------------------------

    def _track_box(self, x0, y0, x1, y1, what):
        self._boxes.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), what))

    def _track_text(self, x, y, value, size, anchor, weight, halo=False):
        w = text_width(value, size, weight)
        x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        self._texts.append((x0, y - 0.76 * size, x0 + w, y + 0.04 * size, str(value), size, halo))

    def _use_marker(self, mid):
        if mid and mid not in BASE_MARKERS and mid not in self._extra_markers:
            if mid not in EXTRA_MARKERS:
                raise ValueError(f"bilinmeyen işaretçi: {mid}")
            self._extra_markers.append(mid)
        return mid

    # -- özgün temel yöntemler (çıktısı değişmez) -------------------------

    def text(self, x, y, value, size=19, *, anchor="start", weight=400, color=INK, underline=False, halo=False):
        self._text(x, y, value, size, anchor=anchor, weight=weight, color=color, underline=underline, halo=halo)

    def _text(self, x, y, value, size=19, *, anchor="start", weight=400, color=INK, underline=False,
              halo=False, italic=False):
        decoration = ' text-decoration="underline"' if underline else ""
        outline = f' stroke="{PAPER}" stroke-width="5" paint-order="stroke fill"' if halo else ""
        style = ' font-style="italic"' if italic else ""
        self._track_text(x, y, value, size, anchor, weight, halo)
        self.items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}"{decoration}{outline}{style}>{escape(str(value))}</text>'
        )

    def lines(self, x, y, values, *, size=19, step=25, anchor="start", weight=400, color=INK):
        for i, value in enumerate(values):
            self.text(x, y + i * step, value, size, anchor=anchor, weight=weight, color=color)

    def rect(self, x, y, w, h, fill=WHITE, *, radius=0, stroke=LINE, width=1.7, dashed=False):
        pattern = ' stroke-dasharray="8 6"' if dashed else ""
        self._track_box(x, y, x + w, y + h, "dikdörtgen")
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{pattern}/>'
        )

    def line(self, points, *, arrow="", dashed=False, color=LINE, width=1.7):
        coords = " ".join(f"{x},{y}" for x, y in points)
        pattern = ' stroke-dasharray="7 5"' if dashed else ""
        marker = f' marker-end="url(#{arrow})"' if arrow else ""
        self._use_marker(arrow)
        self._track_points(points, "çizgi")
        self.items.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round"{pattern}{marker}/>'
        )

    def _track_points(self, points, what):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        self._track_box(min(xs), min(ys), max(xs), max(ys), what)

    def ellipse(self, x, y, rx, ry, fill=WHITE):
        self._track_box(x - rx, y - ry, x + rx, y + ry, "elips")
        self.items.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{LINE}" stroke-width="1.7"/>')

    def polygon(self, points, fill=WHITE, *, stroke=LINE):
        coords = " ".join(f"{x},{y}" for x, y in points)
        self._track_points(points, "çokgen")
        self.items.append(f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')

    def node(self, x, y, w, h, *values, fill=BLUE, radius=10):
        self.rect(x, y, w, h, fill, radius=radius)
        self.lines(x + w / 2, y + h / 2 + 6 - 12 * (len(values) - 1), values, anchor="middle", weight=700, step=24)

    def initial(self, x, y):
        self.ellipse(x, y, 8, 8, INK)

    def final(self, x, y):
        self.ellipse(x, y, 12, 12)
        self.ellipse(x, y, 7, 7, INK)

    def flow_final(self, x, y):
        self.ellipse(x, y, 11, 11)
        self.line([(x-4,y-4),(x+4,y+4)])
        self.line([(x+4,y-4),(x-4,y+4)])

    def decision(self, x, y):
        self.polygon([(x, y-13), (x+19, y), (x, y+13), (x-19, y)], AMBER)

    def bar(self, x1, x2, y):
        self.rect(x1, y-3, x2-x1, 6, INK, stroke="none")

    def note(self, x, y, w, h, *values, fill=AMBER, size=18):
        self.polygon([(x,y), (x+w-15,y), (x+w,y+15), (x+w,y+h), (x,y+h)], fill)
        self.line([(x+w-15,y), (x+w-15,y+15), (x+w,y+15)])
        self.lines(x+12, y+25, values, size=size, step=23)

    def classifier(self, x, y, w, name, values=(), *, fill=BLUE, stereotype=None, instance=False):
        header = 58 if stereotype else 37
        height = header + (12 + 24 * len(values) if values else 0)
        self.rect(x, y, w, height, fill)
        if stereotype:
            self.text(x+w/2, y+22, stereotype, size=17, anchor="middle", color=MUTED)
        self.text(x+w/2, y+header-11, name, anchor="middle", weight=700, underline=instance)
        if values:
            self.line([(x,y+header), (x+w,y+header)])
            self.lines(x+11, y+header+25, values, size=17, step=24)
        return height

    def package(self, x, y, w, h, name, *, label=None, fill=BLUE, tab=103):
        self.polygon([(x,y+22),(x,y),(x+tab,y),(x+tab,y+22),(x+w,y+22),(x+w,y+h),(x,y+h)], fill)
        self.line([(x,y+22),(x+tab,y+22)])
        if label:
            self.text(x+12, y+49, label, size=16, color=MUTED)
            self.text(x+12, y+74, name, weight=700)
        else:
            self.text(x+12, y+52, name, weight=700)

    def frame(self, x, y, w, h, label, tab=135):
        self.rect(x, y, w, h, "none")
        self.polygon([(x,y),(x+tab,y),(x+tab,y+17),(x+tab-13,y+29),(x,y+29)], BLUE)
        self.text(x+9, y+21, label, size=16, weight=700)

    # -- yazma ve denetim ---------------------------------------------------

    def lint(self):
        """Uyarı iletilerini liste olarak döndürür; SVG'yi değiştirmez.

        Denetimler: (1) iki metin kutusu 2 px²'den çok çakışıyor, (2) öğe tuval dışına
        taşıyor, (3) yazı boyu 13'ten küçük, (4) halesiz metin en az 30×20 px bir
        dikdörtgenin kenarını kesiyor (kutudan taşan yazı). Metin kutusu tahminidir:
        genişlik ``text_width``, yükseklik 0.8 × boy (taban çizgisinin 0.76 üstü, 0.04 altı).
        Haleli çizgi etiketleri çizgi ve kutu kenarıyla değil, yalnız başka metinle karşılaştırılır.
        """
        code = self.number
        out = []
        W, H, tol = self.width, self.height, 1.0
        rects = [b for b in self._boxes[1:] if b[4] == "dikdörtgen" and b[2] - b[0] >= 30 and b[3] - b[1] >= 20]
        for x0, y0, x1, y1, value, size, halo in self._texts:
            if not halo:
                for bx0, by0, bx1, by1, _ in rects:
                    ix = min(x1, bx1) - max(x0, bx0)
                    iy = min(y1, by1) - max(y0, by0)
                    inside = x0 >= bx0 - tol and x1 <= bx1 + tol and y0 >= by0 - tol and y1 <= by1 + tol
                    if ix > 1 and iy > 1 and not inside:
                        out.append(f"{code}: metin kutu kenarını kesiyor ({bx0:.0f},{by0:.0f},{bx1:.0f},{by1:.0f}): \"{value}\"")
                        break
            if size < 13:
                out.append(f"{code}: yazı boyu {size} < 13: \"{value}\"")
            if x0 < -tol or y0 < -tol or x1 > W + tol or y1 > H + tol:
                out.append(f"{code}: metin tuval dışına taşıyor ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}): \"{value}\"")
        for x0, y0, x1, y1, what in self._boxes:
            if x0 < -tol or y0 < -tol or x1 > W + tol or y1 > H + tol:
                out.append(f"{code}: {what} tuval dışına taşıyor ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")
        texts = self._texts
        for i in range(len(texts)):
            a = texts[i]
            for b in texts[i + 1:]:
                ix = min(a[2], b[2]) - max(a[0], b[0])
                iy = min(a[3], b[3]) - max(a[1], b[1])
                if ix > 0 and iy > 0 and ix * iy > 2:
                    out.append(f"{code}: metin çakışması {ix * iy:.0f} px²: \"{a[4]}\" <-> \"{b[4]}\"")
        return out

    def write(self, target=None):
        """SVG'yi yazar. ``target`` verilmezse ``core.TARGET`` (bkz. ``set_target``)."""
        self.items += ["</g>", "</svg>", ""]
        if self._extra_markers:
            extra = "\n".join(EXTRA_MARKERS[m] for m in self._extra_markers)
            self.items[3] = self.items[3].replace("\n</defs>", "\n" + extra + "\n</defs>", 1)
        folder = Path(target) if target is not None else TARGET
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{self.number}.svg").write_text("\n".join(self.items), encoding="utf-8", newline="\n")
        if LINT["enabled"]:
            for msg in self.lint():
                _warn(f"uyarı: {msg}")

    # =======================================================================
    # Yeni yardımcılar
    # =======================================================================

    # -- genel --------------------------------------------------------------

    def label(self, x, y, value, size=15, *, anchor="middle", weight=400, color=INK, halo=True, italic=False):
        """Çizgi üstü etiket; kâğıt renginde hale ile. ``d.label(300, 140, "«use»")``"""
        self._text(x, y, value, size, anchor=anchor, weight=weight, color=color, halo=halo, italic=italic)

    def link(self, points, *, start=None, end=None, dashed=False, color=LINE, width=1.7, dash="7 5"):
        """İki ucunda işaretçi olabilen çoklu çizgi.

        ``start``/``end`` işaretçi kimliğidir: ok, dolu, genel, elmas_dolu, elmas_bos,
        ok_bas, kaz_<1|01|1n|0n>_<bas|son>. Örnek: ``d.link(pts, start="elmas_dolu", end="ok")``
        """
        coords = " ".join(f"{_num(x)},{_num(y)}" for x, y in points)
        pattern = f' stroke-dasharray="{dash}"' if dashed else ""
        ms = f' marker-start="url(#{self._use_marker(start)})"' if start else ""
        me = f' marker-end="url(#{self._use_marker(end)})"' if end else ""
        self._track_points(points, "çizgi")
        self.items.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round"{pattern}{ms}{me}/>'
        )

    def path(self, d, *, fill="none", stroke=LINE, width=1.7, dashed=False):
        """Ham SVG yolu (izlenmez). ``d.path("M 0 0 A 5 5 0 0 1 10 0")``"""
        pattern = ' stroke-dasharray="7 5"' if dashed else ""
        self.items.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{pattern}/>')

    def centered_lines(self, cx, cy, values, *, size=17, weight=700, step=None, color=INK):
        """Satırları (cx, cy) merkezine dikey ortalı yazar."""
        values = _as_lines(values)
        step = step or line_step(size)
        y0 = cy + size * 0.36 - step * (len(values) - 1) / 2
        for i, v in enumerate(values):
            self.text(_num(cx), _num(y0 + i * step), v, size, anchor="middle", weight=weight, color=color)

    def fit_node(self, x, y, *values, fill=BLUE, size=17, weight=700, pad_x=14, pad_y=10, min_w=0, min_h=0, radius=10):
        """Metne göre boyutlanan kutu çizer, ``(w, h)`` döndürür.

        Örnek: ``w, h = d.fit_node(40, 120, "Analiz", "işleyicisi", fill=TEAL)``
        """
        w, h = fit_box(values, size, weight, pad_x, pad_y, min_w=min_w, min_h=min_h)
        self.rect(x, y, w, h, fill, radius=radius)
        self.centered_lines(x + w / 2, y + h / 2, values, size=size, weight=weight)
        return w, h

    def _edge_label(self, points, value, size, label_at=None, anchor=None):
        if not value:
            return
        if label_at:
            self.label(label_at[0], label_at[1], value, size, anchor=anchor or "middle")
            return
        mx, my, horizontal = _longest_mid(points)
        if horizontal:
            self.label(_num(mx), _num(my - 8), value, size, anchor=anchor or "middle")
        else:
            self.label(_num(mx + 8), _num(my + size * 0.36), value, size, anchor=anchor or "start")

    # -- sınıf ------------------------------------------------------------------

    def _compartment(self, x, top, values, size, step, italic=False):
        for i, v in enumerate(values):
            self._text(x + 10, top + step * (i + 1) - 1, v, size, italic=italic)
        return step * len(values) + 8 if values else 12

    def typed_class(self, x, y, w, name, attrs=(), ops=(), *, stereotype=None, constraints=None,
                    fill=BLUE, abstract=False, size=16):
        """Üç bölmeli sınıf (ad / nitelikler / işlemler); yüksekliği döndürür.

        Görünürlük işaretini (+ - # ~) metne kendin yaz. Soyut sınıf adı italik olur.
        Örnek::

            h = d.typed_class(40, 110, 280, "Deneme",
                              ["- kimlik : UUID", "+ süre : int"],
                              ["+ sakla(ses : Ses) : void"],
                              stereotype="«entity»", constraints=["süre > 0"])
        """
        attrs, ops = list(attrs), list(ops)
        cons = _as_lines(constraints)
        step = line_step(size) + 0
        head = 56 if stereotype else 37
        attr_h = step * len(attrs) + 8 if attrs else 12
        op_h = step * len(ops) + 8 if ops else 12
        cons_h = step * len(cons) + 8 if cons else 0
        h = head + attr_h + op_h + cons_h
        self.rect(x, y, w, h, fill)
        if stereotype:
            self.text(_num(x + w / 2), y + 21, stereotype, size=15, anchor="middle", color=MUTED)
        self._text(_num(x + w / 2), y + head - 11, name, 18, anchor="middle", weight=700, italic=abstract)
        top = y + head
        self.line([(x, top), (x + w, top)])
        self._compartment(x, top, attrs, size, step)
        top += attr_h
        self.line([(x, top), (x + w, top)])
        self._compartment(x, top, ops, size, step)
        top += op_h
        if cons:
            self.line([(x, top), (x + w, top)], width=1)
            self._compartment(x, top, [c if c.startswith("{") else "{ " + c + " }" for c in cons], 14, step)
        return h

    def enum_class(self, x, y, w, name, literals, *, fill=AMBER, size=16):
        """«enumeration» sınıfı; değişmezleri tek bölmede listeler, yüksekliği döndürür.

        Örnek: ``d.enum_class(600, 110, 200, "AnalizDurumu", ["BEKLEMEDE", "HAZIR"])``
        """
        literals = list(literals)
        step = line_step(size)
        head = 56
        body = step * len(literals) + 8 if literals else 12
        h = head + body
        self.rect(x, y, w, h, fill)
        self.text(_num(x + w / 2), y + 21, "«enumeration»", size=15, anchor="middle", color=MUTED)
        self.text(_num(x + w / 2), y + head - 11, name, 18, anchor="middle", weight=700)
        self.line([(x, y + head), (x + w, y + head)])
        self._compartment(x, y + head, literals, size, step)
        return h

    def interface_class(self, x, y, w, name, ops=(), *, attrs=(), fill=WHITE, size=16):
        """«interface» sınıfı; işlemler bölmesiyle, yüksekliği döndürür.

        Örnek: ``d.interface_class(600, 300, 240, "SesDeposu", ["+ oku(aralık) : Bayt[*]"])``
        """
        attrs, ops = list(attrs), list(ops)
        step = line_step(size)
        head = 56
        attr_h = step * len(attrs) + 8 if attrs else 0
        op_h = step * len(ops) + 8 if ops else 12
        h = head + attr_h + op_h
        self.rect(x, y, w, h, fill)
        self.text(_num(x + w / 2), y + 21, "«interface»", size=15, anchor="middle", color=MUTED)
        self.text(_num(x + w / 2), y + head - 11, name, 18, anchor="middle", weight=700)
        top = y + head
        if attrs:
            self.line([(x, top), (x + w, top)])
            self._compartment(x, top, attrs, size, step)
            top += attr_h
        self.line([(x, top), (x + w, top)])
        self._compartment(x, top, ops, size, step)
        return h

    def _end_labels(self, p, q, role, mult, size, offset):
        ux, uy = _unit(p, q)
        bx, by = p[0] + ux * offset, p[1] + uy * offset
        if abs(ux) >= abs(uy):
            anchor = "start" if ux > 0 else "end"
            if mult:
                self.text(_num(bx), _num(by - 7), mult, size, anchor=anchor)
            if role:
                self.text(_num(bx), _num(by + 7 + size * 0.76), role, size, anchor=anchor)
        else:
            yy = by + size * 0.76 + 2 if uy > 0 else by - 3
            if mult:
                self.text(_num(bx + 7), _num(yy), mult, size, anchor="start")
            if role:
                self.text(_num(bx - 7), _num(yy), role, size, anchor="end")

    def association(self, points, *, kind="plain", start_role=None, start_mult=None, end_role=None,
                    end_mult=None, name=None, navigable=False, size=15):
        """İlişki çizgisi; iki uçta rol adı ve çokluk.

        ``kind``: plain | composition | aggregation (elmas ``points[0]`` ucunda, bütün tarafı).
        Çokluk yatay çizgide üstte, rol altta; dikeyde çokluk sağda, rol solda durur.
        Örnek::

            d.association([(320, 150), (460, 150)], kind="composition",
                          start_mult="1", end_mult="0..*", end_role="+sürümler")
        """
        start = {"composition": "elmas_dolu", "aggregation": "elmas_bos"}.get(kind)
        self.link(points, start=start, end="ok" if navigable else None)
        self._end_labels(points[0], points[1], start_role, start_mult, size, 28 if start else 8)
        self._end_labels(points[-1], points[-2], end_role, end_mult, size, 16 if navigable else 8)
        if name:
            self._edge_label(points, name, size)

    def composition(self, points, **kw):
        """Bileşim: dolu elmas ``points[0]`` (bütün) ucunda. Bkz. ``association``."""
        self.association(points, kind="composition", **kw)

    def aggregation(self, points, **kw):
        """Toplama: boş elmas ``points[0]`` (bütün) ucunda. Bkz. ``association``."""
        self.association(points, kind="aggregation", **kw)

    def dependency(self, points, keyword=None, *, label_at=None, size=15):
        """Bağımlılık: kesik çizgi, açık ok, isteğe bağlı «anahtar sözcük».

        Örnek: ``d.dependency([(100, 200), (300, 200)], "«use»")``
        """
        self.link(points, end="ok", dashed=True)
        self._edge_label(points, keyword, size, label_at)

    def realization(self, points, keyword=None, *, label_at=None, size=15):
        """Gerçekleştirme: kesik çizgi, boş üçgen (``points[-1]`` arayüz tarafı)."""
        self.link(points, end="genel", dashed=True)
        self._edge_label(points, keyword, size, label_at)

    def generalization(self, points):
        """Genelleme: sürekli çizgi, boş üçgen (``points[-1]`` üst sınıf)."""
        self.link(points, end="genel")

    # -- bileşen ve dağıtım ----------------------------------------------------

    _SIDES = {"right": (1, 0), "left": (-1, 0), "top": (0, -1), "bottom": (0, 1)}

    def _iface_label(self, cx, cy, r, label, side, size):
        if not label:
            return
        if side in ("left", "right"):
            self.text(_num(cx), _num(cy - r - 7), label, size, anchor="middle")
        else:
            self.text(_num(cx + r + 7), _num(cy + size * 0.36), label, size, anchor="start")

    def provided_interface(self, x, y, label=None, side="right", *, length=26, r=8, size=15):
        """Sağlanan arayüz (lolipop). (x, y) bileşen kenarındaki noktadır; daire merkezini döndürür.

        Örnek: ``d.provided_interface(300, 160, "KayıtAPI", "right")``
        """
        dx, dy = self._SIDES[side]
        self.line([(x, y), (_num(x + dx * length), _num(y + dy * length))])
        cx, cy = _num(x + dx * (length + r)), _num(y + dy * (length + r))
        self.ellipse(cx, cy, r, r)
        self._iface_label(cx, cy, r, label, side, size)
        return cx, cy

    def required_interface(self, x, y, label=None, side="right", *, length=26, r=12, size=15):
        """Gereken arayüz (yuva / yarım çember). Yuvanın merkezini döndürür.

        Lolipopu aynı merkeze koyarsan bağlantı (assembly) oluşur.
        Örnek: ``d.required_interface(500, 160, "KayıtAPI", "left")``
        """
        dx, dy = self._SIDES[side]
        self.line([(x, y), (_num(x + dx * length), _num(y + dy * length))])
        cx, cy = _num(x + dx * (length + r)), _num(y + dy * (length + r))
        if side == "right":
            arc = f"M {cx} {_num(cy - r)} A {r} {r} 0 0 0 {cx} {_num(cy + r)}"
        elif side == "left":
            arc = f"M {cx} {_num(cy - r)} A {r} {r} 0 0 1 {cx} {_num(cy + r)}"
        elif side == "top":
            arc = f"M {_num(cx - r)} {cy} A {r} {r} 0 0 0 {_num(cx + r)} {cy}"
        else:
            arc = f"M {_num(cx - r)} {cy} A {r} {r} 0 0 1 {_num(cx + r)} {cy}"
        self.path(arc, width=1.8)
        self._track_box(cx - r, cy - r, cx + r, cy + r, "yuva")
        self._iface_label(cx, cy, r, label, side, size)
        return cx, cy

    def port(self, x, y, label=None, typed=None, *, s=12, label_pos="above", fill=WHITE, size=15):
        """Port: (x, y) merkezli kare. Etiket "ad : Tür" biçiminde yazılır.

        ``label_pos``: above | below | left | right. Örnek: ``d.port(300, 200, "iş", "İşKuyruğu")``
        """
        self.rect(_num(x - s / 2), _num(y - s / 2), s, s, fill)
        text = " : ".join(v for v in (label, typed) if v) if label else (f": {typed}" if typed else None)
        if not text:
            return
        if label_pos == "above":
            self.text(x, _num(y - s / 2 - 6), text, size, anchor="middle")
        elif label_pos == "below":
            self.text(x, _num(y + s / 2 + 4 + size * 0.76), text, size, anchor="middle")
        elif label_pos == "left":
            self.text(_num(x - s / 2 - 6), _num(y + size * 0.36), text, size, anchor="end")
        else:
            self.text(_num(x + s / 2 + 6), _num(y + size * 0.36), text, size, anchor="start")

    def _component_icon(self, x, y):
        self.rect(x, y, 17, 18, WHITE, width=1.3)
        self.rect(x - 3, y + 3, 8, 4, WHITE, width=1.1)
        self.rect(x - 3, y + 10, 8, 4, WHITE, width=1.1)

    def component_box(self, x, y, w, h, name, *, stereotype="«component»", fill=BLUE, extra=(), size=18):
        """«component» anahtar sözcüklü, sağ üstte bileşen simgeli kutu.

        ``extra`` satırları adın altına 15 boyutla yazılır.
        Örnek: ``d.component_box(40, 120, 240, 90, "Kayıt", extra=["ses biriktirme"])``
        """
        self.rect(x, y, w, h, fill)
        self._component_icon(x + w - 28, y + 10)
        top = y + 24
        if stereotype:
            self.text(_num(x + w / 2), top, stereotype, 15, anchor="middle", color=MUTED)
            top += 24
        self.text(_num(x + w / 2), top, name, size, anchor="middle", weight=700)
        for i, v in enumerate(_as_lines(extra)):
            self.text(_num(x + w / 2), top + 22 * (i + 1), v, 15, anchor="middle")

    def node3d(self, x, y, w, h, name, *, stereotype="«device»", fill=BLUE, depth=14):
        """Üç boyutlu düğüm; sol üstte stereotip ve ad. İç alanı ``(x, y, w, h)`` döndürür.

        Örnek::

            cx, cy, cw, ch = d.node3d(40, 140, 400, 220, "Sunucu", stereotype="«device»")
            d.exec_env(cx, cy, 200, 100, "Python 3.11")
        """
        d = depth
        self.polygon([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], fill)
        self.polygon([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], fill)
        self.rect(x, y, w, h, fill)
        top = y + 22
        if stereotype:
            self.text(x + 12, top, stereotype, 15, color=MUTED)
            top += 22
        self.text(x + 12, top, name, 17, weight=700)
        return x + 12, top + 14, w - 24, y + h - (top + 14) - 12

    def exec_env(self, x, y, w, h, name, *, stereotype="«executionEnvironment»", fill=TEAL, depth=10):
        """Yürütme ortamı: ``node3d`` ile aynı, varsayılan stereotip ve renk farklı."""
        return self.node3d(x, y, w, h, name, stereotype=stereotype, fill=fill, depth=depth)

    def artifact(self, x, y, w, label, *, stereotype="«artifact»", fill=WHITE, h=58, size=16):
        """Yapıt kutusu; sağ üstte köşesi kıvrık belge simgesi. Yüksekliği döndürür.

        Örnek: ``d.artifact(60, 300, 200, "vocalscope.whl")``
        """
        self.rect(x, y, w, h, fill)
        ix, iy = x + w - 24, y + 8
        self.polygon([(ix, iy), (ix + 9, iy), (ix + 14, iy + 5), (ix + 14, iy + 18), (ix, iy + 18)], WHITE)
        self.line([(ix + 9, iy), (ix + 9, iy + 5), (ix + 14, iy + 5)], width=1.2)
        cx = _num(x + (w - 18) / 2)
        if stereotype:
            self.text(cx, y + 22, stereotype, 14, anchor="middle", color=MUTED)
            self.text(cx, y + 44, label, size, anchor="middle", weight=700)
        else:
            self.text(cx, _num(y + h / 2 + 6), label, size, anchor="middle", weight=700)
        return h

    def comm_path(self, points, label=None, *, size=15, label_at=None):
        """İletişim yolu: sürekli çizgi, ortada haleli etiket (ör. "HTTPS")."""
        self.line(points)
        self._edge_label(points, label, size, label_at)

    # -- sıra ---------------------------------------------------------------

    def _cylinder(self, x, y, w, h, fill=BLUE, ry=7):
        """Dikey silindir (veritabanı)."""
        x2, b = x + w, y + h
        self.path(f"M {x} {y + ry} A {_num(w / 2)} {ry} 0 0 1 {x2} {y + ry} L {x2} {b - ry} "
                  f"A {_num(w / 2)} {ry} 0 0 1 {x} {b - ry} Z", fill=fill)
        self.path(f"M {x} {y + ry} A {_num(w / 2)} {ry} 0 0 0 {x2} {y + ry}")
        self._track_box(x, y, x2, b, "silindir")

    def lifeline(self, x, label, top, bottom, *, kind="object", w=None, fill=BLUE, size=17):
        """Yaşam çizgisi başı ve kesik çizgi; başın alt kenarını (y) döndürür.

        ``kind``: object | actor | boundary | control | entity | database.
        Örnek: ``y0 = d.lifeline(150, "Tarayıcı", 120, 600)``
        """
        if kind == "object":
            w = w or fit_width(label, size, 700, 12)
            self.rect(_num(x - w / 2), top, w, 38, fill)
            self.text(x, top + 25, label, size, anchor="middle", weight=700)
            head = top + 38
        elif kind == "actor":
            y = top + 10
            self.ellipse(x, y, 10, 10)
            self.line([(x, y + 10), (x, y + 42)])
            self.line([(x - 20, y + 23), (x + 20, y + 23)])
            self.line([(x - 17, y + 64), (x, y + 42), (x + 17, y + 64)])
            self.text(x, top + 94, label, size, anchor="middle", weight=700)
            head = top + 102
        elif kind in ("boundary", "control", "entity"):
            cy = top + 18
            self.ellipse(x, cy, 16, 16, fill)
            if kind == "boundary":
                self.line([(x - 26, top + 3), (x - 26, top + 33)])
                self.line([(x - 26, cy), (x - 16, cy)])
            elif kind == "control":
                self.line([(x + 2, top - 3), (x - 4, top + 2), (x + 2, top + 7)])
            else:
                self.line([(x - 16, top + 36), (x + 16, top + 36)])
            self.text(x, top + 58, label, size, anchor="middle", weight=700)
            head = top + 66
        elif kind == "database":
            cw = 44
            self._cylinder(x - cw / 2, top, cw, 40, fill)
            self.text(x, top + 62, label, size, anchor="middle", weight=700)
            head = top + 70
        else:
            raise ValueError(f"bilinmeyen yaşam çizgisi türü: {kind}")
        self.line([(x, head), (x, bottom)], dashed=True, color="#7b8ca1", width=1.3)
        return head

    def activation(self, x, y1, y2, depth=0, fill=WHITE):
        """Etkinlik çubuğu; iç içe çağrıda ``depth`` 5 px sağa kaydırır. ``(sol, sağ)`` döndürür."""
        left = x - 5 + depth * 5
        self.rect(left, y1, 10, y2 - y1, fill, width=1.3)
        return left, left + 10

    def message(self, x1, x2, y, label=None, *, kind="sync", size=16, label_x=None, anchor="middle"):
        """Sıra iletisi. ``kind``: sync | async | reply | create | lost | found.

        sync dolu ok, async açık ok, reply ve create kesik açık ok kullanır. lost
        hedefte, found kaynakta dolu daire çizer. Etiket çizginin 8 px üstündedir.
        Örnek: ``d.message(150, 400, 220, "kaydet(ses)", kind="sync")``
        """
        sign = 1 if x2 >= x1 else -1
        if kind == "sync":
            self.line([(x1, y), (x2, y)], arrow="dolu")
        elif kind == "async":
            self.line([(x1, y), (x2, y)], arrow="ok")
        elif kind in ("reply", "create"):
            self.line([(x1, y), (x2, y)], arrow="ok", dashed=True)
        elif kind == "lost":
            self.line([(x1, y), (x2 - sign * 6, y)], arrow="dolu")
            self.ellipse(x2, y, 5, 5, INK)
        elif kind == "found":
            self.ellipse(x1, y, 5, 5, INK)
            self.line([(x1 + sign * 5, y), (x2, y)], arrow="dolu")
        else:
            raise ValueError(f"bilinmeyen ileti türü: {kind}")
        if label:
            self.label(_num(label_x if label_x is not None else (x1 + x2) / 2), y - 8, label, size, anchor=anchor)

    def self_message(self, x, y, label=None, *, w=36, h=24, kind="sync", size=16):
        """Kendine ileti: sağa çıkan ve ``h`` aşağıda dönen döngü. Etiket döngünün sağında."""
        arrow = {"sync": "dolu", "async": "ok", "reply": "ok"}[kind]
        self.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], arrow=arrow, dashed=kind == "reply")
        if label:
            self.label(x + w + 8, _num(y + h / 2 + size * 0.36), label, size, anchor="start")

    def fragment(self, x, y, w, h, kind, operands=(), *, size=15):
        """Birleşik parça: alt | opt | par | loop | break | critical | ref (ör. "loop(1,3)").

        ``operands`` = [(koşul, ayırıcı_y | None), ...]. İlk işlenenin ayırıcısı None olur,
        koşulu sekmenin sağına yazılır. Sonrakiler ayırıcı_y'de kesik çizgi ve koşul alır.
        ``ref`` için ilk işlenenin metni çerçeve ortasına yazılır. Sekme genişliğini döndürür.
        Örnek::

            d.fragment(40, 300, 700, 160, "alt", [("[özet aynı]", None), ("[özet farklı]", 380)])
        """
        tab = max(52, int(round(text_width(kind, 16, 700) + 30)))
        self.frame(x, y, w, h, kind, tab)
        for i, (guard, divider) in enumerate(operands):
            if kind == "ref":
                self.text(_num(x + w / 2), _num(y + h / 2 + 12), guard, 17, anchor="middle", weight=700)
                continue
            if divider is None:
                if guard:
                    self.text(x + tab + 10, y + 21, guard, size)
            else:
                self.line([(x, divider), (x + w, divider)], dashed=True)
                if guard:
                    self.text(x + 12, divider + 20, guard, size)
        return tab

    def note_on(self, x, y, w, *values, target=None, size=15, fill=AMBER):
        """Metne göre boyutlanan not; ``target`` noktasına kesik bağlayıcı. ``(w, h)`` döndürür.

        ``w=None`` genişliği metinden hesaplar. Örnek: ``d.note_on(600, 120, None, "D1 yanıtı kaybolur", target=(420, 340))``
        """
        values = list(values)
        step = line_step(size)
        if w is None:
            w = fit_width(values, size, 400, 12) + 15
        h = int(round(14 + size * 0.8 + step * (len(values) - 1) + 10))
        self.polygon([(x, y), (x + w - 15, y), (x + w, y + 15), (x + w, y + h), (x, y + h)], fill)
        self.line([(x + w - 15, y), (x + w - 15, y + 15), (x + w, y + 15)])
        base = int(round(y + 12 + size * 0.8))
        for i, v in enumerate(values):
            self.text(x + 12, base + step * i, v, size)
        if target:
            tx, ty = target
            if tx < x:
                start = (x, _num(y + h / 2))
            elif tx > x + w:
                start = (x + w, _num(y + h / 2))
            elif ty < y:
                start = (_num(x + w / 2), y)
            else:
                start = (_num(x + w / 2), y + h)
            self.line([start, (tx, ty)], dashed=True)
        return w, h

    def duration_constraint(self, x, y1, y2, label, *, side="right", size=15):
        """Süre kısıtı: iki uçlu oklu dikey çizgi ve "{0..300 ms}" gibi etiket."""
        self.line([(x - 6, y1), (x + 6, y1)], width=1.2)
        self.line([(x - 6, y2), (x + 6, y2)], width=1.2)
        self.link([(x, y1), (x, y2)], start="ok_bas", end="ok", width=1.3)
        my = _num((y1 + y2) / 2 + size * 0.36)
        if side == "right":
            self.label(x + 10, my, label, size, anchor="start")
        else:
            self.label(x - 10, my, label, size, anchor="end")

    # -- durum makinesi -------------------------------------------------------

    def state(self, x, y, w, h, name, *, entry=None, do=None, exit=None, internal=(), fill=BLUE, size=15):
        """Yuvarlak köşeli durum; iç etkinlik varsa ad altında bölme açar.

        Örnek: ``d.state(100, 200, 220, 96, "İşleniyor", entry="kirayı al", do="ölç", exit="kirayı bırak")``
        """
        self.rect(x, y, w, h, fill, radius=14)
        acts = [f"{k} / {v}" for k, v in (("entry", entry), ("do", do), ("exit", exit)) if v] + list(internal)
        if not acts:
            self.text(_num(x + w / 2), _num(y + h / 2 + 6), name, 17, anchor="middle", weight=700)
            return
        self.text(_num(x + w / 2), y + 24, name, 17, anchor="middle", weight=700)
        self.line([(x, y + 34), (x + w, y + 34)], width=1.2)
        step = line_step(size)
        for i, v in enumerate(acts):
            self.text(x + 12, y + 34 + step * (i + 1) - 2, v, size)

    def composite_state(self, x, y, w, h, name, *, fill="#f4f8fd", size=16):
        """Bileşik durum: üst kenarda ad sekmesi. İç alanın üst y'sini döndürür."""
        tab = int(round(text_width(name, size, 700) + 24))
        self.rect(x, y, w, h, fill, radius=14)
        self.rect(x + 18, y - 26, tab, 26, fill, radius=0)
        self.text(x + 30, y - 8, name, size, weight=700)
        return y + 12

    def region_separator(self, x1, y1, x2, y2):
        """Bileşik durumdaki eşzamanlı bölgeler arası kesik ayırıcı."""
        self.line([(x1, y1), (x2, y2)], dashed=True)

    def transition(self, points, label=None, *, label_at=None, anchor=None, size=15):
        """Geçiş: açık oklu çizgi; etiket "tetik [koşul] / etki" biçiminde.

        Etiket en uzun parçanın ortasına konur (yatayda üstte, dikeyde sağda) veya ``label_at``.
        Örnek: ``d.transition([(320, 240), (460, 240)], "işi al [kira geçerli] / ölç")``
        """
        self.line(points, arrow="ok")
        self._edge_label(points, label, size, label_at, anchor)

    def choice(self, x, y, r=14):
        """Seçim sözde durumu (elmas)."""
        self.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], WHITE)

    def junction(self, x, y, r=7):
        """Kavşak sözde durumu (dolu daire)."""
        self.ellipse(x, y, r, r, INK)

    def history(self, x, y, deep=False, r=14):
        """Geçmiş sözde durumu: H (sığ) veya H* (derin)."""
        self.ellipse(x, y, r, r)
        self.text(x, y + 5, "H*" if deep else "H", 15, anchor="middle", weight=700)

    def terminate(self, x, y, s=10):
        """Sonlandırma sözde durumu (çarpı)."""
        self.line([(x - s, y - s), (x + s, y + s)], width=2.2)
        self.line([(x + s, y - s), (x - s, y + s)], width=2.2)

    def entry_point(self, x, y, r=8):
        """Giriş noktası (kenar üstünde boş daire)."""
        self.ellipse(x, y, r, r)

    def exit_point(self, x, y, r=8):
        """Çıkış noktası (çarpılı daire)."""
        self.ellipse(x, y, r, r)
        k = _num(r * 0.6)
        self.line([(x - k, y - k), (x + k, y + k)], width=1.4)
        self.line([(x + k, y - k), (x - k, y + k)], width=1.4)

    # -- etkinlik -----------------------------------------------------------

    def action(self, x, y, w, h, *values, fill=BLUE, size=17):
        """Eylem: yuvarlak köşeli kutu, satırlar ortalı. ``d.action(100, 150, 200, 44, "Sesi biriktir")``"""
        self.rect(x, y, w, h, fill, radius=14)
        self.centered_lines(x + w / 2, y + h / 2, values, size=size)

    def object_node(self, x, y, w, h, name, state=None, *, fill=WHITE, size=16):
        """Nesne düğümü: köşeli kutu, altında "[durum]"."""
        self.rect(x, y, w, h, fill)
        lines = [name] + ([f"[{state}]"] if state else [])
        step = line_step(size)
        y0 = y + h / 2 + size * 0.36 - step * (len(lines) - 1) / 2
        self.text(_num(x + w / 2), _num(y0), name, size, anchor="middle", weight=700)
        if state:
            self.text(_num(x + w / 2), _num(y0 + step), f"[{state}]", size - 1, anchor="middle")

    def swimlanes(self, x, y, widths, labels, height, *, header=34, fills=None, size=18):
        """Dikey bölümler (kulvarlar). Her kulvar için ``(sol, orta, sağ)`` döndürür.

        Örnek: ``lanes = d.swimlanes(24, 96, [520, 312], ["Tarayıcı", "Uygulama"], 540)``
        """
        fills = fills or [BLUE if i % 2 == 0 else TEAL for i in range(len(widths))]
        out, left = [], x
        for w, label, fill in zip(widths, labels, fills):
            self.rect(left, y, w, height, "none")
            self.rect(left, y, w, header, fill)
            self.text(_num(left + w / 2), _num(y + header / 2 + size * 0.36), label, size, anchor="middle", weight=700)
            out.append((left, _num(left + w / 2), left + w))
            left += w
        return out

    def interruptible_region(self, x, y, w, h):
        """Kesilebilir bölge: kesik yuvarlak köşeli dikdörtgen."""
        self.rect(x, y, w, h, "none", radius=12, dashed=True)

    def interrupt_flow(self, p1, p2, label=None, *, size=15):
        """Kesme akışı: ortasında şimşek kırığı olan oklu çizgi."""
        ux, uy = _unit(p1, p2)
        nx, ny = -uy, ux
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        a = (_num(mx - ux * 5 + nx * 8), _num(my - uy * 5 + ny * 8))
        b = (_num(mx + ux * 5 - nx * 8), _num(my + uy * 5 - ny * 8))
        self.line([p1, a, b, p2], arrow="ok")
        if label:
            self.label(_num(mx + nx * 14 + 10), _num(my + ny * 14), label, size, anchor="start")

    def accept_event(self, x, y, w, h, label, *, fill=AMBER, size=16):
        """Olay kabul eylemi: solda içe girintili beşgen."""
        self.polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x + 12, _num(y + h / 2))], fill)
        self.centered_lines(x + 6 + w / 2, y + h / 2, label, size=size)

    def send_signal(self, x, y, w, h, label, *, fill=AMBER, size=16):
        """Sinyal gönderme eylemi: sağa sivrilen beşgen."""
        self.polygon([(x, y), (x + w - 14, y), (x + w, _num(y + h / 2)), (x + w - 14, y + h), (x, y + h)], fill)
        self.centered_lines(x + (w - 14) / 2, y + h / 2, label, size=size)

    def time_event(self, x, y, label=None, *, size=15):
        """Zaman olayı (kum saati); etiket altta."""
        self.polygon([(x - 9, y - 12), (x + 9, y - 12), (x - 9, y + 12), (x + 9, y + 12)], WHITE)
        if label:
            self.text(x, y + 30, label, size, anchor="middle")

    def pin(self, x, y, label=None, side="top", *, s=10, size=14):
        """Eylem pimi: kenara oturan küçük kare. ``side``: top | bottom | left | right (etiket yönü)."""
        self.rect(_num(x - s / 2), _num(y - s / 2), s, s, WHITE, width=1.3)
        if not label:
            return
        if side == "top":
            self.text(x, _num(y - s / 2 - 5), label, size, anchor="middle")
        elif side == "bottom":
            self.text(x, _num(y + s / 2 + 4 + size * 0.76), label, size, anchor="middle")
        elif side == "left":
            self.text(_num(x - s / 2 - 5), _num(y + size * 0.36), label, size, anchor="end")
        else:
            self.text(_num(x + s / 2 + 5), _num(y + size * 0.36), label, size, anchor="start")

    def vbar(self, x, y1, y2):
        """Dikey çatal/birleşim çubuğu (yatay olan için ``bar``)."""
        self.rect(x - 3, y1, 6, y2 - y1, INK, stroke="none")

    # -- veri ---------------------------------------------------------------

    @staticmethod
    def er_row_y(y, index, *, row_h=24, header=34):
        """``er_table`` satırının dikey orta noktası (bağlantıyı satıra oturtmak için)."""
        return _num(y + header + 3 + row_h * index + row_h / 2)

    def er_table(self, x, y, w, name, cols, *, fill=BLUE, size=15, row_h=24, header=34, key_w=None):
        """Fiziksel tablo: başlık, sol anahtar sütunu (PK FK UK NN), ad ve tür. Yüksekliği döndürür.

        PK sütun adı kalın ve altı çizili yazılır. Tür sağa yaslı ve soluktur.
        Örnek::

            h = d.er_table(40, 110, 300, "attempts",
                           [("id", "uuid", {"PK"}), ("owner_id", "uuid", {"FK", "NN"})])
        """
        order = ("PK", "FK", "UK", "NN")
        rows = []
        for cname, ctype, flags in cols:
            flags = set(flags.replace(",", " ").split()) if isinstance(flags, str) else set(flags or ())
            rows.append((cname, ctype, flags, " ".join(f for f in order if f in flags)))
        if key_w is None:
            key_w = max(34, int(round(max((text_width(r[3], 13, 700) for r in rows), default=0) + 14)))
        h = header + row_h * len(rows) + 6
        self.rect(x, y, w, h, WHITE)
        self.rect(x, y, w, header, fill)
        self.text(_num(x + w / 2), _num(y + header / 2 + 6), name, 17, anchor="middle", weight=700)
        if rows:
            self.line([(x + key_w, y + header), (x + key_w, y + h)], color="#9fb0c3", width=1)
        for i, (cname, ctype, flags, key) in enumerate(rows):
            base = _num(y + header + 3 + row_h * i + row_h / 2 + size * 0.36)
            if key:
                self.text(_num(x + key_w / 2), base, key, 13, anchor="middle", weight=700, color=MUTED)
            pk = "PK" in flags
            self.text(x + key_w + 8, base, cname, size, weight=700 if pk else 400, underline=pk)
            if ctype:
                self.text(x + w - 8, base, ctype, size - 1, anchor="end", color=MUTED)
        return h

    def er_link(self, points, from_card, to_card, *, label=None, dashed=False, size=15):
        """Kaz ayağı ilişki. Kardinaliteler: '1', '0..1', '1..*', '0..*' (``points[0]`` = from).

        Çizginin uçları tablo kenarına değmelidir; işaretçi kenardan içe doğru çizilir.
        Örnek: ``d.er_link([(340, 150), (440, 150)], "1", "0..*", label="sahibi")``
        """
        self.link(points, start=_crow_id(from_card, True), end=_crow_id(to_card, False), dashed=dashed)
        self._edge_label(points, label, size)

    # -- veri akışı -----------------------------------------------------------

    def dfd_process(self, x, y, r_or_w, h=None, number=None, label=(), *, fill=BLUE, size=16):
        """Süreç. ``h=None`` ise (x, y) merkezli r yarıçaplı daire (Yourdon), değilse
        sol üstü (x, y) olan, üstte numara bandı bulunan yuvarlak kutu (Gane–Sarson).

        Örnek: ``d.dfd_process(100, 150, 200, 80, "P1", ["İzin listesi", "denetimi"])``
        """
        label = _as_lines(label)
        if h is None:
            r = r_or_w
            self.ellipse(x, y, r, r, fill)
            if number:
                self.text(x, _num(y - r + 24), number, 14, anchor="middle", weight=700, color=MUTED)
            self.centered_lines(x, y + (8 if number else 0), label, size=size)
            return
        w = r_or_w
        self.rect(x, y, w, h, fill, radius=12)
        top = y
        if number:
            self.line([(x, y + 26), (x + w, y + 26)], width=1.2)
            self.text(_num(x + w / 2), y + 18, number, 14, anchor="middle", weight=700, color=MUTED)
            top = y + 26
        self.centered_lines(x + w / 2, (top + y + h) / 2, label, size=size)

    def dfd_store(self, x, y, w, id, label, *, h=38, fill=WHITE, id_w=44, size=16):
        """Veri deposu: sağı açık kutu, solda kimlik bölmesi (ör. "D1")."""
        self.rect(x, y, w, h, fill, stroke="none")
        self.line([(x + w, y), (x, y), (x, y + h), (x + w, y + h)], width=2)
        self.line([(x + id_w, y), (x + id_w, y + h)], width=1.4)
        base = _num(y + h / 2 + size * 0.36)
        self.text(_num(x + id_w / 2), base, id, size - 1, anchor="middle", weight=700)
        self.text(x + id_w + 10, base, label, size, weight=700)

    def dfd_external(self, x, y, w, h, *values, fill=AMBER, size=17):
        """Dış varlık: gölgeli kalın çerçeveli kutu."""
        self.rect(x + 5, y + 5, w, h, "#cfdae7", stroke="none")
        self.rect(x, y, w, h, fill, width=2.2)
        self.centered_lines(x + w / 2, y + h / 2, values, size=size)

    def trust_boundary(self, x, y, w, h, label=None, *, color=BOUNDARY, size=15):
        """Güven sınırı: kesik koyu kırmızı çerçeve, sol üst içte etiket."""
        self.rect(x, y, w, h, "none", radius=14, stroke=color, width=2, dashed=True)
        if label:
            self.text(x + 14, y + 22, label, size, weight=700, color=color)

    def data_flow(self, points, label=None, *, label_at=None, anchor=None, size=15):
        """Veri akışı: açık oklu çizgi ve haleli etiket (``transition`` ile aynı yerleşim)."""
        self.line(points, arrow="ok")
        self._edge_label(points, label, size, label_at, anchor)


# ---------------------------------------------------------------------------
# Yerleşim yardımcıları
# ---------------------------------------------------------------------------

def grid(x0, y0, cols, col_w, row_h, gap_x=0, gap_y=0):
    """Hücre başlangıcını veren işlev döndürür.

    ``cell = grid(40, 110, 3, 240, 120, 40, 30)`` → ``cell(4)`` ikinci satır ortası,
    ``cell(1, 2)`` satır 1 sütun 2 için ``(x, y)``.
    """
    def cell(index, col=None):
        r, c = divmod(index, cols) if col is None else (index, col)
        return x0 + c * (col_w + gap_x), y0 + r * (row_h + gap_y)
    return cell


def column(y0, heights, gap=20):
    """Alt alta dizilecek kutuların üst y değerleri. ``column(110, [80, 60, 90], 24)``"""
    out, y = [], y0
    for h in heights:
        out.append(y)
        y += h + gap
    return out


def row(x0, widths, gap=20):
    """Yan yana dizilecek kutuların sol x değerleri. ``row(40, [200, 180], 60)``"""
    out, x = [], x0
    for w in widths:
        out.append(x)
        x += w + gap
    return out


# ---------------------------------------------------------------------------
# Özgün modül yardımcıları (çıktısı değişmez)
# ---------------------------------------------------------------------------

def actor(d, x, y, *values):
    d.ellipse(x, y, 10, 10)
    d.line([(x,y+10),(x,y+42)])
    d.line([(x-20,y+23),(x+20,y+23)])
    d.line([(x-17,y+64),(x,y+42),(x+17,y+64)])
    d.lines(x, y+88, values, anchor="middle", weight=700, size=17, step=21)


def component(d, x, y, w, h, *values, fill=BLUE):
    d.rect(x,y,w,h,fill)
    d.rect(x+w-28,y+10,17,18,WHITE,width=1.3)
    d.rect(x+w-31,y+13,8,4,WHITE,width=1.1)
    d.rect(x+w-31,y+20,8,4,WHITE,width=1.1)
    d.lines(x+w/2,y+h/2+15-11*(len(values)-1),values,anchor="middle",weight=700,step=23)


def assembly(d, left, right, x, y, *, reverse=False):
    if reverse:
        d.line([(left,y),(x-7,y)])
        d.line([(x+12,y),(right,y)])
        arc = f"M {x} {y-12} A 12 12 0 0 1 {x} {y+12}"
    else:
        d.line([(left,y),(x-12,y)])
        d.line([(x+7,y),(right,y)])
        arc = f"M {x} {y-12} A 12 12 0 0 0 {x} {y+12}"
    d.items.append(f'<path d="{arc}" fill="none" stroke="{LINE}" stroke-width="1.8"/>')
    d.ellipse(x,y,7,7)


def deployment_node(d, x, y, w, h, label, *values, fill=BLUE):
    rise=14
    d.polygon([(x,y),(x+rise,y-rise),(x+w+rise,y-rise),(x+w,y)],fill)
    d.polygon([(x+w,y),(x+w+rise,y-rise),(x+w+rise,y+h-rise),(x+w,y+h)],fill)
    d.rect(x,y,w,h,fill)
    d.text(x+w/2,y+24,label,anchor="middle",size=17,color=MUTED)
    d.lines(x+w/2,y+51,values,anchor="middle",weight=700,size=18,step=23)


def lifelines(d, participants, bottom):
    for x, w, label in participants:
        d.rect(x-w/2,132,w,39,BLUE)
        d.text(x,158,label,anchor="middle",weight=700,size=18)
        d.line([(x,171),(x,bottom)],dashed=True,color="#7b8ca1",width=1.3)


def message(d, start, end, y, label, *, reply=False, size=16):
    d.line([(start,y),(end,y)],arrow="ok" if reply else "dolu",dashed=reply)
    d.text((start+end)/2,y-9,label,anchor="middle",size=size,halo=True)


def embedded_interaction(d, x, y, w, title, tab, first, second, action):
    d.frame(x,y,w,67,title,tab)
    d.text(x+12,y+49,first,size=16)
    d.text(x+w-12,y+49,second,size=16,anchor="end")
    d.line([(x+75,y+48),(x+75,y+62)],dashed=True,width=1)
    d.line([(x+w-100,y+48),(x+w-100,y+62)],dashed=True,width=1)
    d.line([(x+75,y+58),(x+w-100,y+58)],arrow="dolu",width=1.3)
    d.text(x+(w-25)/2,y+50,action,size=15,anchor="middle",halo=True)
