"""VocalScope mimari raporu (04) için düzenlenebilir SVG şekillerini üretir.

Şekiller ``tools/uml`` çekirdeğini (``core.Diagram`` ve yerleşim yardımcıları) kullanır.
Çıktı ``docs/mimari/sekiller/A01.svg`` … ``A16.svg`` dosyalarıdır. Kullanım::

    python tools/render_architecture.py                  # tüm şekiller → docs/mimari/sekiller
    python tools/render_architecture.py --only A03,A08   # yalnız seçilen kodlar
    python tools/render_architecture.py --out /tmp/a     # başka klasöre yaz
    python tools/render_architecture.py --strict         # lint uyarısı varsa çıkış kodu 1

Boyut kuralı: şekiller dikey A4 gövdesine 172 mm genişlik, en çok 210 mm yükseklikle basılır.
Basılı punto ``yazı_px × min(172/W, 210/H) × 2,835`` en az 7,5 olmalıdır. Bu yüzden genişlik
940 px, en küçük yazı 15 px, yükseklik en çok 1140 px tutulur. Üretici bu koşulu her şekilde
denetler ve ihlali lint uyarısı olarak yazar.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from uml import core  # noqa: E402
from uml.c4 import _folder, _queue  # noqa: E402
from uml.core import (AMBER, BLUE, BOUNDARY, INK, LINE, MUTED, PAPER, RED, TEAL, WHITE,  # noqa: E402
                      _num, line_step, text_width, wrap)

OUT = Path(__file__).resolve().parents[1] / "docs" / "mimari" / "sekiller"
W = 940          # bütün şekillerin genişliği
FS = 15          # en küçük yazı boyu
NS = 17          # kutu adı
STEP = line_step(FS)   # 20
MIN_PT = 7.5
FAINT = "#f4f8fd"
GREEN = "#e3f4e1"
REPORT = []      # (kod, W, H, en küçük px, basılı pt)


# ---------------------------------------------------------------------------
# Diagram uyarlaması: başlık kodu "A01" olarak yazılır, boyut denetimi eklenir
# ---------------------------------------------------------------------------

class Sheet(core.Diagram):
    """``core.Diagram`` ile aynı; başlıkta ``UML-`` öneki yerine yalın kod (A01) yazar."""

    def __init__(self, code, kind, title, desc, height, width=W):
        super().__init__(code, kind, title, desc, height, width)
        old = f"UML-{code}"
        self.items = [s.replace(old, code) for s in self.items]
        fixed = []
        for t in self._texts:
            if t[4].startswith(old):
                value = t[4].replace(old, code, 1)
                fixed.append((t[0], t[1], t[0] + text_width(value, t[5], 700), t[3], value, t[5], t[6]))
            else:
                fixed.append(t)
        self._texts = fixed

    def write(self, target=None):
        smallest = min(t[5] for t in self._texts)
        scale = min(172 / self.width, 210 / self.height)
        pt = smallest * scale * 2.835
        REPORT.append((self.number, self.width, self.height, smallest, pt))
        for t in self._texts:
            if t[5] < FS:
                core._warn(f"uyarı: {self.number}: yazı boyu {t[5]} < {FS}: \"{t[4]}\"")
        if pt < MIN_PT:
            core._warn(f"uyarı: {self.number}: en küçük yazı {pt:.2f} pt basılır (< {MIN_PT})")
        super().write(target)


class Box:
    """Çizilmiş kutunun ölçüsü ve kenar noktaları."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    r = property(lambda s: s.x + s.w)
    b = property(lambda s: s.y + s.h)
    cx = property(lambda s: _num(s.x + s.w / 2))
    cy = property(lambda s: _num(s.y + s.h / 2))


# ---------------------------------------------------------------------------
# Yerel yardımcılar (C4 görünümü, 15 px alt sınırıyla)
# ---------------------------------------------------------------------------

def _content(w, name, meta, desc, items, size, dsize):
    """Kutu içi satırları ``(metin, boy, kalınlık, renk, sola_dayalı)`` olarak hazırlar."""
    out = []
    if name:
        for v in ([name] if isinstance(name, str) else name):
            out.append((v, size, 700, INK, False))
    if meta:
        for v in ([meta] if isinstance(meta, str) else meta):
            out.append((v, FS, 400, MUTED, False))
    for para in ([desc] if isinstance(desc, str) else (desc or [])):
        for v in wrap(para, w - 24, dsize):
            out.append((v, dsize, 400, INK, False))
    for item in items or []:
        bullet = not item.startswith(("«", "["))
        first, rest = ("• ", "   ") if bullet else ("", "")
        parts = wrap(item, w - 24 - text_width(first, dsize), dsize)
        for i, v in enumerate(parts):
            out.append(((first if i == 0 else rest) + v, dsize, 400, INK, True))
    return out


def _measure(lines):
    if not lines:
        return 0, []
    offs, cur = [0], 0
    for i in range(1, len(lines)):
        gap = 4 if lines[i - 1][1] != lines[i][1] or lines[i - 1][3] != lines[i][3] else 0
        cur += line_step(lines[i][1]) + gap
        offs.append(cur)
    return cur + 0.8 * lines[0][1], offs


def box_height(w, name=None, meta=None, desc=None, items=None, *, size=NS, dsize=FS, pad=12, shape="rect"):
    """``box`` ile çizilecek kutunun gereken yüksekliği."""
    extra = {"db": 24, "store": 12, "browser": 22}.get(shape, 0)
    return int(round(_measure(_content(w, name, meta, desc, items, size, dsize))[0] + 2 * pad + extra))


def box(d, x, y, w, name=None, meta=None, desc=None, items=None, *, h=None, fill=TEAL, shape="rect",
        size=NS, dsize=FS, pad=12, radius=8, valign="middle", stroke=LINE, dashed=False, width=1.7):
    """Ad (kalın), tür satırı (soluk), açıklama ve madde listesi taşıyan kutu; ``Box`` döndürür.

    ``shape``: rect | db | store | queue | browser | ext (gölgeli dış öğe).
    """
    lines = _content(w, name, meta, desc, items, size, dsize)
    content_h, offs = _measure(lines)
    extra_top = {"db": 24, "store": 12, "browser": 22}.get(shape, 0)
    if h is None:
        h = int(round(content_h + 2 * pad + extra_top))
    if shape == "db":
        d._cylinder(x, y, w, h, fill, ry=12)
    elif shape == "store":
        _folder(d, x, y, w, h, fill)
    elif shape == "queue":
        _queue(d, x, y, w, h, fill)
    elif shape == "browser":
        d.rect(x, y, w, h, fill, radius=radius)
        d.line([(x, y + 22), (x + w, y + 22)], width=1.2)
        for i in range(3):
            d.ellipse(x + 14 + 12 * i, y + 11, 3.5, 3.5, WHITE)
    elif shape == "ext":
        d.rect(x + 5, y + 5, w, h, "#cfdae7", radius=radius, stroke="none")
        d.rect(x, y, w, h, fill, radius=radius, width=2)
    else:
        d.rect(x, y, w, h, fill, radius=radius, stroke=stroke, dashed=dashed, width=width)
    top, avail = y + extra_top, h - extra_top
    if valign == "top":
        y0 = top + pad + 0.76 * (lines[0][1] if lines else FS)
    else:
        y0 = top + (avail - content_h) / 2 + 0.76 * (lines[0][1] if lines else FS)
    for (value, s, weight, color, left), off in zip(lines, offs):
        if left:
            d.text(_num(x + 12), _num(y0 + off), value, s, weight=weight, color=color)
        else:
            d.text(_num(x + w / 2), _num(y0 + off), value, s, anchor="middle", weight=weight, color=color)
    return Box(x, y, w, h)


def person(d, cx, y, name, desc=None, *, external=False, w=200):
    """C4 kişisi: baş dairesi ve omuz kutusu. (cx, y) başın üst ortası; ``Box`` (gövde) döndürür."""
    fill = AMBER if external else BLUE
    meta = "[Kişi, dış]" if external else "[Kişi]"
    body_h = box_height(w, name, meta, desc, pad=14)
    top = y + 48
    d.ellipse(cx, y + 24, 24, 24, fill)
    return box(d, _num(cx - w / 2), top, w, name, meta, desc, h=body_h, fill=fill, radius=22, pad=14)


def rel(d, pts, label=None, tech=None, *, at=None, anchor=None, dashed=True, end="ok", start=None, size=FS):
    """C4 ilişkisi: kesik çizgi, açık ok, haleli etiket ve altında "[teknoloji]".

    ``label`` bir satır listesi olabilir. ``at`` verilmezse etiket en uzun parçanın ortasına,
    yatayda çizginin üstüne, dikeyde sağına yazılır.
    """
    d.link(pts, end=end, start=start, dashed=dashed)
    labels = [] if not label else ([label] if isinstance(label, str) else list(label))
    rows = [(v, INK) for v in labels] + ([(f"[{tech}]", MUTED)] if tech else [])
    if not rows:
        return
    if at:
        mx, my = at
        ys = [my + STEP * i for i in range(len(rows))]
        anchor = anchor or "middle"
    else:
        mx, my, horizontal = core._longest_mid(pts)
        if horizontal:
            # etiketler çizginin üstünde, teknoloji altında
            anchor = anchor or "middle"
            ys = [my - 8 - STEP * (len(labels) - 1 - i) for i in range(len(labels))]
            if tech:
                ys.append(my + 20)
        else:
            anchor = anchor or "start"
            mx += 8
            y0 = my + size * 0.36 - STEP * (len(rows) - 1) / 2
            ys = [y0 + STEP * i for i in range(len(rows))]
    for (v, color), yy in zip(rows, ys):
        d.label(_num(mx), _num(yy), v, size, anchor=anchor, color=color)


def legend(d, x, y, items, *, title="Gösterim", w=None):
    """Gösterim kutusu. ``items``: [(tür, metin)], tür: renk kodu | "sınır" | "ilişki" | "akış" | "kesik"."""
    w = w or int(max(text_width(t, FS) for _, t in items) + 74)
    h = 40 + 26 * len(items)
    d.rect(x, y, w, h, WHITE, width=1.2)
    d.text(x + 12, y + 24, title, FS, weight=700)
    yy = y + 40
    for kind, text in items:
        if kind == "sınır":
            d.rect(x + 12, yy, 30, 16, "none", radius=3, width=1.2, dashed=True, stroke=MUTED)
        elif kind == "ilişki":
            d.link([(x + 12, yy + 8), (x + 42, yy + 8)], end="ok", dashed=True)
        elif kind == "akış":
            d.link([(x + 12, yy + 8), (x + 42, yy + 8)], end="ok")
        elif kind == "güven":
            d.rect(x + 12, yy, 30, 16, "none", radius=3, width=1.6, dashed=True, stroke=BOUNDARY)
        elif kind == "gerçekleştirme":
            d.link([(x + 12, yy + 8), (x + 42, yy + 8)], end="genel", dashed=True)
        else:
            d.rect(x + 12, yy, 30, 16, kind, radius=3, width=1.2)
        d.text(x + 52, yy + 13, text, FS)
        yy += 26
    return Box(x, y, w, h)


def boundary(d, x, y, w, h, label, kind=None, *, top=False, color=MUTED):
    """Kesik sınır; etiket sol altta (``top=True`` ise sol üstte)."""
    d.rect(x, y, w, h, "none", radius=10, dashed=True, stroke=color, width=1.6)
    ty = y + 24 if top else y + h - 14
    d.text(x + 14, ty, label, 16, weight=700, color=INK if color == MUTED else color)
    if kind:
        d.text(_num(x + 20 + text_width(label, 16, 700)), ty, f"[{kind}]", FS, color=MUTED)


def note(d, x, y, w, lines, *, fill=AMBER, title=None):
    """Kıvrık köşeli not; satırlar ``w`` genişliğinde sarılır. ``Box`` döndürür."""
    rows = []
    if title:
        rows.append((title, 700))
    for para in lines:
        rows += [(v, 400) for v in wrap(para, w - 34, FS)]
    h = 20 + STEP * (len(rows) - 1) + 12 + 12
    d.polygon([(x, y), (x + w - 15, y), (x + w, y + 15), (x + w, y + h), (x, y + h)], fill)
    d.line([(x + w - 15, y), (x + w - 15, y + 15), (x + w, y + 15)])
    for i, (v, weight) in enumerate(rows):
        d.text(x + 12, y + 24 + STEP * i, v, FS, weight=weight)
    return Box(x, y, w, h)


