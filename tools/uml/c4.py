"""C4 modeli yardımcıları (bağlam, kapsayıcı ve bileşen görünümleri).

Tüm işlevler ilk bağımsız değişken olarak bir ``core.Diagram`` alır ve çekirdek
paletini kullanır: iç öğeler BLUE/TEAL/WHITE, dış öğeler AMBER, sınırlar kesik çizgi.

Örnek::

    from .core import Diagram
    from . import c4

    d = Diagram("C01", "C4 bağlam", "VocalScope ve çevresi", "…", 520, width=1100)
    c4.person(d, 120, 110, "Kayıt sahibi", "Sesini kaydeder ve dinler.")
    c4.system(d, 420, 130, 300, 130, "VocalScope", "Kayıt, analiz ve kanıtlı geri bildirim.")
    c4.system(d, 820, 130, 240, 130, "Açıklama hizmeti", "İsteğe bağlı dış hizmet.", external=True)
    c4.rel(d, [(220, 190), (420, 190)], "Kaydeder, dinler", "HTTPS")
    c4.legend(d, 40, 440)
    d.write()
"""

from .core import (AMBER, BLUE, INK, MUTED, TEAL, WHITE, _longest_mid, _num, line_step,
                   text_width, wrap)

PERSON_W = 200


def _box_text(d, x, y, w, h, name, meta, desc, *, size=17, desc_size=14):
    """Ad (kalın), [tür: teknoloji] (soluk) ve sarılmış açıklamayı kutuya ortalar."""
    body = wrap(desc, w - 24, desc_size) if desc else []
    lines = [(name, size, 700, INK)]
    if meta:
        lines.append((meta, 14, 400, MUTED))
    lines += [(v, desc_size, 400, INK) for v in body]
    offsets, cur = [0], 0
    for i in range(1, len(lines)):
        cur += line_step(lines[i][1]) + (4 if i == 1 or (meta and i == 2) else 0)
        offsets.append(cur)
    first, last = lines[0][1], lines[-1][1]
    y0 = y + (h - (cur + 0.76 * first + 0.04 * last)) / 2 + 0.76 * first
    for (value, s, weight, color), off in zip(lines, offsets):
        d.text(_num(x + w / 2), _num(y0 + off), value, s, anchor="middle", weight=weight, color=color)


def person(d, x, y, name, desc=None, *, external=False, w=PERSON_W):
    """Kişi: baş dairesi ve omuz kutusu. (x, y) baş dairesinin üst ortasıdır.

    Kutunun alt kenarının y değerini döndürür.
    """
    fill = AMBER if external else BLUE
    body_h = 70 + (len(wrap(desc, w - 24, 14)) * line_step(14) if desc else 0)
    top = y + 48
    d.rect(_num(x - w / 2), top, w, body_h, fill, radius=22)
    d.ellipse(x, y + 26, 26, 26, fill)
    _box_text(d, x - w / 2, top, w, body_h, name, "[Kişi" + (", dış]" if external else "]"), desc)
    return top + body_h


def system(d, x, y, w, h, name, desc=None, *, external=False):
    """Yazılım sistemi kutusu; dış sistem AMBER ile çizilir."""
    d.rect(x, y, w, h, AMBER if external else BLUE, radius=8, width=2 if not external else 1.7)
    _box_text(d, x, y, w, h, name, "[Yazılım sistemi" + (", dış]" if external else "]"), desc)


def _folder(d, x, y, w, h, fill):
    d.polygon([(x, y + 12), (x, y), (x + 70, y), (x + 82, y + 12), (x + w, y + 12), (x + w, y + h), (x, y + h)], fill)


def _queue(d, x, y, w, h, fill, rx=12):
    """Yatay silindir (kuyruk)."""
    ry = _num(h / 2)
    d.path(f"M {x + rx} {y} L {x + w - rx} {y} A {rx} {ry} 0 0 1 {x + w - rx} {y + h} "
           f"L {x + rx} {y + h} A {rx} {ry} 0 0 1 {x + rx} {y} Z", fill=fill)
    d.path(f"M {x + w - rx} {y} A {rx} {ry} 0 0 0 {x + w - rx} {y + h}")
    d._track_box(x, y, x + w, y + h, "kuyruk")