def step_box(d, x, y, w, h, title, lines=(), *, fill=BLUE, size=16, radius=10):
    """Akış adımı: kalın başlık ve ortalı ayrıntı satırları."""
    return box(d, x, y, w, title, None, None, None, h=h, fill=fill, size=size, radius=radius) if not lines else \
        box(d, x, y, w, title, None, list(lines), h=h, fill=fill, size=size, radius=radius)


def arrow(d, pts, label=None, *, at=None, anchor="middle", dashed=False, color=INK, end="ok"):
    """Sürekli akış oku ve haleli etiket."""
    d.link(pts, end=end, dashed=dashed)
    if label:
        rows = [label] if isinstance(label, str) else label
        if at is None:
            mx, my, horizontal = core._longest_mid(pts)
            if horizontal:
                at, anchor = (mx, my - 8 - STEP * (len(rows) - 1)), "middle"
            else:
                at, anchor = (mx + 8, my + 5 - STEP * (len(rows) - 1) / 2), "start"
        for i, v in enumerate(rows):
            d.label(_num(at[0]), _num(at[1] + STEP * i), v, FS, anchor=anchor, color=color)


C4_LEGEND = [(BLUE, "Kişi / yazılım sistemi"), (TEAL, "Kapsayıcı"), (AMBER, "Dış öğe"),
             ("sınır", "Sistem sınırı"), ("ilişki", "İlişki [teknoloji]")]


# ---------------------------------------------------------------------------
# A01 · C4 sistem bağlamı
# ---------------------------------------------------------------------------

def a01():
    d = Sheet("A01", "C4 bağlam", "VocalScope ve çevresindeki kişi ve sistemler",
              "VocalScope; kayıt sahibi, oturumsuz ziyaretçi ve geliştirici ekibin kullandığı tek "
              "yazılım sistemidir. Sistem isteğe bağlı açıklama için Anthropic API'ye yalnız izinli "
              "sayısal ölçümleri gönderir, şifreli yedeği uzak depoya yazar, TLS sertifikasını ACME ile "
              "alır ve GitHub üzerinden dağıtılır. E-posta gönderilmez.", 880)
    p1 = person(d, 150, 96, "Kayıt sahibi", "Sesini kaydeder, canlı izi ve kanıtı inceler.", w=220)
    p2 = person(d, 440, 96, "Ziyaretçi", "Oturumsuz; tanıtım, hesap açma ve giriş.", w=200)
    p3 = person(d, 800, 96, "Geliştirici", "İki kişilik ekip; kodu yazar, yayına alır.", w=200)
    s = box(d, 40, 370, 560, "VocalScope", "[Yazılım sistemi]",
            "Tarayıcıda canlı perde izi; sunucuda kayıt saklama, kanıt aralıklı analiz, kesit dinleme "
            "ve geçmiş özeti. Tek VPS üzerinde Docker Compose ile çalışır.", fill=BLUE, h=116)
    gh = box(d, 710, 370, 200, "GitHub", "[Yazılım sistemi, dış]",
             "Kaynak depo, Actions CI/CD, GHCR imaj kaydı.", fill=AMBER, shape="ext", h=116)
    rel(d, [(p1.cx, p1.b), (p1.cx, s.y)], "Kaydeder, dinler", "HTTPS, tarayıcı")
    rel(d, [(p2.cx, p2.b), (p2.cx, s.y)], "Hesap açar, girer", "HTTPS", at=(p2.cx - 8, 300), anchor="end")
    rel(d, [(p3.cx, p3.b), (p3.cx, gh.y)], ["Kod, PR,", "sürüm etiketi"], "git", at=(p3.cx - 8, 296), anchor="end")
    rel(d, [(p3.x, 200), (570, 200), (570, s.y)], ["İzler, işletir"], "HTTPS, SSH", at=(578, 300), anchor="start")
    rel(d, [(gh.x, 428), (s.r, 428)], "Dağıtır", "SSH", at=(655, 420))
    by = 600
    ext = [
        ("Anthropic API", "İsteğe bağlı açıklama; yalnız izinli sayısal ölçümler gider."),
        ("Uzak yedek deposu", "Storage Box; şifreli; en eski yedek ≤ 28 gün (sınır 30 gün)."),
        ("DNS sağlayıcı", "Alan adı ve A/AAAA kayıtları."),
        ("Let's Encrypt", "ACME sertifika yetkilisi."),
    ]
    xs = [20, 250, 480, 710]
    boxes = []
    for x, (name, desc) in zip(xs, ext):
        boxes.append(box(d, x, by, 205, name, "[Yazılım sistemi, dış]", desc, fill=AMBER, shape="ext", h=124))
    a, b, c, e = boxes
    rel(d, [(a.cx, s.b), (a.cx, by)], "Açıklama ister", "HTTPS, JSON şema, 4 s", at=(a.cx + 8, 520), anchor="start")
    rel(d, [(b.cx, s.b), (b.cx, by)], "Yedek, silme defteri", "SFTP, şifreli", at=(b.cx + 8, 520), anchor="start")
    rel(d, [(c.cx, by), (c.cx, s.b)], "Ad çözümü", "DNS", at=(c.cx + 8, 510), anchor="start")
    rel(d, [(s.r, 470), (650, 470), (650, 560), (e.cx, 560), (e.cx, by)], "Sertifika alır", "ACME",
        at=(e.cx + 8, 520), anchor="start")
    note(d, 20, 755, 470, ["E-posta yalnız giriş kimliğidir. Sistem e-posta göndermez: doğrulama, "
                           "parola sıfırlama ve bildirim postası yoktur, SMTP hizmeti bağlanmaz."],
         title="E-posta yok")
    legend(d, 700, 745, [(BLUE, "Kişi / iç sistem"), (AMBER, "Dış kişi / sistem"), ("ilişki", "İlişki [teknoloji]")])
    d.write()


# ---------------------------------------------------------------------------
# A02 · C4 kapsayıcılar
# ---------------------------------------------------------------------------

def a02():
    d = Sheet("A02", "C4 kapsayıcı", "Kapsayıcılar ve aralarındaki protokoller",
              "Tarayıcıdaki tek sayfa uygulama Caddy üzerinden HTTPS JSON ve Range ses istekleriyle API'ye "
              "ulaşır. API ve analiz işçisi verileri ve iş kuyruğunu PostgreSQL'de, sesleri Garage'ın özel "
              "bucket'larında tutar; yedek işi ikisini de uzak depoya şifreli kopyalar. İzleme yığını ölçüm "
              "ve günlükleri toplar, açıklama isteği yalnız API'den Anthropic'e gider.", 1120)
    p = person(d, 470, 88, "Kayıt sahibi", None, w=200)
    boundary(d, 15, 240, 910, 750, "VocalScope", "Yazılım sistemi", top=True)
    mx, mw = 330, 280
    spa = box(d, mx, 262, mw, "Tek sayfa uygulama", "[React 19.3, TypeScript 6, Vite 8]",
              "Kayıt, canlı iz, inceleme ve geçmiş; ses tarayıcıda ölçülür.", shape="browser", h=128)
    cad = box(d, mx, 460, mw, "Kenar sunucusu", "[Caddy 2.11]",
              "TLS, başlıklar, hız sınırı; /api/v1 yolunu API'ye iletir.", h=104)
    api = box(d, mx, 620, mw, "Web API", "[FastAPI, Python 3.14]",
              "Oturum, sahiplik, kayıt, analiz isteği, kesit, özet.", h=104)
    wrk = box(d, mx, 760, mw, "Analiz işçisi", "[Python 3.14]",
              "İş kapar; pYIN, RMVPE, Silero VAD; kanıtı yayımlar.", h=104)
    bak = box(d, mx, 890, mw, "Yedek işi", "[pgBackRest 2.60, restic]", "WAL, günlük yedek, nesneler.", h=80)
    pg = box(d, 30, 620, 210, "Veri ve iş kuyruğu", "[PostgreSQL 18]",
             ["18 tablo. Kuyruk: analyses, reference_versions ve analysis_reference_inputs satırlarında state, lease_until."],
             shape="db", h=356)
    gar = box(d, 700, 620, 210, "Nesne deposu", "[Garage 2.x, S3]",
              ["Özel bucket'lar:"], ["attempt-audio", "reference-audio", "tmp-uploads", "[genel URL yok]"],
              shape="store", h=356)
    ops = box(d, 30, 400, 210, "İzleme", "[ops profili]",
              ["Prometheus 3, Grafana, Loki 3, Alloy"], h=124)
    ant = box(d, 700, 96, 210, "Anthropic API", "[Dış sistem]", "İsteğe bağlı açıklama.", fill=AMBER, shape="ext", h=110)
    sto = box(d, mx, 1026, mw, "Uzak yedek deposu", "[Hetzner Storage Box]", None, fill=AMBER, shape="ext", h=74)
    rel(d, [(p.cx, p.b), (p.cx, spa.y)], "Kullanır", None)
    rel(d, [(510, spa.b), (510, cad.y)], "API çağrıları", "HTTPS JSON, Range", at=(516, 416), anchor="start")
    rel(d, [(430, cad.y), (430, spa.b)], "Statik dosyalar", "HTTPS", at=(422, 416), anchor="end")
    rel(d, [(cad.cx, cad.b), (cad.cx, api.y)], "Ters vekil", "HTTP :8000, edge ağı")
    for src, y in ((api, 660), (wrk, 800), (bak, 926)):
        rel(d, [(src.x, y), (pg.r, y)], None, "SQL", at=(285, y + 20))
        rel(d, [(src.r, y), (gar.x, y)], None, "S3 API", at=(655, y + 20))
    rel(d, [(api.r, 640), (680, 640), (680, 151), (ant.x, 151)], "Açıklama ister", "HTTPS, JSON şema, 4 s",
        at=(688, 300), anchor="start")
    rel(d, [(ops.r, 500), (285, 500), (285, 600), (360, 600), (360, api.y)], "Kazır", "/metrics",
        at=(250, 470), anchor="start")
    rel(d, [(bak.cx, bak.b), (bak.cx, sto.y)], "Şifreli kopya [SFTP]", at=(bak.cx + 8, 1012), anchor="start")
    legend(d, 30, 1000, [(TEAL, "Kapsayıcı"), (AMBER, "Dış öğe")], title="Gösterim")
    d.write()


# ---------------------------------------------------------------------------
# A03 · Tarayıcı ses boru hattı ve gecikme bütçesi
# ---------------------------------------------------------------------------