def container(d, x, y, w, h, name, tech=None, desc=None, *, kind="app", external=False):
    """Kapsayıcı. ``kind``: app | db | queue | store | browser.

    db dikey silindir, queue yatay silindir, store klasör sekmeli kutu, browser
    üstte pencere çubuklu kutu olarak çizilir.
    """
    fill = AMBER if external else TEAL
    top = y
    if kind == "app":
        d.rect(x, y, w, h, fill, radius=8)
    elif kind == "db":
        d._cylinder(x, y, w, h, fill, ry=12)
        top = y + 12
        h -= 12
    elif kind == "queue":
        _queue(d, x, y, w, h, fill)
    elif kind == "store":
        _folder(d, x, y, w, h, fill)
        top = y + 12
        h -= 12
    elif kind == "browser":
        d.rect(x, y, w, h, fill, radius=8)
        d.line([(x, y + 22), (x + w, y + 22)], width=1.2)
        for i in range(3):
            d.ellipse(x + 14 + 12 * i, y + 11, 3.5, 3.5, WHITE)
        top = y + 22
        h -= 22
    else:
        raise ValueError(f"bilinmeyen kapsayıcı türü: {kind}")
    meta = f"[Kapsayıcı: {tech}]" if tech else "[Kapsayıcı]"
    _box_text(d, x, top, w, h, name, meta, desc)


def component(d, x, y, w, h, name, tech=None, desc=None):
    """C4 bileşeni (beyaz kutu). UML bileşeni için ``core.Diagram.component_box`` kullan."""
    d.rect(x, y, w, h, WHITE, radius=6)
    meta = f"[Bileşen: {tech}]" if tech else "[Bileşen]"
    _box_text(d, x, y, w, h, name, meta, desc, size=16)


def boundary(d, x, y, w, h, label, *, kind=None):
    """Kesik sınır; sol altta etiket ve isteğe bağlı "[Sistem]" türü."""
    d.rect(x, y, w, h, "none", radius=10, dashed=True, stroke=MUTED, width=1.6)
    d.text(x + 14, y + h - 14, label, 16, weight=700)
    if kind:
        d.text(_num(x + 20 + text_width(label, 16, 700)), y + h - 14, f"[{kind}]", 14, color=MUTED)


def rel(d, points, label=None, tech=None, *, label_at=None, dashed=True, size=15):
    """İlişki: kesik çizgi, açık ok; etiket ve altında "[teknoloji]" (haleli).

    Yatay çizgide etiket üstte, teknoloji altta; dikeyde ikisi çizginin sağında.
    ``label_at`` verilirse etiket oraya, teknoloji bir satır altına yazılır.
    """
    d.link(points, end="ok", dashed=dashed)
    if not label and not tech:
        return
    anchor = "middle"
    if label_at:
        mx, my = label_at
        tech_y = my + line_step(13) + 2
    else:
        mx, my, horizontal = _longest_mid(points)
        if horizontal:
            tech_y = my + 18
            my -= 8
        else:
            anchor = "start"
            mx += 8
            my += size * 0.36
            tech_y = my + line_step(13) + 2
    if label:
        d.label(_num(mx), _num(my), label, size, anchor=anchor)
    if tech:
        d.label(_num(mx), _num(tech_y if label else my), f"[{tech}]", 13, anchor=anchor, color=MUTED)


def legend(d, x, y, *, items=None):
    """Küçük açıklama kutusu: kişi, iç sistem/kapsayıcı, dış öğe, sınır, ilişki."""
    items = items or [
        (BLUE, "Kişi / yazılım sistemi"),
        (TEAL, "Kapsayıcı"),
        (WHITE, "Bileşen"),
        (AMBER, "Dış öğe"),
    ]
    w = 250
    h = 34 + 26 * (len(items) + 2)
    d.rect(x, y, w, h, WHITE, width=1.2)
    d.text(x + 12, y + 22, "Gösterim", 15, weight=700)
    yy = y + 40
    for fill, text in items:
        d.rect(x + 12, yy, 26, 16, fill, radius=3, width=1.2)
        d.text(x + 48, yy + 13, text, 14)
        yy += 26
    d.rect(x + 12, yy, 26, 16, "none", radius=3, width=1.2, dashed=True, stroke=MUTED)
    d.text(x + 48, yy + 13, "Sınır", 14)
    yy += 26
    d.link([(x + 12, yy + 8), (x + 38, yy + 8)], end="ok", dashed=True)
    d.text(x + 48, yy + 13, "İlişki [teknoloji]", 14)
    return h