def a03():
    d = Sheet("A03", "Tarayıcı boru hattı", "Tarayıcı ses boru hattı ve gecikme bütçesi",
              "Mikrofon sesi AudioWorklet'te 128 karelik bloklarla yakalanır, 2048 örneklik paketlerle Web "
              "Worker'daki McLeod perde ölçerine gider ve requestAnimationFrame ile çizilir. Aynı bloklar sekme "
              "belleğinde biriktirilir, bitişte mono 16-bit WAV'a çevrilip Idempotency-Key ile gönderilir. "
              "Tahmini uçtan uca gecikme yaklaşık 120 ms'dir ve NFR-01'in 300 ms p95 sınırının altında kalır.", 1100)
    lx, lw, rx, rw = 20, 430, 510, 410
    d.text(lx, 112, "Canlı iz yolu (her ses bloğu)", 17, weight=700)
    d.text(rx, 112, "Kayıt yolu (Bitir ve kaydet)", 17, weight=700)
    left = [
        ("getUserMedia", "[ana iş parçacığı]", "Mikrofon izni; yankı, gürültü ve kazanç işlemleri kapalı.", BLUE),
        ("AudioContext", "[ana iş parçacığı]", "sampleRate aygıttan okunur (ör. 48 000 Hz); varsayılmaz.", BLUE),
        ("CaptureWorklet", "[AudioWorkletNode, ses iş parçacığı]", "128 karelik blok (48 kHz'de 2,7 ms), halka arabelleğe yazar.", TEAL),
        ("PitchWorker", "[Web Worker, pitchy]", "McLeod perdesi; açıklık < 0,9 ise nokta yerine boşluk.", TEAL),
        ("TraceRenderer", "[uPlot / Canvas, ana iş parçacığı]", "requestAnimationFrame ile yeni noktaları çizer.", BLUE),
    ]
    ys, y = [], 130
    boxes = []
    for name, meta, desc, fill in left:
        b = box(d, lx, y, lw, name, meta, desc, fill=fill, h=84)
        boxes.append(b)
        y = b.b + 40
    labels = ["MediaStream", "Float32 bloklar", "MessagePort: 2048 örnek", "{t, f0, açıklık} | boşluk nedeni"]
    for a, b, lab in zip(boxes, boxes[1:], labels):
        arrow(d, [(a.cx, a.b), (a.cx, b.y)], lab, at=(a.cx + 10, a.b + 25), anchor="start")
    scr = box(d, lx, y, lw, "Ekran", None, "Bir sonraki sunum karesinde ilk iz noktası görünür.", fill=WHITE, h=64)
    arrow(d, [(boxes[-1].cx, boxes[-1].b), (scr.cx, scr.y)], "sunum", at=(scr.cx + 10, scr.y - 15), anchor="start")
    # performance.mark noktaları
    for b, mark in ((boxes[2], "vs:capture"), (boxes[3], "vs:pitch"), (boxes[4], "vs:draw")):
        d.label(_num(b.cx - 10), _num(b.b + 25), f"mark {mark}", FS, anchor="end", color=BOUNDARY)
    right = [
        ("PCM biriktirici", "[ana iş parçacığı]", "Bloklar kayıt boyunca Float32 olarak toplanır.", TEAL),
        ("WavEncoder", "[ana iş parçacığı]", "Mono, 16-bit PCM WAV; başlıkta gerçek örnekleme hızı.", TEAL),
        ("UploadQueue", "[sekme belleği; kalıcı değil]", "WAV ve Idempotency-Key yeniden denemede yalnız bu sekmede tutulur "
         "(TK-02).", AMBER),
        ("ApiClient", "[openapi-fetch]", "POST /api/v1/attempts (multipart, audio/wav). 201 yeni, 200 tekrar; "
         "hata olursa aynı anahtarla yeniden dener.", BLUE),
    ]
    y = boxes[2].y
    rb = []
    for name, meta, desc, fill in right:
        h = max(84, box_height(rw, name, meta, desc))
        b = box(d, rx, y, rw, name, meta, desc, fill=fill, h=h)
        rb.append(b)
        y = b.b + 30
    arrow(d, [(boxes[2].r, boxes[2].cy), (rx, rb[0].cy)], "kopya", at=(480, boxes[2].cy - 8))
    for a, b in zip(rb, rb[1:]):
        arrow(d, [(a.cx, a.b), (b.cx, b.y)])
    # gecikme bütçesi
    top = 890
    d.line([(20, top - 22), (920, top - 22)], color="#cfdae7", width=1)
    d.text(20, top, "Gecikme bütçesi: ses olayından ekrandaki ilk iz noktasına (tahmin)", 17, weight=700)
    x0, scale, by, bh = 40, 2.8, top + 64, 34
    parts = [("Giriş", "~20", 20, BLUE), ("Pencere", "42,7", 42.7, TEAL), ("Hesap", "<5", 5, AMBER),
             ("rAF", "≤16,7", 16.7, BLUE), ("Sunum", "~33", 33, TEAL)]
    x = x0
    above = {"Giriş", "Pencere", "rAF"}
    for name, val, ms, fill in parts:
        w = ms * scale
        d.rect(_num(x), by, _num(w), bh, fill, width=1.2)
        cx = _num(x + w / 2)
        if name in above:
            d.text(cx, by - 30, name, FS, anchor="middle", weight=700)
            d.text(cx, by - 10, f"{val} ms", FS, anchor="middle")
        else:
            d.text(cx, by + bh + 20, name, FS, anchor="middle", weight=700)
            d.text(cx, by + bh + 40, f"{val} ms", FS, anchor="middle")
        x += w
    total_x = x
    d.line([(_num(total_x), by - 6), (_num(total_x), by + bh + 30)], color=INK, width=1.6)
    d.text(_num(total_x + 8), by + bh + 26, "toplam ≈ 120 ms", FS, weight=700)
    lim = x0 + 300 * scale
    d.line([(_num(lim), by - 40), (_num(lim), by + bh + 30)], color=BOUNDARY, width=2.2, dashed=True)
    d.text(_num(lim - 8), by - 26, "NFR-01: p95 ≤ 300 ms", FS, anchor="end", weight=700, color=BOUNDARY)
    d.label(_num((total_x + lim) / 2), by - 8, "pay ≈ 180 ms", FS, anchor="middle", color=MUTED)
    d.line([(_num(total_x), by + bh / 2), (_num(lim), by + bh / 2)], color=MUTED, width=1, dashed=True)
    d.text(20, by + bh + 72, "Girdi gecikmesi AudioContext.baseLatency ve aygıt bilgisinden tahmin edilir; diğer "
           "parçalar performance.mark ile ölçülür.", FS, color=MUTED)
    d.text(20, by + bh + 94, "KAB-03 düzeneği uçtan uca süreyi her masaüstü profilinde ayrıca ölçer.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A04 · C4 API bileşenleri (altıgen düzen)
# ---------------------------------------------------------------------------

def a04():
    d = Sheet("A04", "C4 bileşen", "Web API bileşenleri: altıgen düzen",
              "HTTP yönlendiricileri ve ara katmanlar uygulama servislerini çağırır; servisler alan modelini "
              "ve port arayüzlerini kullanır. PostgreSQL, S3, Anthropic ve yerel şablon adaptörleri portları "
              "gerçekleştirir. Bütün bağımlılık okları içe, alan modeline doğrudur; alan modeli hiçbir "
              "çerçeveye bağlı değildir.", 1000)
    # altıgen çekirdek
    hx0, hx1, ht, hb, a = 245, 685, 120, 960, 60
    cy = (ht + hb) / 2
    d.polygon([(hx0, cy), (hx0 + a, ht), (hx1 - a, ht), (hx1, cy), (hx1 - a, hb), (hx0 + a, hb)], FAINT)
    d.text(hx0 + a + 10, ht + 26, "Uygulama çekirdeği", 16, weight=700)
    d.text(hx0 + a + 10, ht + 46, "[çerçeveden bağımsız Python]", FS, color=MUTED)
    app = box(d, 320, 190, 300, "Uygulama servisleri", "[Bileşen: use case]", None,
              ["AttemptService", "ReferenceService", "AnalysisService", "ClipService", "ComparisonService",
               "SummaryService", "ExplanationService", "DeletionService"], fill=WHITE, h=250)
    dom = box(d, 320, 490, 300, "Alan modeli", "[packages/domain-py: domain]", None,
              ["Attempt, Analysis, EvidenceWindow, Measurement, Finding, ReferenceSource/Version",
               "Kurallar: aralık [startMs, endMs), sent farkı, eğilim için en az üç deneme, sahiplik"],
              fill=WHITE, h=190)
    prt = box(d, 320, 730, 300, "Portlar", "[«interface», packages/domain-py]", None,
              ["AttemptRepository", "ReferenceRepository", "JobQueue", "ObjectStore", "ExplanationProvider",
               "Clock, IdGenerator"], fill=WHITE, h=196)
    # sürücü adaptörler (sol)
    d.text(20, 112, "Sürücü adaptörler", 16, weight=700)
    mid = box(d, 20, 130, 210, "Ara katmanlar", "[Starlette middleware]", None,
              ["istek kimliği", "oturum çerezi", "Origin denetimi", "Cache-Control: no-store"], fill=TEAL, h=176)
    rtr = box(d, 20, 350, 210, "HTTP yönlendiricileri", "[FastAPI APIRouter]", None,
              ["auth (accounts, session)", "attempts", "references", "analyses", "clips", "comparisons",
               "history"], fill=TEAL, h=230)
    rel(d, [(mid.cx, mid.b), (mid.cx, rtr.y)], "sarar", None)
    rel(d, [(rtr.r, 400), (app.x, 400)], "çağırır", None, at=(285, 392))
    rel(d, [(app.cx, app.b), (app.cx, dom.y)], "kullanır", None)
    rel(d, [(app.r - 30, app.b), (app.r - 30, 465), (645, 465), (645, 760), (prt.r, 760)], "kullanır", None,
        at=(653, 600), anchor="start")
    rel(d, [(prt.cx, prt.y), (prt.cx, dom.b)], "tipleri kullanır", None)
    # sürülen adaptörler (sağ)
    d.text(720, 112, "Sürülen adaptörler", 16, weight=700)
    ad = [
        ("PostgresAdapter", ["[SQLAlchemy 2,", "psycopg 3]"], "AttemptRepository, ReferenceRepository, JobQueue"),
        ("S3 istemcisi", "[boto3 → Garage]", "ObjectStore"),
        ("AnthropicAdapter", "[Anthropic SDK]", "ExplanationProvider; json_schema çıktı, 4 s"),
        ("LocalTemplate", "[Jinja şablonu]", "ExplanationProvider; dış hizmet yokken"),
        ("Saat, kimlik üretici", "[stdlib, UUIDv7]", "Clock, IdGenerator"),
    ]
    y = 130
    for name, meta, desc in ad:
        b = box(d, 720, y, 205, name, meta, desc, fill=AMBER if "Anthropic" in name else TEAL,
                h=136 if y == 130 else 104)
        d.link([(b.x, b.cy), (702, b.cy)], dashed=True)
        y = b.b + 26
    d.link([(702, 198), (702, 830), (prt.r, 830)], end="genel", dashed=True)
    d.label(661, 822, "«realize»", FS, anchor="middle")
    legend(d, 20, 760, [(TEAL, "Adaptör"), (WHITE, "Çekirdek bileşen"), (AMBER, "Dış hizmete giden"),
                        ("ilişki", "Bağımlılık"), ("gerçekleştirme", "Portu gerçekleştirir")], w=210)
    d.write()


# ---------------------------------------------------------------------------
# A05 · Sözleşme önce gelen API iş akışı
# ---------------------------------------------------------------------------

def a05():
    d = Sheet("A05", "Etkinlik", "Sözleşme önce gelen API iş akışı",
              "Değişiklik önce contracts/openapi.yaml dosyasında yapılır ve Spectral ile denetlenir. Web istemcisinin "
              "tipleri sözleşmeden üretilir; FastAPI uygulamasının dışa aktardığı şema oasdiff ile sözleşmeye karşı "
              "denetlenir ve Schemathesis çalışan API'yi sözleşmeye göre sınar. Bütün kapılar yeşil olmadan PR "
              "birleştirilemez.", 1060)
    lanes = d.swimlanes(20, 96, [225, 225, 225, 225], ["Sözleşme", "Web (apps/web)", "API (services/api)",
                                                       "CI kapısı"], 950, size=16)
    (l0, c0, r0), (l1, c1, r1), (l2, c2, r2), (l3, c3, r3) = lanes
    bw = 205

    def act(cx, y, *lines, fill=BLUE):
        h = 22 + STEP * len(lines)
        b = Box(_num(cx - bw / 2), y, bw, h)
        d.action(b.x, y, bw, h, *lines, fill=fill, size=FS)
        return b

    d.initial(c0, 150)
    s1 = act(c0, 176, "contracts/openapi.yaml", "değişikliği (PR)")
    s2 = act(c0, 270, "Spectral lint:", "operationId, örnek,", "Problem gövdesi")
    arrow(d, [(c0, 158), (c0, s1.y)])
    arrow(d, [(c0, s1.b), (c0, s2.y)])
    fork_y = 380
    d.bar(c0 - 40, c3 + 40, fork_y)
    arrow(d, [(c0, s2.b), (c0, fork_y - 3)])
    s3 = act(c1, 420, "openapi-typescript:", "schema.d.ts üretir")
    s5 = act(c2, 420, "FastAPI uygulaması,", "Pydantic modelleri")
    s7 = act(c3, 420, "oasdiff breaking:", "main ↔ PR sözleşmesi", fill=TEAL)
    for c, b in ((c1, s3), (c2, s5), (c3, s7)):
        arrow(d, [(c, fork_y + 3), (c, b.y)])
    s4 = act(c1, 524, "ApiClient", "(openapi-fetch),", "tsc tip denetimi")
    s6 = act(c2, 524, "Şemayı dışa aktar:", "app.openapi() →", "openapi.json")
    s8 = act(c3, 524, "oasdiff diff:", "sözleşme ↔ dışa", "aktarılan şema", fill=TEAL)
    arrow(d, [(c1, s3.b), (c1, s4.y)])
    arrow(d, [(c2, s5.b), (c2, s6.y)])
    arrow(d, [(c3, s7.b), (c3, s8.y)])
    arrow(d, [(s6.r, s6.cy), (s8.x, s6.cy)])
    join_y = 668
    d.bar(c1 - 40, c3 + 40, join_y)
    arrow(d, [(c1, s4.b), (c1, join_y - 3)])
    arrow(d, [(c3, s8.b), (c3, join_y - 3)])
    d.decision(c3, 716)
    arrow(d, [(c3, join_y + 3), (c3, 703)])
    s9 = act(c3, 770, "Schemathesis:", "çalışan API'ye karşı", "(Postgres hizmeti)", fill=TEAL)
    arrow(d, [(c3, 729), (c3, s9.y)], "[yeşil]", at=(c3 + 10, 752), anchor="start")
    d.decision(c3, 900)
    arrow(d, [(c3, s9.b), (c3, 887)])
    s10 = act(c3, 950, "Birleştir (squash)", fill=GREEN)
    arrow(d, [(c3, 913), (c3, s10.y)], "[uyumlu]", at=(c3 + 10, 936), anchor="start")
    d.final(c3, s10.b + 30)
    arrow(d, [(c3, s10.b), (c3, s10.b + 17)])
    red = act(c2, 840, "PR kırmızı:", "sözleşmeyi veya", "uygulamayı düzelt", fill=RED)
    arrow(d, [(c3 - 19, 716), (c2, 716), (c2, red.y)], ["[kırıcı fark,", "tip hatası]"], at=(c2 + 8, 750), anchor="start")
    arrow(d, [(c3 - 19, 900), (red.r, 900)], None)
    d.label(_num(c3 - 26), 872, "[şema dışı", FS, anchor="end")
    d.label(_num(c3 - 26), 892, "yanıt]", FS, anchor="end")
    d.flow_final(c2, red.b + 34)
    arrow(d, [(c2, red.b), (c2, red.b + 22)])
    note(d, 30, 470, 205, ["Kırıcı fark yalnız yeni sürüm yoluyla (/api/v2) kabul edilir. /api/v1 içinde alan "
                           "silinmez ve isteğe bağlı alan zorunlu yapılmaz."], title="Sürüm kuralı")
    d.write()


# ---------------------------------------------------------------------------
# A06 · Analiz işçisi ve değerlendirme düzeneği
# ---------------------------------------------------------------------------

def a06():
    d = Sheet("A06", "Boru hattı", "Analiz işçisi ve değerlendirme düzeneği",
              "İşçi PostgreSQL kuyruğundan SKIP LOCKED ile iş kapar, 60 saniyelik kirayı heartbeat ile uzatır, sesi "
              "ffmpeg ile çözer ve perde, durak, hız ve eşleme ölçümlerini tek işlemde kanıt olarak yayımlar. "
              "Referans melodisi RMVPE ile ayrı hazırlama işinde bir kez çıkarılır, analiz onu reference_track_segments "
              "tablosundan okur; saatlik bakım döngüsü zaman aşımlarını süpürür ve silmeleri temizler. Çevrimdışı "
              "değerlendirme düzeneğinde KAB-11, KAB-12 ve KAB-13 eşikleri geçilmeden processor_version yayına alınmaz.", 1030)
    d.text(20, 112, "Üretim işçisi (vocalscope-worker, her iş için)", 17, weight=700)
    steps = [
        ("1 İş kapma", "SELECT … FOR UPDATE SKIP LOCKED; lease_token, lease_until = şimdi + 60 s; heartbeat 20 s"),
        ("2 Çözme", "ffmpeg: mono PCM, 16 kHz, 10 ms ızgara"),
    ]
    b1 = box(d, 20, 130, 440, steps[0][0], None, steps[0][1], fill=BLUE, h=96)
    b2 = box(d, 20, 262, 440, steps[1][0], None, steps[1][1], fill=BLUE, h=76)
    arrow(d, [(b1.cx, b1.b), (b2.cx, b2.y)])
    c1 = box(d, 20, 380, 210, "3a Kendi kaydı", None, "librosa 1.0 pYIN perde, sesli olasılığı", fill=TEAL, h=100)
    c2 = box(d, 250, 380, 210, "3b Referans", None, "hazır melodi reference_track_segments tablosundan okunur", fill=TEAL, h=100)
    c3 = box(d, 20, 516, 210, "4 Konuşma", None, "Silero VAD durakları; hece çekirdeği hızı (kendi kodumuz)", fill=TEAL, h=100)
    c4 = box(d, 250, 516, 210, "5 Eşleme", None, "ton ve oktav kaydırma, iki ankrajla pasaj eşleme", fill=TEAL, h=100)
    arrow(d, [(b2.cx - 110, b2.b), (c1.cx, c1.y)])
    arrow(d, [(b2.cx + 110, b2.b), (c2.cx, c2.y)])
    arrow(d, [(c1.cx, c1.b), (c3.cx, c3.y)])
    arrow(d, [(c2.cx, c2.b), (c4.cx, c4.y)])
    arrow(d, [(c3.r, c3.cy), (c4.x, c4.cy)])
    pub = box(d, 20, 656, 440, "6 Kanıt yayını (tek işlem)", None,
              "evidence_windows, measurements, findings yazılır; lease_token eşleşmezse sonuç atılır.", fill=GREEN, h=96)
    arrow(d, [(c4.cx, c4.b), (c4.cx, pub.y)])
    pitems = ["reference_versions kuyruğu", "ffmpeg → RMVPE melodisi", "[0..1 htdemucs, yalnız eval]",
              "yazar: reference_track_segments"]
    ph = box_height(220, "Referans hazırlama işi", "[ayrı iş, bir kez]", None, pitems, size=16)
    prep = box(d, 486, 370, 220, "Referans hazırlama işi", "[ayrı iş, bir kez]", None, pitems, fill=WHITE, h=ph,
               valign="top", dashed=True, size=16)
    rel(d, [(prep.x, c2.cy), (c2.r, c2.cy)], None)
    mitems = ["zaman aşımı süpürücüsü", "silme temizliği: bekleyen bütün tombstone'lar"]
    mh = box_height(220, "Bakım döngüsü", "[saatlik]", None, mitems, size=16)
    box(d, 486, prep.b + 12, 220, "Bakım döngüsü", "[saatlik]", None, mitems, fill=WHITE, h=mh, valign="top", size=16)
    store = box(d, 720, 112, 200, "PostgreSQL 18", None, "kuyruk: analyses, reference_versions, "
                "analysis_reference_inputs", fill=TEAL, shape="db", h=144)
    gar = box(d, 720, 272, 200, "Garage", None, "attempt-audio, reference-audio", fill=TEAL, shape="store", h=86)
    rel(d, [(b1.r, 178), (store.x, 178)], "SQL: kapma, heartbeat", None, at=(590, 170))
    rel(d, [(gar.x, 316), (b2.r, 316)], "S3 GET", None, at=(590, 308))
    note(d, 720, 376, 200, ["Kirası dolan processing satırını başka işçi yeni lease_token ile doğrudan yeniden "
                            "kapar; eski işçinin yayını atılır.", "Hata: state = failed ve neden kodu."],
         title="Kira ve hata")
    rel(d, [(pub.r, 730), (930, 730), (930, 200), (store.r, 200)], None)
    d.label(820, 722, "COMMIT, state = ready", FS, anchor="middle")
    # değerlendirme düzeneği
    top = 790
    d.line([(20, top - 10), (920, top - 10)], color="#cfdae7", width=1)
    d.text(20, top + 20, "Çevrimdışı değerlendirme düzeneği (eval/, her sürüm adayı için)", 17, weight=700)
    y = top + 40
    e1 = box(d, 20, y, 210, "Etiketli setler", "[set sürümü]", None,
             ["temiz vokal", "çalgılı vokal", "konuşma", "negatifler: sessizlik, yalnız çalgı"], fill=AMBER, h=170)
    e2 = box(d, 255, y, 200, "Çalıştırıcı", None, "Aynı boru hattı; kişi ve şarkı ayrımlı kapalı set. Rapor eval/reports altına yazılır.", fill=BLUE, h=170)
    e3 = box(d, 480, y, 210, "Ölçütler", "[mir_eval, kendi kodu]", None,
             ["perde: ≤ 50 cent oranı", "durak: ±150 ms eşleme", "negatif yanlış perde", "parselmouth yalnız referans"],
             fill=BLUE, h=170)
    e4 = box(d, 715, y, 205, "Sürüm kararı", None, None,
             ["KAB-11, 12, 13 eşikleri", "geçerse processor_version = paket sürümü + model SHA-256", "geçmezse yayın yok"], fill=GREEN, h=170)
    arrow(d, [(e1.r, e1.cy), (e2.x, e2.cy)])
    arrow(d, [(e2.r, e2.cy), (e3.x, e3.cy)])
    arrow(d, [(e3.r, e3.cy), (e4.x, e4.cy)])
    d.write()

# ---------------------------------------------------------------------------
# A07 · Yedek, geri yükleme ve silme defteri
# ---------------------------------------------------------------------------

def a07():
    d = Sheet("A07", "Yedek ve silme", "Yedek, geri yükleme ve silme defteri",
              "PostgreSQL pgBackRest ile, Garage nesneleri restic ile şifreli olarak uzak Storage Box'a yedeklenir "
              "ve en eski yedek ≤ 28 gündür (sınır 30 gün). Silme onayı yalnız ekleme yapılan silme defterine eşzamanlı "
              "yazılır ve yedek kümesinin dışında saklanır. Geri yükleme tatbikatı yalıtılmış ortamda veriyi geri "
              "yükler, defteri yeniden oynatır, doğrular ve ancak sonra erişimi açar.", 1090)
    d.text(20, 112, "Yedek akışı", 17, weight=700)
    pg = box(d, 20, 130, 200, "PostgreSQL 18", None, "pg_data, WAL", shape="db", h=100)
    ga = box(d, 20, 262, 200, "Garage", None, "garage_meta, garage_data", shape="store", h=90)
    de = box(d, 20, 384, 200, "DeletionService", "[API]", "silme onayı (COMMIT)", fill=BLUE, h=96)
    t1 = box(d, 270, 120, 330, "pgBackRest 2.60", None, None,
             ["WAL arşivi sürekli, archive_timeout 60 s", "tam: Pazar 02:30; fark: diğer günler 02:30",
              "retention-full-type=time, 21 gün → en eski kopya ≤ 28 gün", "repo AES-256 şifreli"], fill=TEAL, h=152)
    t2 = box(d, 270, 290, 330, "restic", None, None,
             ["her gün 03:30 anlık görüntü (salt okunur)", "forget --keep-within 28d --prune", "repo şifreli"],
             fill=TEAL, h=104)
    t3 = box(d, 270, 412, 330, "Silme defteri", "[deletion-ledger.jsonl, yalnız ekleme]", None,
             ["COMMIT'ten önce satır eklenir, fsync", "yalnız kimlik ve zaman; içerik yok", "hemen uzak kopyaya eklenir"],
             fill=AMBER, h=124)
    sb = box(d, 680, 120, 240, "Uzak yedek deposu", "[Hetzner Storage Box, SFTP :23]", None, fill=AMBER,
             shape="ext", h=416, valign="top")
    for y, name, desc in ((200, "/pgbackrest", "repo1"), (310, "/restic", "nesne deposu"),
                          (420, "/ledger", "yedek kümesinin dışında")):
        box(d, 700, y, 200, name, None, desc, fill=WHITE, h=72, size=16)
    arrow(d, [(pg.r, 170), (t1.x, 170)])
    arrow(d, [(ga.r, 320), (t2.x, 320)])
    arrow(d, [(de.r, 450), (t3.x, 450)])
    arrow(d, [(t1.r, 236), (700, 236)], "SFTP")
    arrow(d, [(t2.r, 346), (700, 346)], "SFTP")
    arrow(d, [(t3.r, 456), (700, 456)], "SFTP")
    # silme saatleri
    top = 585
    d.line([(20, top - 20), (920, top - 20)], color="#cfdae7", width=1)
    d.text(20, top + 8, "Silme saatleri (onaydan itibaren)", 17, weight=700)
    x0, day = 170, 24
    axis_y = top + 140
    d.link([(x0, axis_y), (x0 + 31 * day, axis_y)], end="ok")
    for g in (0, 1, 7, 14, 21, 28, 30):
        x = x0 + g * day
        d.line([(x, axis_y - 5), (x, axis_y + 5)], width=1.4)
        if g != 1:
            d.text(x, axis_y + 24, "t0" if g == 0 else f"{g} g", FS, anchor="middle")
    d.text(20, top + 58, "Aktif depo", FS, weight=700)
    d.rect(x0, top + 44, day, 20, RED, width=1.2)
    d.line([(x0 + day, top + 36), (x0 + day, top + 72)], color=BOUNDARY, width=2.2)
    d.text(x0 + day + 10, top + 59, "active_due_at = requested_at + 24 saat (uyarı eşiği); saatlik temizlik", FS)
    d.text(20, top + 104, "Yedekler", FS, weight=700)
    d.rect(x0, top + 90, 28 * day, 20, AMBER, width=1.2)
    d.rect(x0 + 28 * day, top + 90, 2 * day, 20, "none", width=1.2, dashed=True)
    d.text(x0 + 10, top + 105, "yedekte kalır; erişilemez, geri yüklemede defter yeniden uygular", FS)
    d.text(20, top + 190, "t0 = requested_at: erişim hemen kesilir; deletion_tombstones ve defter satırı yazılır.",
           FS, color=MUTED)
    d.text(20, top + 212, "Saatlik temizlik bekleyen bütün tombstone'ların nesne ve satırlarını siler (active_erased_at); "
           "active_due_at geçerse uyarı.", FS, color=MUTED)
    d.text(20, top + 234, "En eski yedek ≤ 28 gün (sınır 30 gün): son kopyanın süresi dolunca backup_erased_at yazılır.",
           FS, color=MUTED)
    # geri yükleme tatbikatı
    top = 862
    d.line([(20, top - 20), (920, top - 20)], color="#cfdae7", width=1)
    d.text(20, top + 8, "Geri yükleme tatbikatı (ayda bir ve U24'te)", 17, weight=700)
    steps = [
        ("1 Yalıtılmış ortam", "ayrı compose projesi; dış trafik ve Anthropic kapalı"),
        ("2 Geri yükle", "pgbackrest restore; restic restore → Garage"),
        ("3 Defteri oynat", "yedek anından sonraki silmeler ve özet geçersizleştirmeleri"),
        ("4 Doğrula", "sayımlar; silinen kimlikler 404; örnek kesit (KAB-17)"),
        ("5 Erişimi aç", "Caddy yönlendirmesi; sonuç runbook'a yazılır"),
    ]
    xs = [20 + i * 182 for i in range(5)]
    bs = []
    for x, (name, desc) in zip(xs, steps):
        bs.append(box(d, x, top + 30, 164, name, None, desc, fill=GREEN if name.startswith("5") else BLUE, h=150,
                      size=16))
    for a, b in zip(bs, bs[1:]):
        arrow(d, [(a.r, a.cy), (b.x, b.cy)])
    d.text(20, top + 214, "Defter yedek kümesinin dışında tutulduğu için, eski bir yedekten dönen kayıt erişime açılmadan "
           "önce yeniden silinir.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A08 · Docker Compose topolojisi
# ---------------------------------------------------------------------------

def _svc(d, x, y, w, h, name, image, items, fill=TEAL):
    return box(d, x, y, w, name, f"[{image}]", None, items, fill=fill, h=h, size=16, valign="top", pad=10)


def a08():
    d = Sheet("A08", "Dağıtım", "Docker Compose topolojisi: tek VPS",
              "Tek Hetzner VPS üzerinde Docker Compose üç ağ kurar: edge ağında Caddy, API ve Grafana; dışa kapalı "
              "internal ağında API, işçi, PostgreSQL, Garage, yedek işi ve izleme yığını; dış bağlantı için egress "
              "ağında API (yalnız Anthropic), Grafana ve yedek işi bulunur. Dışarıya yalnız Caddy'nin 80 ve 443 "
              "portları açıktır; staging aynı makinede ayrı compose projesi, ağ ve birimlerle çalışır.", 1100)
    d.text(918, 106, "İnternet: HTTPS 443, HTTP 80 → 443", FS, anchor="end", weight=700)
    d.node3d(20, 134, 885, 952, "Hetzner Cloud CPX42 · 8 vCPU (paylaşımlı) / 16 GB · Ubuntu 26.04 LTS · Finlandiya")
    d.text(32, 200, "UFW: 22/tcp yalnız anahtar · 80/tcp · 443/tcp+udp · diğerleri kapalı · Docker Engine 29, "
           "Compose v5", FS, color=MUTED)
    d.text(32, 228, "Compose projesi: vocalscope", 16, weight=700)
    cad = _svc(d, 620, 244, 260, 126, "caddy", "caddy:2.11 + ratelimit",
               ["yayımlı: 80, 443/tcp, 443/udp", "birim: caddy_data, web_dist (ro)", "<alan-adı>, ops.<alan-adı>"])
    d.link([(820, 114), (820, cad.y)], end="ok")
    edge_y, int_y, egr_y = 404, 640, 852
    d.line([(40, edge_y), (880, edge_y)], color=LINE, width=4)
    d.label(48, edge_y - 10, "ağ: edge", FS, anchor="start", weight=700)
    d.line([(40, int_y), (880, int_y)], color=LINE, width=4)
    d.label(48, int_y - 10, "ağ: internal (internal: true)", FS, anchor="start", weight=700)
    d.line([(30, egr_y), (900, egr_y)], color=BOUNDARY, width=4)
    d.label(48, egr_y - 10, "ağ: egress (dışa HTTPS, SFTP)", FS, anchor="start", weight=700, color=BOUNDARY)
    d.line([(cad.cx, cad.b), (cad.cx, edge_y)], width=2)
    api = _svc(d, 40, 436, 250, 172, "api", "ghcr.io/…/api@sha256",
               ["iç port 8000, yayımlanmaz", "sağlık: GET /healthz", "birim: ledger (yalnız ekleme)",
                "egress: yalnız Anthropic HTTPS", "depends_on: migrate tamam"])
    d.line([(api.cx, edge_y), (api.cx, api.y)], width=2)
    d.line([(api.cx, api.b), (api.cx, int_y)], width=2)
    d.line([(api.x, 590), (30, 590), (30, egr_y)], width=2, color=BOUNDARY)
    mig = _svc(d, 310, 436, 200, 172, "migrate", "api imajı, tek sefer",
               ["alembic upgrade head", "restart: \"no\"", "dağıtımda önce çalışır"], fill=WHITE)
    d.line([(mig.cx, mig.b), (mig.cx, int_y)], width=2)
    # ops profili
    boundary(d, 525, 418, 365, 214, "profil: ops", top=True)
    pro = _svc(d, 538, 450, 160, 84, "prometheus", "prometheus v3", ["prom_data, 15 g"], fill=BLUE)
    gra = _svc(d, 715, 450, 160, 84, "grafana", "grafana", ["giriş zorunlu"], fill=BLUE)
    lok = _svc(d, 538, 542, 160, 84, "loki", "loki 3.x", ["loki_data, 14 g"], fill=BLUE)
    allo = _svc(d, 715, 542, 160, 84, "alloy", "grafana/alloy", ["günlük + OTLP"], fill=BLUE)
    d.line([(gra.x + 30, edge_y), (gra.x + 30, gra.y)], width=2)
    d.line([(707, 632), (707, int_y)], width=2)
    d.line([(gra.r, 480), (900, 480), (900, egr_y)], width=2, color=BOUNDARY)
    services = [
        ("worker", "ghcr.io/…/worker@sha256", ["port yok", "sınır: 4 CPU, 6 GB", "sağlık: heartbeat < 60 s"]),
        ("postgres", "postgres:18", ["5432 yalnız internal", "birim: pg_data", "sağlık: pg_isready"]),
        ("garage", "dxflrs/garage:v2", ["S3 3900 yalnız internal", "birim: garage_meta, garage_data", "sağlık: :3903/health"]),
        ("backup", "pgBackRest + restic", ["supercronic zamanlayıcı", "birim: ledger (ro)", "egress: SFTP :23"]),
    ]
    for i, (name, image, items) in enumerate(services):
        x = 46 + i * 211
        b = _svc(d, x, 676, 196, 150, name, image, items)
        d.line([(b.cx, int_y), (b.cx, b.y)], width=2)
        if name == "backup":
            d.line([(b.cx, b.b), (b.cx, egr_y)], width=2, color=BOUNDARY)
    notes = ["worker: saatlik bakım döngüsü (temizlik + zaman aşımı süpürücüsü); ops profili ayrıca node- ve "
             "postgres-exporter içerir.",
             "api silme defterine (deletion-ledger.jsonl) ekler; backup aynı birimi salt okunur bağlar ve uzak depoya "
             "gönderir.",
             "Konteynerler root olmayan kullanıcıyla ve salt okunur kök dosya sistemiyle çalışır; birimler adlandırılmış "
             "Docker birimleridir."]
    for i, v in enumerate(notes):
        d.text(40, 884 + i * 22, v, FS, color=MUTED)
    box(d, 40, 950, 850, "Compose projesi: vocalscope-staging", "[staging.<alan-adı>]", None,
        ["aynı imaj özetleri; ağlar stg_edge, stg_internal, stg_egress; birimler stg_pg_data, stg_garage_data",
         "Caddy stg_edge ağına da bağlıdır ve staging.<alan-adı> isteklerini staging API'sine iletir",
         "ops profili yok; işçi sınırı 1 CPU, 2 GB; yalnız sentetik veri"],
        fill=FAINT, h=124, valign="top", dashed=True, size=16)
    d.write()


# ---------------------------------------------------------------------------
# A09 · Ortamlar ve yükseltme
# ---------------------------------------------------------------------------

def a09():
    d = Sheet("A09", "Ortamlar", "Ortamlar ve yükseltme yolu",
              "Kod yerelde devcontainer ve docker compose ile geliştirilir, her PR geçici CI ortamında sınanır. "
              "CI'nin bir kez derlediği değişmez imaj özeti main birleşince staging'e, v* etiketi ve elle onayla "
              "üretime terfi eder. Yapılandırma ortam dosyalarında, sırlar SOPS ve age ile şifreli tutulur.", 860)
    envs = [
        ("Yerel", ["[devcontainer,", "docker compose]"], ["tohum verisi (seed)", "Garage veya dosya sistemi adaptörü",
                                                     "Anthropic kapalı: LocalTemplate", "imaj yerelde derlenir"], BLUE),
        ("CI (geçici)", "[GitHub Actions]", ["services: postgres:18", "her PR için sıfırdan", "imaj bir kez derlenir",
                                             "sırlar: GitHub Secrets"], TEAL),
        ("Staging", "[aynı VPS, ayrı proje]", ["main birleşince otomatik", "yalnız sentetik veri", "staging.<alan-adı>",
                                               "Anthropic test anahtarı"], TEAL),
        ("Üretim", "[aynı VPS, ana proje]", ["v* etiketi + elle onay", "gerçek kullanıcı verisi", "<alan-adı>",
                                                 "geri alma: önceki özet"], GREEN),
    ]
    xs = [20 + i * 240 for i in range(4)]
    bs = []
    for x, (name, meta, items, fill) in zip(xs, envs):
        bs.append(box(d, x, 150, 180, name, meta, None, items, fill=fill, h=240, valign="top", size=18))
    labels = ["git push, PR →", "main'e birleşme →", "v* etiketi + onay →"]
    for a, b, lab in zip(bs, bs[1:], labels):
        arrow(d, [(a.r, 300), (b.x, 300)])
        d.text(_num((a.r + b.x) / 2), 132, lab, FS, anchor="middle", weight=700, color=MUTED)
    # imaj özeti bandı
    y = 430
    d.rect(260, y, 660, 92, BLUE, radius=10)
    d.text(278, y + 28, "Değişmez imaj özeti (GHCR)", 17, weight=700)
    d.text(278, y + 54, "ghcr.io/<kuruluş>/vocalscope-api@sha256:… ve vocalscope-worker@sha256:…", FS)
    d.text(278, y + 76, "Staging ve üretim yeniden derlemez; aynı özeti çeker.", FS)
    for b in bs[1:]:
        d.link([(b.cx, b.b), (b.cx, y)], end="ok", dashed=True)
    # yapılandırma bandı
    y = 570
    d.text(20, y, "Yapılandırma ve sırlar", 17, weight=700)
    cfg = [
        ("Ortam dosyası", "infra/env/<ortam>.env: gizli olmayan ayarlar (alan adı, sınırlar, özellik bayrakları)"),
        ("Şifreli sırlar", "infra/secrets/<ortam>.sops.yaml: SOPS + age; ortam başına ayrı age anahtarı"),
        ("Dağıtımda", "sops -d → tmpfs; docker compose --env-file; sır imaja ve günlüğe girmez"),
    ]
    for i, (name, desc) in enumerate(cfg):
        box(d, 20 + i * 305, y + 20, 290, name, None, desc, fill=AMBER if i == 1 else WHITE, h=120, size=16)
    note(d, 20, y + 170, 900, ["Aynı yapılandırma şeması her ortamda doğrulanır (pydantic-settings); eksik ya da "
                               "fazla anahtar uygulamayı başlatmaz. Üretim age anahtarı yalnız VPS'te ve iki ekip "
                               "üyesinin parola yöneticisinde tutulur."], title="Kural")
    d.write()


# ---------------------------------------------------------------------------
# A10 · Güvenlik katmanları
# ---------------------------------------------------------------------------

def a10():
    d = Sheet("A10", "Güvenlik", "Güvenlik katmanları",
              "Savunma altı katmanda kurulur: tedarik zinciri, kenar, uygulama, veri, ana makine ve dış dil modeli "
              "sınırı. Her katman kendi denetimini taşır; örneğin sahiplik her istekte ve her Range parçasında "
              "yeniden denetlenir, başkasına ait kaynak 404 ile yanıtlanır. Dış açıklama hizmetine yalnız izin "
              "listesindeki sayısal alanlar gider ve yanıt şemaya göre doğrulanır.", 840)
    layers = [
        ("Kenar", "Caddy 2.11", BLUE, [
            "TLS 1.3, HSTS (max-age 1 yıl)", "CSP: default-src 'self'", "Permissions-Policy: microphone=(self)",
            "hız sınırı: giriş ve kayıt uçları", "X-Content-Type-Options: nosniff", "istek gövdesi boyut sınırı"]),
        ("Uygulama", "FastAPI", TEAL, [
            "çerez __Host-vocalscope_session", "HttpOnly, Secure, SameSite=Lax", "durum değiştirende Origin denetimi",
            "Argon2id parola özeti", "sahiplik her istekte, her Range parçasında", "yabancı kaynak: 404, aynı gövde",
            "Cache-Control: no-store", "oturum: 7 g boşta, 30 g mutlak"]),
        ("Veri", "PostgreSQL, Garage", AMBER, [
            "özel bucket'lar; genel URL yok", "ses yalnız API üzerinden akar", "DB rolleri: api, worker, migrate",
            "en az yetki; migrate yalnız DDL", "yedek istemcide şifreli (AES-256)", "repo anahtarı yedekten ayrı saklanır"]),
        ("Ana makine", "Ubuntu 26.04", WHITE, [
            "UFW: 22, 80, 443", "SSH yalnız anahtar; parola kapalı", "fail2ban (sshd)", "unattended-upgrades",
            "konteynerler root olmayan kullanıcıyla", "salt okunur kök dosya sistemi"]),
        ("Tedarik zinciri", "GitHub", WHITE, [
            "Actions tam commit SHA ile sabit", "Dependabot güncellemeleri", "Trivy imaj ve dosya taraması",
            "pip-audit, pnpm audit", "GHCR imajı cosign imzalı, özetle", "CODEOWNERS + zorunlu inceleme"]),
        ("Dış dil modeli", "Anthropic API", RED, [
            "izin listesi: yalnız sayısal ölçüm", "ses, kimlik, serbest metin gitmez", "json_schema çıktı doğrulaması",
            "4 s süre sınırı → LocalTemplate", "anahtar yalnız sunucuda", "kapalıyken dış istek sayısı 0"]),
    ]
    y = 100
    for name, tech, fill, items in layers:
        rows = (len(items) + 1) // 2
        h = 26 + rows * 24
        d.rect(20, y, 900, h, fill if fill != WHITE else FAINT, radius=10)
        d.text(36, y + 30, name, 17, weight=700)
        d.text(36, y + 52, f"[{tech}]", FS, color=MUTED)
        for i, item in enumerate(items):
            col, row_ = i % 2, i // 2
            d.text(220 + col * 350, y + 30 + row_ * 24, "• " + item, FS)
        y += h + 14
    d.text(20, y + 16, "Okuma: üst katman alttakinin yerine geçmez; bir katman aşılsa da sonraki katman kaydı korur.",
           FS, color=MUTED)
    d.write()

# ---------------------------------------------------------------------------
# A11 · Gözlemlenebilirlik
# ---------------------------------------------------------------------------

def a11():
    d = Sheet("A11", "İzleme", "Gözlemlenebilirlik: ölçüm, günlük ve uyarı",
              "API ve işçi structlog ile JSON günlük yazar ve OpenTelemetry ölçümlerini /metrics ucunda verir. Alloy "
              "konteyner günlüklerini Loki'ye taşır, Prometheus ölçümleri 15 saniyede bir kazır, Grafana panoları ve "
              "uyarı kurallarını çalıştırır. VPS dışındaki Uptime Kuma alan adını ve sertifikayı bağımsız denetler; "
              "günlüklerde ses, serbest metin ve açık kimlik bulunmaz.", 1040)
    d.text(20, 112, "Kaynaklar", 16, weight=700)
    src = [
        ("api", "[FastAPI]", "structlog JSON, /metrics"),
        ("worker", "[Python 3.14]", "structlog JSON, :9100"),
        ("caddy", "[Caddy 2.11]", "erişim günlüğü, :2019"),
        ("garage", "[Garage 2.x]", "/metrics :3903"),
        ("exporter'lar", "[ops profili]", "node, postgres"),
    ]
    bs, y = [], 126
    for name, meta, desc in src:
        b = box(d, 20, y, 220, name, meta, desc, fill=TEAL, h=80, size=16, pad=8)
        bs.append(b)
        y = b.b + 8
    bus = 262
    d.line([(bs[0].r, bs[0].cy), (bus, bs[0].cy), (bus, bs[-1].cy), (bs[-1].r, bs[-1].cy)], width=2)
    for b in bs[1:-1]:
        d.line([(b.r, b.cy), (bus, b.cy)], width=2)
    alloy = box(d, 330, 126, 220, "Alloy", "[grafana/alloy]", "Docker günlüklerini okur, etiketler, maskeler",
                fill=BLUE, h=104)
    loki = box(d, 330, 270, 220, "Loki 3.x", "[loki_data, 14 g]", "günlük deposu", fill=BLUE, shape="db", h=110)
    prom = box(d, 330, 420, 220, "Prometheus 3", "[prom_data, 15 g]", "15 s kazıma; kayıt kuralları",
               fill=BLUE, shape="db", h=120)
    arrow(d, [(bus, 160), (alloy.x, 160)], "stdout", at=(296, 152))
    arrow(d, [(alloy.cx, alloy.b), (alloy.cx, loki.y)], "push", at=(alloy.cx + 8, 255), anchor="start")
    arrow(d, [(prom.x, 480), (bus, 480)], "kazır", at=(296, 472))
    gra = box(d, 640, 126, 280, "Grafana", "[ops.<alan-adı>, giriş zorunlu]", None,
              ["pano: servis (hız, hata, süre)", "pano: kuyruk ve işçi", "pano: ana makine ve yedek",
               "uyarı kuralları (aşağıda)"], fill=BLUE, h=170)
    arrow(d, [(gra.x, 220), (605, 220), (605, 325), (loki.r, 325)], "LogQL", at=(577, 317))
    arrow(d, [(gra.x, 270), (620, 270), (620, 480), (prom.r, 480)], "PromQL", at=(585, 472))
    hook = box(d, 700, 340, 220, "Ekip bildirimi", "[web kancası]", "sohbet kanalı; e-posta yok", fill=WHITE, h=96)
    arrow(d, [(gra.cx + 60, gra.b), (gra.cx + 60, hook.y)], "uyarı", at=(gra.cx + 68, 322), anchor="start")
    kuma = box(d, 700, 470, 220, "Uptime Kuma 2", "[VPS dışında]", "HTTPS + sertifika, 60 s",
               fill=AMBER, shape="ext", h=96)
    arrow(d, [(kuma.cx, kuma.y), (kuma.cx, hook.b)], None)
    # ölçümler ve uyarılar
    top = 600
    d.line([(20, top - 16), (920, top - 16)], color="#cfdae7", width=1)
    box(d, 20, top, 440, "Temel ölçümler", None, None,
        ["http_request_duration_seconds (p95, yol şablonuyla)", "analysis_queue_depth, en eski bekleyen iş yaşı",
         "lease_takeovers_total, publish_discards_total", "explanation_fallback_total (LocalTemplate)",
         "backup_last_success_timestamp_seconds", "node_filesystem_avail_bytes"], fill=WHITE, h=196, valign="top")
    box(d, 480, top, 440, "Uyarı kuralları", None, None,
        ["kuyruk derinliği > 20, 10 dk", "5xx oranı > %2, 5 dk", "disk doluluğu > %80",
         "son başarılı yedek > 26 saat", "sertifika bitimine < 14 gün (Uptime Kuma)", "kira devralma artışı, 15 dk"],
        fill=WHITE, h=196, valign="top")
    note(d, 20, top + 218, 440, ["Günlükte ses, serbest metin, e-posta ve açık kimlik yok; kimlikler kısaltılmış "
                                 "özetle maskelenir. İz deposu yok; trace_id ve request_id günlükte ilişkilendirir. "
                                 "Tarayıcı gecikmesi üretimde toplanmaz, KAB-03 düzeneğinde ölçülür."],
         title="Gizlilik")
    box(d, 480, top + 218, 440, "Runbook'lar (docs/runbooks)", None, None,
        ["kuyruk birikti", "yedek eski veya başarısız", "disk doluyor", "sertifika yenilenmedi",
         "Anthropic kesintisi", "geri yükleme"], fill=FAINT, h=196, valign="top")
    d.write()


# ---------------------------------------------------------------------------
# A12 · Monorepo yapısı
# ---------------------------------------------------------------------------

def _tree(d, x, y, entries, *, step=24, indent=24, name_w=None):
    """Klasör ağacı. ``entries``: [(derinlik, ad, açıklama)]. Son y'yi döndürür."""
    rows = []
    for i, (depth, name, desc) in enumerate(entries):
        yy = y + i * step
        rows.append((depth, yy))
        ix = x + depth * indent
        folder = name.endswith("/")
        if folder:
            d.polygon([(ix, yy - 11), (ix + 6, yy - 11), (ix + 8, yy - 8), (ix + 16, yy - 8), (ix + 16, yy + 2),
                       (ix, yy + 2)], AMBER if depth == 0 else BLUE)
        else:
            d.polygon([(ix + 2, yy - 12), (ix + 10, yy - 12), (ix + 14, yy - 8), (ix + 14, yy + 2), (ix + 2, yy + 2)],
                      WHITE)
        d.text(ix + 22, yy, name, FS, weight=700 if depth == 0 else 400)
        if desc:
            nx = ix + 22 + text_width(name, FS, 700 if depth == 0 else 400) + 10
            d.text(_num(nx), yy, desc, FS, color=MUTED)
    # bağlantı çizgileri: her çocuk satırı için üst klasörden yatay çentik
    for i, (depth, yy) in enumerate(rows):
        if depth == 0:
            continue
        j = i - 1
        while j >= 0 and rows[j][0] >= depth:
            j -= 1
        px = x + (depth - 1) * indent + 8
        d.line([(px, rows[j][1] + 4), (px, yy - 4), (px + 10, yy - 4)], width=1.1, color="#9aaabb")
    return y + len(entries) * step


def a12():
    d = Sheet("A12", "Depo", "Monorepo yapısı",
              "Tek depo web uygulamasını, API'yi, işçiyi, paylaşılan alan paketini, sözleşmeleri, altyapıyı, "
              "değerlendirme düzeneğini ve raporları birlikte sürümler. Sözleşmeler contracts/ altında tek "
              "kaynaktır; web istemcisi tiplerini, API ise şema denetimini buradan alır.", 840)
    left = [
        (0, "apps/web/", "React 19.3 + Vite 8"),
        (1, "src/routes/", "sayfalar (React Router 8)"),
        (1, "src/audio/", "CaptureWorklet, PitchWorker"),
        (1, "src/api/", "ApiClient, schema.d.ts"),
        (1, "tests/", "vitest, Playwright"),
        (0, "services/api/", "FastAPI, Python 3.14"),
        (1, "app/http/", "yönlendiriciler, ara katman"),
        (1, "app/application/", "use case servisleri"),
        (1, "app/adapters/", "Postgres, S3, Anthropic"),
        (1, "migrations/", "Alembic"),
        (1, "tests/", "pytest"),
        (0, "services/worker/", "vocalscope-worker"),
        (1, "pipeline/", "iş kapma, yayın"),
        (1, "measurement/", "pYIN, RMVPE, VAD"),
        (1, "alignment/", "ton, ankraj eşleme"),
        (1, "tests/", "pytest"),
        (0, "packages/domain-py/", "api ve worker için ortak"),
        (1, "domain/", "varlıklar, kurallar"),
        (1, "ports/", "AttemptRepository, JobQueue …"),
    ]
    right = [
        (0, "contracts/", "tek kaynak"),
        (1, "openapi.yaml", "/api/v1"),
        (1, "veri-modeli.sql", "18 tablo"),
        (0, "infra/", "dağıtım"),
        (1, "compose/", "prod, staging, ops"),
        (1, "caddy/", "Caddyfile"),
        (1, "backup/", "pgBackRest, restic"),
        (1, "ops/", "Prometheus, Grafana, Loki"),
        (1, "env/, secrets/", "SOPS + age"),
        (0, "eval/", "değerlendirme"),
        (1, "sets/", "etiketli set manifestleri"),
        (1, "harness/", "çalıştırıcı, ölçütler"),
        (1, "reports/", "sürüm raporları"),
        (0, "docs/", "raporlar, runbooks"),
        (0, ".github/", ""),
        (1, "workflows/", "pr, main, release"),
        (1, "CODEOWNERS", "zorunlu inceleme"),
        (0, "tools/", "şekil ve rapor üreticileri"),
    ]
    d.rect(20, 100, 440, 500, FAINT, radius=10, width=1.2)
    d.rect(480, 100, 440, 500, FAINT, radius=10, width=1.2)
    end = _tree(d, 36, 130, left)
    _tree(d, 496, 130, right)
    box(d, 20, 630, 440, "Kural: bağımlılık yönü", None, None,
        ["apps/web → contracts (üretilmiş tipler)", "services/api → packages/domain-py, contracts",
         "services/worker → packages/domain-py", "domain-py hiçbir çerçeveyi içe aktarmaz (import-linter)"],
        fill=WHITE, h=150, valign="top")
    box(d, 480, 630, 440, "Araçlar", None, None,
        ["pnpm 12 çalışma alanı (apps/*)", "uv çalışma alanı (services/*, packages/*)", "Node 26 LTS, Python 3.14",
         "tek kök: Makefile ve .devcontainer/"], fill=WHITE, h=150, valign="top")
    d.text(20, 816, "Klasör adları İngilizce koddur; açıklamalar Türkçedir. Raporlar docs/ altında, şekil "
           "kaynakları tools/ altında kalır.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A13 · Dal ve sürüm akışı
# ---------------------------------------------------------------------------

def a13():
    d = Sheet("A13", "Sürüm akışı", "Dal ve sürüm akışı (trunk tabanlı)",
              "main korumalı tek gövdedir; kısa ömürlü özellik dalları PR, diğer üyenin onayı ve yeşil CI ile "
              "squash birleştirilir ve her birleşme staging'e gider. vMAJOR.MINOR.PATCH etiketi elle onaydan sonra "
              "üretime çıkar; acil düzeltme etiketten açılan dalda yapılır ve main'e geri taşınır.", 760)
    mainy, f1, f2, hy = 330, 170, 240, 470
    d.line([(60, mainy), (900, mainy)], color=INK, width=4)
    d.text(20, mainy + 5, "main", 16, weight=700)
    commits = [100, 230, 380, 520, 640, 800]
    for x in commits:
        d.ellipse(x, mainy, 9, 9, BLUE)
    # özellik dalı 1
    d.line([(100, mainy), (130, f1), (330, f1), (380, mainy)], color=LINE, width=2.4)
    for x in (170, 230, 290):
        d.ellipse(x, f1, 7, 7, WHITE)
    d.label(230, f1 - 16, "feat/IS-02-live-trace", FS, weight=700)
    d.ellipse(380, mainy, 11, 11, TEAL)
    # özellik dalı 2
    d.line([(380, mainy), (410, f2), (470, f2), (520, mainy)], color=LINE, width=2.4)
    for x in (430, 470):
        d.ellipse(x, f2, 7, 7, WHITE)
    d.label(460, f2 - 16, "fix/IS-02-gap-reason", FS, weight=700)
    d.ellipse(520, mainy, 11, 11, TEAL)
    # etiketler
    for x, tag in ((520, "v0.3.0"), (800, "v0.4.0")):
        d.polygon([(x - 34, mainy + 22), (x + 34, mainy + 22), (x + 34, mainy + 46), (x - 34, mainy + 46)], AMBER)
        d.text(x, mainy + 40, tag, FS, anchor="middle", weight=700)
    # acil düzeltme
    d.line([(520, mainy + 46), (520, hy), (680, hy)], color=BOUNDARY, width=2.4)
    d.ellipse(600, hy, 7, 7, RED)
    d.ellipse(680, hy, 9, 9, RED)
    d.label(600, hy + 26, "hotfix/v0.3.1", FS, weight=700, color=BOUNDARY)
    d.polygon([(646, hy - 40), (714, hy - 40), (714, hy - 16), (646, hy - 16)], AMBER)
    d.text(680, hy - 22, "v0.3.1", FS, anchor="middle", weight=700)
    d.link([(680, hy - 40), (680, hy - 60), (640, hy - 60), (640, mainy + 10)], end="ok", dashed=True, color=BOUNDARY)
    d.label(700, hy - 64, "cherry-pick → main", FS, anchor="start", color=BOUNDARY)
    # açıklama okları
    d.label(352, mainy - 22, "squash", FS, anchor="end", color=MUTED)
    note(d, 560, 110, 360, ["PR: diğer üyenin onayı + bütün CI denetimleri yeşil.",
                            "Squash başlığı Conventional Commit: feat(IS-02): canlı iz boşluk nedeni"],
         title="Birleştirme koşulu")
    # alt bant: olaylar
    y = 560
    d.line([(20, y - 16), (920, y - 16)], color="#cfdae7", width=1)
    events = [
        ("Her birleşme", "main imajı GHCR'ye, staging'e otomatik", TEAL),
        ("v* etiketi", "elle onay → üretim; aynı imaj özeti", GREEN),
        ("Sürüm notu", "commit başlıklarından git-cliff ile", WHITE),
        ("Acil düzeltme", "etiketten dal, PATCH artar, main'e taşınır", RED),
    ]
    for i, (name, desc, fill) in enumerate(events):
        box(d, 20 + i * 228, y, 212, name, None, desc, fill=fill, h=96, size=16)
    d.text(20, y + 136, "Dallar en çok iki gün yaşar; uzun iş özellik bayrağı arkasında main'e parça parça girer.",
           FS, color=MUTED)
    d.text(20, y + 158, "main'e doğrudan itme, zorla itme ve imzasız etiket kapalıdır.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A14 · CI/CD hattı
# ---------------------------------------------------------------------------

def a14():
    d = Sheet("A14", "CI/CD", "CI/CD hattı ve kalite kapıları",
              "Her PR'de lint, birim, sözleşme, göç, uçtan uca, güvenlik ve imaj derleme işleri paralel çalışır ve "
              "hepsi zorunlu durum denetimidir. main'e birleşme imajı GHCR'ye özetle iter, staging'e SSH ile dağıtır "
              "ve duman testi koşar. v* etiketi elle onaydan sonra aynı özeti üretime çıkarır; sağlık denetimi "
              "başarısızsa önceki özete otomatik döner.", 900)
    cols = [(20, "PR açıldığında", BLUE), (330, "main'e birleşmede", TEAL), (640, "v* etiketinde", GREEN)]
    for x, title, fill in cols:
        d.rect(x, 96, 280, 40, fill, radius=8)
        d.text(x + 140, 122, title, 17, anchor="middle", weight=700)
    pr = [
        ("lint", "ruff, mypy, eslint, tsc"),
        ("birim", "pytest, vitest"),
        ("sözleşme", "Spectral, oasdiff, Schemathesis"),
        ("göç", "alembic upgrade/downgrade, postgres:18"),
        ("uçtan uca", "Playwright + axe; Chromium, WebKit"),
        ("güvenlik", "Trivy fs, pip-audit, pnpm audit"),
        ("imaj derleme", "api, worker; itme yok"),
    ]
    y = 160
    for name, tools in pr:
        box(d, 40, y, 260, name, None, tools, fill=WHITE, h=70, size=16)
        y += 84
    d.line([(30, 160), (30, y - 14)], width=2)
    d.text(36, y + 12, "paralel; hepsi zorunlu", FS, color=MUTED)
    gate = box(d, 20, y + 30, 280, "Kapı: birleştirme", None, "7 denetim yeşil + diğer üyenin onayı", fill=AMBER, h=84)
    main = [
        ("imajı it", ["GHCR, cosign imzası;", "özet kaydedilir"]),
        ("staging dağıtımı", ["SSH: docker compose pull;", "up -d --wait"]),
        ("duman testi", "Playwright @smoke, staging.<alan-adı>"),
    ]
    y2 = 160
    prev = None
    for name, tools in main:
        b = box(d, 350, y2, 260, name, None, tools, fill=WHITE, h=84, size=16)
        if prev:
            arrow(d, [(prev.cx, prev.b), (b.cx, b.y)])
        prev = b
        y2 += 116
    box(d, 330, y2 + 10, 280, "Kapı: staging yeşil", None, "duman testi geçmezse etiket açılmaz", fill=AMBER, h=84)
    arrow(d, [(prev.cx, prev.b), (prev.cx, y2 + 10)])
    tag = [
        ("elle onay", "GitHub Environment production; onaylayan diğer üye"),
        ("göç", "migrate işi; genişlet-daralt uyumlu şema"),
        ("üretim dağıtımı", ["aynı özet;", "up -d --wait"]),
        ("sağlık denetimi", "/healthz ve duman testi, 5 dk"),
    ]
    y3 = 160
    prev = None
    for name, tools in tag:
        b = box(d, 660, y3, 260, name, None, tools, fill=WHITE, h=84, size=16)
        if prev:
            arrow(d, [(prev.cx, prev.b), (b.cx, b.y)])
        prev = b
        y3 += 116
    d.decision(790, y3 + 6)
    arrow(d, [(prev.cx, prev.b), (prev.cx, y3 - 7)])
    ok = box(d, 660, y3 + 60, 120, "sürüm notu", None, None, fill=GREEN, h=56, size=16)
    rb = box(d, 800, y3 + 60, 120, "geri dönüş", None, None, fill=RED, h=56, size=16)
    arrow(d, [(771, y3 + 6), (720, y3 + 6), (720, ok.y)], "[yeşil]", at=(712, y3 + 40), anchor="end")
    arrow(d, [(809, y3 + 6), (860, y3 + 6), (860, rb.y)], "[hata]", at=(868, y3 + 40), anchor="start")
    note(d, 640, y3 + 140, 280, ["Geri dönüş önceki imaj özetini yeniden başlatır; şema genişlet-daralt kuralıyla "
                                 "eski sürüme uyumlu kalır."], title="Otomatik geri dönüş")
    d.line([(315, 146), (315, 880)], color="#cfdae7", width=1)
    d.line([(625, 146), (625, 880)], color="#cfdae7", width=1)
    arrow(d, [(300, 116), (330, 116)])
    arrow(d, [(610, 116), (640, 116)])
    note(d, 330, y2 + 130, 280, ["Bütün aksiyonlar tam commit SHA'sıyla sabittir; güncellemeleri Dependabot açar. "
                                 "Sırlar GitHub Environments'ta, ortam başına ayrıdır."], title="Tedarik zinciri")
    d.write()


# ---------------------------------------------------------------------------
# A15 · Test piramidi ve kabul eşlemesi
# ---------------------------------------------------------------------------

def a15():
    d = Sheet("A15", "Test", "Test piramidi ve kabul eşlemesi",
              "Testler hızlı ve çok sayıdaki birim testlerinden insan gözlemine uzanan sekiz düzeyde kurulur. Her "
              "düzey kendi araçlarıyla çalışır ve KAB-01'den KAB-26'ya kadar her kabul ölçütü en az bir düzeye "
              "bağlanır; örneğin canlı gecikme KAB-03 başarım düzeneğinde, ses ölçüm doğruluğu KAB-11, 12 ve 13 "
              "işçi bileşen değerlendirmesinde sınanır.", 1000)
    levels = [
        ("Elle / insan", "cihaz matrisi, 6 + 6 katılımcı, açıklama okuması, teslim kayıtları",
         "KAB-07, 22, 23, 26", WHITE),
        ("İşletim", "geri yükleme tatbikatı, şema karşılaştırması, alan adı duman testi", "KAB-17, 24, 25", WHITE),
        ("Başarım", "canlı gecikme düzeneği (ekran yakalama), oynatma kayması ölçümü", "KAB-03, 06", AMBER),
        ("Uçtan uca UI", "Playwright + axe-core; Chromium, WebKit", "KAB-01, 02, 06, 08, 10, 21", AMBER),
        ("İşçi bileşeni", "eval düzeneği, mir_eval, etiketli kapalı setler", "KAB-04, 05, 11, 12, 13", TEAL),
        ("Sözleşme", "Spectral, oasdiff, Schemathesis", "KAB-16", TEAL),
        ("Bütünleşme", "pytest + gerçek PostgreSQL 18; kuyruk kirası, Idempotency-Key, sahte Anthropic",
         "KAB-02, 09, 14, 15, 18, 19, 20", BLUE),
        ("Birim", "pytest + Hypothesis, vitest; aralık [startMs, endMs), sent, eğilim kuralları",
         "kuralları besler", BLUE),
    ]
    y, rh, cx = 110, 106, 192
    d.text(20, 102, "az, yavaş, pahalı ↑", FS, color=MUTED)
    for i, (name, tools, kab, fill) in enumerate(levels):
        w = 150 + i * 26
        d.polygon([(cx - w / 2, y + rh - 10), (cx - w / 2 + 12, y), (cx + w / 2 - 12, y), (cx + w / 2, y + rh - 10)],
                  fill)
        d.text(cx, y + rh / 2 + 2, name, 16, anchor="middle", weight=700)
        bx = box(d, 390, y, 530, None, None, None, None, fill=WHITE, h=rh - 10)
        d.text(406, y + 30, kab, 16, weight=700)
        for j, v in enumerate(wrap(tools, 500, FS)):
            d.text(406, y + 54 + j * STEP, v, FS)
        d.line([(_num(cx + w / 2 + 6), y + rh / 2 - 5), (390, y + rh / 2 - 5)], color="#9aaabb", width=1.2,
               dashed=True)
        y += rh
    d.text(20, y + 16, "çok, hızlı, ucuz ↓", FS, color=MUTED)
    d.text(390, y + 16, "Her KAB en az bir düzeyde; ayrıntılı eşleme iş planındaki KAB tablosundadır.", FS,
           color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A16 · Uygulama takvimi
# ---------------------------------------------------------------------------

def a16():
    d = Sheet("A16", "Takvim", "Uygulama takvimi: U0–U30",
              "Üç ders raporunun teslim kaydı (IS-00, KAB-26) ön koşuldur; U0'da yürüyen iskelet alan adında çalışır. "
              "IS-01'den IS-04'e işler sırayla ilerler, IS-05 ve IS-06 IS-04'ten sonra paralel yürür, IS-07 U29'da "
              "ve IS-08 U30'da biter. Oklar iş planındaki bağımlılıkları gösterir.", 910)
    x0, ppd, top = 330, 18.4, 120
    xu = lambda u: _num(x0 + u * ppd)
    rows = [
        ("IS-00", "üç rapor teslim kaydı", "Rapor · KAB-26", None, None),
        ("U0", "yürüyen iskelet alan adında", "Yayın", 0, 0),
        ("IS-01", "kayıt, izin, sahiplik", "Uygulama · ← IS-00", 1, 4),
        ("IS-02", "canlı iz, konuşma ölçümü", "Ses ölçümü · ← IS-01", 5, 9),
        ("IS-03", "referans ve eşleme", "Ses ölçümü · ← IS-01, 02", 10, 14),
        ("IS-04", "kesit, açıklama, sürümler", "Analiz · ← IS-02, 03", 15, 19),
        ("IS-06", "dış istek sınırı, kesinti", "Analiz · ← IS-04", 20, 23),
        ("IS-05", "karşılaştırma, geçmiş, silme", "Veri · ← IS-01, 04", 20, 24),
        ("IS-07", "erişilebilirlik, insan testi", "Doğrulama · ← IS-05, 06", 25, 29),
        ("IS-08", "şema ve canlı yayın", "Yayın · ← IS-05, 06, 07", 30, 30),
    ]
    rh = 58
    # eksen
    for u in range(0, 31):
        x = xu(u)
        major = u % 5 == 0
        d.line([(x, top - 4), (x, top + rh * len(rows))], color="#dde6f0" if not major else "#b9c7d8", width=1)
        if major:
            d.text(_num(x + ppd / 2), top - 12, f"U{u}", FS, anchor="middle", weight=700)
    d.text(_num(x0 - 34), top - 12, "önce", FS, anchor="middle", color=MUTED)
    fills = {"Uygulama": BLUE, "Ses ölçümü": TEAL, "Analiz": AMBER, "Veri": GREEN, "Doğrulama": WHITE,
             "Yayın": BLUE, "Rapor": WHITE}
    ends = {}
    for i, (code, name, owner, s, e) in enumerate(rows):
        y = top + i * rh
        if i % 2 == 0:
            d.rect(20, y, 900, rh, FAINT, stroke="none")
        d.text(28, y + 24, f"{code} · {name}", FS, weight=700)
        d.text(28, y + 45, owner, FS, color=MUTED)
        cy = y + rh / 2
        if s is None:
            mx = x0 - 34
            d.polygon([(mx, cy - 11), (mx + 11, cy), (mx, cy + 11), (mx - 11, cy)], INK)
            ends[code] = (mx, cy + 11)
        elif code == "U0":
            mx = xu(0) + ppd / 2
            d.polygon([(mx, cy - 11), (mx + 11, cy), (mx, cy + 11), (mx - 11, cy)], AMBER)
            ends[code] = (mx, cy + 11)
            ends[code + "_in"] = (mx - 11, cy)
        else:
            role = owner.split(" · ")[0]
            d.rect(xu(s), _num(cy - 13), _num((e - s + 1) * ppd), 26, fills[role], radius=5)
            ends[code] = (xu(e + 1), cy)
            if e - s >= 2:
                d.text(_num(xu(s) + (e - s + 1) * ppd / 2), _num(cy + 5), f"U{s}–U{e}", FS, anchor="middle")
            else:
                d.text(_num(xu(s) - 10), _num(cy + 5), f"U{e}", FS, anchor="end")
        ends[code + "_start"] = (xu(s) if s else None, cy)
    (ax, ay), (bx, by) = ends["IS-00"], ends["U0_in"]
    d.link([(ax, ay), (ax, by), (bx, by)], end="ok", color=INK, width=1.3)
    (ax, ay), (bx, by) = ends["U0"], ends["IS-01_start"]
    d.link([(ax, ay), (ax, by), (bx, by)], end="ok", color=INK, width=1.3)
    deps = [("IS-01", "IS-02"), ("IS-02", "IS-03"), ("IS-03", "IS-04"), ("IS-04", "IS-06"),
            ("IS-04", "IS-05"), ("IS-05", "IS-07"), ("IS-06", "IS-07"), ("IS-07", "IS-08")]
    for a, b in deps:
        (ax, ay), (bx, by) = ends[a], ends[b + "_start"]
        d.link([(ax - 5, ay + 13), (ax - 5, by - 13)] if abs(ax - bx) < 1 else
               [(ax - 5, ay + 13), (ax - 5, ay + 22), (bx + 6, ay + 22), (bx + 6, by - 13)],
               end="ok", color=INK, width=1.3)
    # kilometre taşları
    y5 = top + 7 * rh + rh / 2
    d.label(_num(xu(20) - 12), _num(y5 + 5), "U24 geri yükleme", FS, anchor="end", color=BOUNDARY)
    yb = top + len(rows) * rh + 34
    d.text(20, yb, "Not: KAB-17'nin yedek temizleme kaydı en eski yedek ≤ 28 günde (sınır 30 gün) oluşur; kabul o güne kadar açık.",
           FS, color=MUTED)
    d.text(20, yb + 22, "IS-05 ve IS-06 ortak ölçüm zinciri hazır olduğunda paralel yürür. Roller iki ekip üyesine "
           "iş planındaki gibi dağıtılır.", FS, color=MUTED)
    legend(d, 20, yb + 46, [(BLUE, "Uygulama / yayın"), (TEAL, "Ses ölçümü"), (AMBER, "Analiz")], title="Rol")
    legend(d, 260, yb + 46, [(GREEN, "Veri"), (WHITE, "Doğrulama"), (INK, "Ön koşul (teslim)")], title="Rol")
    d.write()


FIGURES = {f"A{i:02d}": globals()[f"a{i:02d}"] for i in range(1, 17)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="VocalScope mimari SVG şekillerini üretir.")
    parser.add_argument("--only", help="virgülle ayrılmış şekil kodları, ör. A03,A08")
    parser.add_argument("--out", help="çıktı klasörü (varsayılan docs/mimari/sekiller)")
    parser.add_argument("--strict", action="store_true", help="lint uyarısında sıfırdan farklı çıkış")
    args = parser.parse_args(argv)
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except (AttributeError, ValueError):
        pass
    codes = sorted(FIGURES)
    if args.only:
        wanted = [c.strip() for c in args.only.split(",") if c.strip()]
        unknown = [c for c in wanted if c not in FIGURES]
        if unknown:
            parser.error(f"bilinmeyen şekil kodu: {', '.join(unknown)} (bilinen: {', '.join(codes)})")
        codes = [c for c in codes if c in wanted]
    core.set_target(args.out or OUT)
    core.set_strict(args.strict)
    core.reset_lint()
    for code in codes:
        FIGURES[code]()
    for code, w, h, px, pt in REPORT:
        print(f"{code}: viewBox {w}×{h}, en küçük yazı {px} px → {pt:.2f} pt")
    count = core.lint_warning_count()
    if count:
        print(f"{len(codes)} şekil üretildi, {count} lint uyarısı.", file=sys.stderr)
        if args.strict:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
