"""Davranış şekilleri.

- 01 kullanım durumu
- 02 etkinlik (kayıttan kesiti dinlemeye), 02b etkinlik (analiz işçisinin boru hattı)
- 03 durum makinesi (analiz sürümü), 03b (referans sürümünün hazırlanması),
  03c (tarayıcıda kayıt ve kaydetme), 03d (silme yaşam döngüsü)

Basılı punto kuralı: dikey levhalar en çok 960 px geniştir ve en küçük yazı 15 px'tir.
Yatay levhalar en çok 1240 × 700 px'tir ve en küçük yazı 14 px'tir.
"""

from math import sqrt

from .core import (Diagram, WHITE, BLUE, TEAL, AMBER, RED, INK, MUTED,
                   actor, text_width, line_step, _num)


# ---------------------------------------------------------------------------
# Yerel yardımcılar
# ---------------------------------------------------------------------------

ZONE = "#f6f9fd"


def _labels(d, x, y, lines, size=15, *, anchor="middle", step=None, italic=False, color=INK):
    """Çok satırlı haleli etiket; ilk satırın taban çizgisi ``y``."""
    step = step or line_step(size)
    for i, v in enumerate(lines):
        d.label(_num(x), _num(y + i * step), v, size, anchor=anchor, italic=italic, color=color)


class _Ell:
    """Kullanım durumu elipsi: merkez, yarıçaplar ve kenar noktası."""

    def __init__(self, cx, cy, rx, ry):
        self.cx, self.cy, self.rx, self.ry = cx, cy, rx, ry

    @property
    def left(self):
        return (_num(self.cx - self.rx), self.cy)

    @property
    def right(self):
        return (_num(self.cx + self.rx), self.cy)

    @property
    def top(self):
        return (self.cx, _num(self.cy - self.ry))

    @property
    def bottom(self):
        return (self.cx, _num(self.cy + self.ry))

    def toward(self, x, y):
        """Merkezden (x, y) yönüne giden ışının elips kenarını kestiği nokta."""
        dx, dy = x - self.cx, y - self.cy
        k = 1 / sqrt((dx / self.rx) ** 2 + (dy / self.ry) ** 2)
        return (_num(self.cx + dx * k), _num(self.cy + dy * k))


def _uc_size(name, tag=None, size=16, tag_size=15, pad=30):
    names = [name] if isinstance(name, str) else list(name)
    w = max([text_width(n, size, 700) for n in names] + [text_width(tag or "", tag_size)])
    rx = int(round(w / 2 + pad))
    ry = 18 + 10 * len(names) + (9 if tag else 0)
    return rx, ry


def _uc(d, x, cy, name, tag=None, *, fill=BLUE, size=16, tag_size=15, rx=None, align="left"):
    """Kullanım durumu elipsi. ``align="left"`` ise ``x`` sol uçtur, değilse merkez."""
    names = [name] if isinstance(name, str) else list(name)
    arx, ry = _uc_size(names, tag, size, tag_size)
    rx = rx or arx
    cx = x + rx if align == "left" else x
    d.ellipse(cx, cy, rx, ry, fill)
    lines = [(n, size, 700, INK) for n in names] + ([(tag, tag_size, 400, MUTED)] if tag else [])
    step = 20
    y0 = cy + 6 - step * (len(lines) - 1) / 2
    for i, (v, s, w, c) in enumerate(lines):
        d.text(_num(cx), _num(y0 + i * step), v, s, anchor="middle", weight=w, color=c)
    return _Ell(cx, cy, rx, ry)


def _uc_ext(d, x, cy, name, tag, points, *, fill=TEAL, rx=150, ry=58):
    """Uzatma noktası bölmeli kullanım durumu elipsi (UML 2.5.1, 18.1.4)."""
    cx = x + rx
    d.ellipse(cx, cy, rx, ry, fill)
    d.text(cx, cy - 22, name, 16, anchor="middle", weight=700)
    d.text(cx, cy - 3, tag, 15, anchor="middle", color=MUTED)
    half = rx * sqrt(1 - (6 / ry) ** 2)
    d.line([(_num(cx - half), cy + 6), (_num(cx + half), cy + 6)], width=1.2)
    d.text(cx, cy + 25, "extension points", 15, anchor="middle", color=MUTED)
    d.text(cx, cy + 44, points, 15, anchor="middle")
    return _Ell(cx, cy, rx, ry)


def _zone(d, x, y, w, h, label, right=False):
    d.rect(x, y, w, h, ZONE, radius=12, stroke="#8aa0b8", width=1.4, dashed=True)
    if right:
        d.text(x + w - 14, y + 22, label, 15, weight=700, color=MUTED, anchor="end")
    else:
        d.text(x + 14, y + 22, label, 15, weight=700, color=MUTED)


def _assoc(d, p, q):
    d.line([p, q])


# ---------------------------------------------------------------------------
# 01 · Kullanım durumu
# ---------------------------------------------------------------------------

def use_case():
    d = Diagram("01", "Use case", "Who does what on which device?",
                "A visitor creates an account and signs in. The recording owner picks a reference, records "
                "and saves the attempt on the desktop; on desktop and phone they use history, analysis, clip, "
                "A/B comparison, progress summary and deletion. The reference clip is added to Listen to clip "
                "with «extend» on a valid alignment, and the factual explanation on a valid measurement. The "
                "external explanation service takes part only in Generate explanation, and the scheduler only "
                "in the cleanup and backup jobs. All private operations include Verify session.", 1166, width=960)
    # Sistem sınırı ve bölgeler
    d.rect(150, 92, 672, 1018, WHITE)
    d.text(166, 118, "VocalScope", 19, weight=700)
    _zone(d, 162, 132, 648, 694, "Desktop and mobile")
    _zone(d, 162, 838, 340, 260, "Desktop only", right=True)
    d.text(560, 862, "On the server, scheduled", 15, weight=700, color=MUTED)

    L = 178
    hesap = _uc(d, L, 192, "Create account", "VER-03")
    oturum = _uc(d, L, 268, "Sign in / out", "VER-03")
    gecmis = _uc(d, L, 344, "Open history", "FR-10")
    analiz = _uc(d, L, 420, "Request analysis, track status", "FR-05 · SRV-01 · VER-02")
    kesit = _uc_ext(d, L, 528, "Listen to clip", "FR-06", "reference clip, explanation")
    ab = _uc(d, L, 632, "Compare attempts A/B", "FR-08")
    ozet = _uc(d, L, 708, "Open progress summary", "FR-09")
    sil = _uc(d, L, 784, "Delete attempt / own reference", "VER-04")
    ref = _uc(d, L, 902, "Select / upload reference", "FR-04")
    kayit = _uc(d, L, 978, "Record, watch live trace", "FR-01 · FR-03")
    kaydet = _uc(d, L, 1054, "Save attempt", "FR-02 · VER-02")

    C2 = 690
    dogrula = _uc(d, C2, 300, "Verify session", "VER-03", fill=WHITE, align="center")
    refk = _uc(d, C2, 446, "Listen to reference clip", "FR-06", fill=TEAL, align="center")
    olgu = _uc(d, C2, 606, "Read factual explanation", "FR-07", fill=AMBER, align="center")
    uret = _uc(d, C2, 724, "Generate explanation", "SRV-02 · SRV-03", fill=AMBER, align="center")
    temiz = _uc(d, C2, 920, "Purge active copies", "VER-04 · ≤ 24 h", fill=RED, align="center")
    yedek = _uc(d, C2, 1018, ["Back up, drop", "expired"], "VER-04 · ≤ 30 d", fill=RED, align="center")

    # «include» Oturumu doğrula: temsilî üç işlem ve not
    for src in (gecmis, analiz):
        p = src.toward(dogrula.cx - 60, dogrula.cy)
        q = dogrula.toward(src.cx + src.rx, src.cy)
        d.line([p, q], arrow="ok", dashed=True)
    d.label(452, 314, "«include»", 15)
    d.label(528, 372, "«include»", 15)
    d.note_on(560, 142, 248, "All private operations (save,", "reference, analysis, listen, A/B,",
              "summary, delete) include Verify", "session via «include».",
              target=(dogrula.cx, dogrula.cy - dogrula.ry), size=15)

    # «extend»: uzatan durumdan temel duruma
    p = refk.left
    q = kesit.toward(*refk.left)
    d.line([p, q], arrow="ok", dashed=True)
    d.label(540, 478, "«extend»", 15)
    d.label(540, 497, "[valid alignment]", 15)
    p = olgu.left
    q = kesit.toward(*olgu.left)
    d.line([p, q], arrow="ok", dashed=True)
    d.label(545, 570, "«extend»", 15)
    d.label(545, 589, "[valid measurement]", 15)
    # Olgusal açıklama → Açıklama üret
    d.line([olgu.bottom, uret.top], arrow="ok", dashed=True)
    d.label(olgu.cx + 8, 672, "«include»", 15, anchor="start")

    # Aktörler
    actor(d, 70, 186, "Visitor")
    actor(d, 70, 520, "Recording", "owner")
    actor(d, 893, 674, "Explanation", "service (ext.)")
    actor(d, 893, 924, "Scheduler", "(job)")
    for e in (hesap, oturum):
        _assoc(d, (92, 214), e.left)
    for e in (oturum, gecmis, analiz, kesit, ab, ozet, sil, ref, kayit, kaydet):
        _assoc(d, (92, 548), e.left)
    _assoc(d, (870, 700), uret.right)
    d.text(852, 694, "0..1", 15, anchor="end")
    for e in (temiz, yedek):
        _assoc(d, (870, 950), e.right)

    d.note_on(150, 1120, None,
              "IDs come from the 02 System Requirements Report: FR-01…FR-10, VER, SRV.",
              size=15)
    d.write()


# ---------------------------------------------------------------------------
# Eski şekiller (yeniden yazılacak)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Etkinlik yardımcıları
# ---------------------------------------------------------------------------

def _act(d, cx, y, *lines, w=None, h=None, fill=BLUE, size=15):
    """Ortası ``cx`` olan eylem; ``(sol, üst, sağ, alt)`` döndürür."""
    w = w or int(round(max(text_width(v, size, 700) for v in lines) + 28))
    h = h or (20 + 20 * len(lines))
    x = _num(cx - w / 2)
    d.action(x, y, w, h, *lines, fill=fill, size=size)
    return (x, y, _num(x + w), y + h)


def _obj(d, cx, y, *lines, state=None, w=None, fill=WHITE, size=15):
    """Nesne düğümü: köşeli kutu, kalın ad satırları ve isteğe bağlı [durum]."""
    rows = [(v, 700) for v in lines] + ([(f"[{state}]", 400)] if state else [])
    w = w or int(round(max(text_width(v, size, wt) for v, wt in rows) + 24))
    h = 16 + 19 * len(rows)
    x = _num(cx - w / 2)
    d.rect(x, y, w, h, fill)
    y0 = y + h / 2 + 5.5 - 19 * (len(rows) - 1) / 2
    for i, (v, wt) in enumerate(rows):
        d.text(_num(cx), _num(y0 + 19 * i), v, size, anchor="middle", weight=wt)
    return (x, y, _num(x + w), y + h)


def _rake(d, x, y):
    """Davranış çağırma eyleminin tırmık simgesi (sağ alt köşe)."""
    d.path(f"M {x} {y} L {x} {y + 14} M {x - 7} {y + 14} L {x - 7} {y + 7} L {x + 7} {y + 7} L {x + 7} {y + 14}",
           width=1.6)


def _call(d, cx, y, *lines, w=None, fill=TEAL, size=15):
    box = _act(d, cx, y, *lines, w=w, h=20 + 20 * len(lines), fill=fill, size=size)
    _rake(d, box[2] - 14, box[3] - 19)
    return box


def _flow(d, points, guard=None, at=None, anchor="middle"):
    d.line(points, arrow="ok")
    if guard:
        for i, g in enumerate([guard] if isinstance(guard, str) else guard):
            d.label(at[0], at[1] + 19 * i, g, 15, anchor=anchor)


# ---------------------------------------------------------------------------
# 02 · Etkinlik: kayıttan seçili kesiti dinlemeye
# ---------------------------------------------------------------------------

def activity():
    d = Diagram("02", "Activity", "From recording to listening to the selected clip",
                "The browser asks for microphone permission; if permission is denied or no device exists, the "
                "state is shown and the user returns to history. While recording, audio buffering and the live "
                "trace run in parallel; Finish and save or a microphone interruption cuts this region. "
                "POST /attempts is called with the WAV and an Idempotency-Key; 201/200 shows D1 in history, a "
                "network error or 503 retries with the same key, 401 asks for sign-in, and 409 and 413/415/422 "
                "show the reason. The selected [start, end) interval is then played with GET …/clip/audio; on "
                "request, the analysis is queued with 202 and U02b runs on the worker.",
                1250, width=960)
    lanes = d.swimlanes(16, 92, [470, 200, 124, 134], ["Browser", "API", "Worker", "Stores"], 1150,
                        fills=[BLUE, TEAL, AMBER, WHITE], size=17)
    LC = 86

    d.initial(322, 146)
    d.line([(322, 154), (322, 164)], arrow="ok")
    mic = _act(d, 322, 164, "Request microphone permission", h=36)
    d.line([(322, 200), (322, 215)], arrow="ok")
    d.decision(322, 228)
    _flow(d, [(303, 228), (LC, 228), (LC, 262)], "[denied ∨ no device]", (190, 220))
    durum = _act(d, LC, 262, "Show state", h=38, fill=AMBER)

    # Kesilebilir bölge: kayıt sürüyor
    d.interruptible_region(166, 250, 312, 206)
    d.text(178, 272, "Recording", 15, weight=700, color=MUTED)
    _flow(d, [(322, 241), (322, 262)])
    d.label(330, 256, "[granted]", 15, anchor="start")
    pcm = _obj(d, 360, 262, "PCM stream", state="mono", w=130)
    d.line([(360, pcm[3]), (360, 327)], arrow="ok")
    d.bar(186, 466, 330)
    d.line([(246, 333), (246, 346)], arrow="ok")
    d.line([(400, 333), (400, 346)], arrow="ok")
    _act(d, 246, 346, "Buffer audio", w=140, h=38)
    _act(d, 400, 346, "Draw live trace", w=140, h=38)
    d.accept_event(176, 406, 140, 36, "microphone lost", size=15)
    d.accept_event(330, 406, 140, 36, "Finish and save", size=15)
    d.interrupt_flow((246, 442), (246, 486))
    d.interrupt_flow((400, 442), (400, 486))

    # Kısmi kayıt kararı ve hata/vazgeç birleşimi
    d.decision(246, 500)
    _flow(d, [(227, 500), (LC + 19, 500)], "[discard]", (166, 492))
    _flow(d, [(265, 500), (381, 500)], "[save]", (322, 492))
    d.line([(LC, durum[3]), (LC, 487)], arrow="ok")
    d.decision(LC, 500)
    d.line([(LC, 513), (LC, 530)], arrow="ok")
    _act(d, LC, 530, "Back to history", h=38, fill=AMBER)
    d.line([(LC, 568), (LC, 588)], arrow="ok")
    d.final(LC, 600)

    d.decision(400, 500)
    d.line([(400, 513), (400, 528)], arrow="ok")
    _act(d, 400, 528, "Encode WAV,", "generate key K", w=150)
    d.line([(400, 588), (400, 598)], arrow="ok")
    _obj(d, 400, 598, "WAV +", "Idempotency-Key: K", w=160)
    d.line([(400, 652), (400, 663)], arrow="ok")
    d.decision(400, 676)                                   # M2: yeniden deneme birleşimi
    _flow(d, [(419, 676), (500, 676)])
    _act(d, 586, 654, "Save attempt", "POST /attempts", w=172)
    d.line([(586, 714), (586, 725)], arrow="ok")
    d.decision(586, 738)
    _flow(d, [(605, 738), (816, 738)], "[valid]", (700, 730))
    _act(d, 878, 710, "Write audio and", "row atomically", w=124, h=56, fill=WHITE)
    d.line([(878, 766), (878, 778)], arrow="ok")
    _obj(d, 878, 778, "Deneme D1", state="persisted", w=112)
    d.line([(878, 832), (878, 850), (605, 850)], arrow="ok")
    _flow(d, [(586, 751), (586, 837)], "[reject]", (594, 800), anchor="start")
    d.decision(586, 850)                                   # Ma
    _flow(d, [(567, 850), (419, 850)], "response", (500, 842))

    # Yanıt kararları
    d.decision(400, 850)                                   # R1
    _flow(d, [(400, 837), (400, 752)], ["[network error", "∨ 503]"], (392, 790), anchor="end")
    _act(d, 400, 708, "Wait, retry", "with same K", w=150, h=44, fill=AMBER)
    d.line([(400, 708), (400, 689)], arrow="ok")
    _flow(d, [(381, 850), (259, 850)], "[client error]", (320, 869))
    d.decision(240, 850)                                   # R2
    _flow(d, [(240, 837), (240, 804)], "[401]", (232, 826), anchor="end")
    _act(d, 240, 760, "Ask for sign-in,", "K is kept", w=120, h=44, fill=AMBER)
    d.line([(240, 760), (240, 676), (381, 676)], arrow="ok")
    _flow(d, [(221, 850), (148, 850)], "[409]", (184, 842))
    _act(d, LC, 830, "Show", "conflict", w=124, h=44, fill=RED)
    d.line([(LC, 874), (LC, 893)], arrow="ok")
    d.flow_final(LC, 904)
    _flow(d, [(240, 863), (240, 892)], "[413/415/422]", (248, 886), anchor="start")
    _act(d, 240, 892, "Show error", w=120, h=38, fill=RED)
    d.line([(240, 930), (240, 941)], arrow="ok")
    d.flow_final(240, 952)
    _flow(d, [(400, 863), (400, 892)], "[201 ∨ 200]", (408, 884), anchor="start")
    _act(d, 400, 892, "Show D1", "in history", w=120, h=44, fill=TEAL)

    # Dinleme ve isteğe bağlı analiz paralel
    d.line([(400, 936), (400, 959)], arrow="ok")
    d.bar(296, 470, 962)
    d.line([(420, 965), (420, 984)], arrow="ok")
    _act(d, 400, 984, "Pick interval", "[start, end)", w=140, h=44)
    _flow(d, [(470, 1006), (500, 1006)])
    _act(d, 586, 984, "Request clip", "GET …/clip/audio", w=172, h=44)
    _obj(d, 878, 984, "D1 audio", state="attempt-audio", w=124)
    d.line([(816, 1006), (672, 1006)], arrow="ok")
    d.line([(586, 1028), (586, 1044), (400, 1044), (400, 1062)], arrow="ok")
    _act(d, 400, 1062, "Play clip", w=130, h=38, fill=TEAL)
    d.line([(400, 1100), (400, 1113)], arrow="ok")
    d.flow_final(400, 1124)

    d.line([(310, 965), (310, 1147)], arrow="ok")
    d.decision(310, 1160)
    _flow(d, [(329, 1160), (497, 1160)], "[if analysis requested]", (412, 1152))
    d.pin(502, 1160)
    d.label(480, 1182, "Analysis request", 15, anchor="end")
    _act(d, 592, 1138, "Queue version", "POST …/analyses · 202", w=180, h=44)
    _flow(d, [(310, 1173), (310, 1199)], "[otherwise]", (302, 1192), anchor="end")
    d.flow_final(310, 1210)
    d.line([(682, 1148), (822, 1148)], arrow="ok")
    _obj(d, 878, 1138, "Analiz A1", state="pending", w=112)
    d.line([(878, 1192), (878, 1208), (810, 1208)], arrow="ok")
    _call(d, 748, 1158, "Analysis", "pipeline", "(U02b)", w=118)
    d.line([(690, 1208), (664, 1208)], arrow="ok")
    d.flow_final(652, 1208)
    d.write()


# ---------------------------------------------------------------------------
# 02b · Etkinlik: analiz işçisinin boru hattı
# ---------------------------------------------------------------------------

def worker_pipeline():
    d = Diagram("02b", "Activity", "Analysis worker pipeline",
                "The worker claims a pending analysis with FOR UPDATE SKIP LOCKED under a 60-second lease, "
                "fetches the D1 audio from the object store and decodes it to PCM with ffmpeg. Pitch, speech and, "
                "if a reference exists, alignment run in parallel; the reference melody was prepared earlier in "
                "U03b with RMVPE. Evidence windows and measurements are validated, and the result is published in "
                "a single database transaction only if the lease token matches and the source is not deleted. The "
                "lease is extended every 20 seconds; a transient processing error returns the job to pending "
                "unless the job limit measured from queuedAt has elapsed, otherwise it writes failed.", 700, width=1240)
    # Kesilebilir bölge
    d.interruptible_region(282, 98, 944, 458)
    d.text(1212, 120, "Processing (lease valid)", 15, weight=700, color=MUTED, anchor="end")

    d.initial(40, 148)
    d.line([(48, 148), (62, 148)], arrow="ok")
    _act(d, 162, 124, "Claim job", "SKIP LOCKED · lease 60 s", w=200)
    d.line([(262, 148), (300, 148)], arrow="ok")
    _act(d, 370, 124, "Fetch audio", "attempt-audio", w=140)
    d.line([(440, 148), (462, 148)], arrow="ok")
    _obj(d, 516, 126, "Original audio", state="WAV", w=108)
    d.line([(570, 148), (592, 148)], arrow="ok")
    _act(d, 672, 124, "Decode", "ffmpeg → PCM mono", w=160)
    d.line([(752, 148), (772, 148)], arrow="ok")
    d.vbar(775, 120, 330)

    # Paralel ölçümler
    d.line([(778, 148), (800, 148)], arrow="ok")
    _act(d, 900, 124, "Measure pitch", "librosa pYIN · 10 ms", w=200)
    d.line([(778, 220), (800, 220)], arrow="ok")
    _act(d, 900, 196, "Measure speech", "Silero VAD · pause · syllable", w=200)
    d.line([(778, 312), (801, 312)], arrow="ok")
    d.decision(820, 312)
    _flow(d, [(839, 312), (883, 312)])
    d.label(861, 286, "[reference", 14)
    d.label(861, 303, "exists]", 14)
    _act(d, 975, 290, "Align", "anchor · local lag", w=180, h=44)
    d.pin(975, 334)
    _obj(d, 975, 346, "Reference melody", state="ready", w=150)
    d.line([(975, 346), (975, 340)], arrow="ok")
    _flow(d, [(820, 325), (820, 410), (1077, 410)])
    d.label(812, 380, "[no reference]", 14, anchor="end")
    for y in (148, 220):
        d.line([(1000, y), (1077, y)], arrow="ok")
    d.line([(1065, 312), (1077, 312)], arrow="ok")
    d.vbar(1080, 120, 418)
    d.line([(1083, 260), (1150, 260), (1150, 420)], arrow="ok")

    # Kanıt, doğrulama, yayın
    _act(d, 1143, 420, "Build evidence", "and measurements", w=150)
    d.line([(1068, 444), (1032, 444)], arrow="ok")
    _act(d, 956, 420, "Validate units", "and windows", w=150)
    d.line([(881, 444), (859, 444)], arrow="ok")
    d.decision(840, 444)
    _flow(d, [(821, 444), (719, 444)], "[sufficient]", (770, 436))
    _flow(d, [(840, 457), (840, 484)], "[insufficient]", (832, 478), anchor="end")
    _act(d, 840, 484, "insufficient,", "gap reasons", w=150, fill=AMBER)
    d.line([(765, 508), (700, 508), (700, 457)], arrow="ok")
    d.decision(700, 444)
    d.line([(681, 444), (657, 444)], arrow="ok")
    _act(d, 580, 420, "Open transaction,", "lock rows", w=154)
    d.line([(503, 444), (481, 444)], arrow="ok")
    d.decision(462, 444)
    _flow(d, [(462, 457), (462, 590)], ["[lease_token matches ∧", "source not deleted]"], (470, 500), anchor="start")
    _act(d, 500, 590, "Write measurements,", "findings · COMMIT", w=190, fill=TEAL)
    d.line([(595, 614), (622, 614)], arrow="ok")
    d.final(636, 614)
    _flow(d, [(443, 444), (300, 444), (300, 590)], "[else]", (372, 436))
    _act(d, 300, 590, "ROLLBACK,", "discard result", w=110, fill=RED)
    d.line([(300, 638), (300, 655)], arrow="ok")
    d.flow_final(300, 667)

    # Kira yenileme ve kesmeler
    d.time_event(322, 225)
    d.label(322, 258, "every 20 s", 14)
    d.line([(331, 225), (350, 225)], arrow="ok")
    _act(d, 456, 203, "Extend lease", "lease_until := now + 60 s", w=212, h=44, fill=WHITE)
    d.line([(562, 225), (583, 225)], arrow="ok")
    d.flow_final(595, 225)
    d.accept_event(330, 312, 150, 36, "processing error", size=15)
    d.accept_event(330, 366, 150, 36, "lease lost", size=15)
    d.interrupt_flow((330, 330), (169, 330))
    d.interrupt_flow((330, 384), (252, 384))
    d.flow_final(240, 384)
    d.decision(150, 330)
    _flow(d, [(150, 317), (150, 250)], ["[transient ∧", "now − queuedAt", "< ANALYSIS_MAX_AGE]"], (158, 272), anchor="start")
    _act(d, 150, 206, "Return to pending,", "release lease", w=170, h=44, fill=AMBER)
    d.line([(65, 228), (46, 228)], arrow="ok")
    d.flow_final(34, 228)
    _flow(d, [(150, 343), (150, 412)], "[else]", (158, 384), anchor="start")
    _act(d, 150, 412, "Write failed,", "errorCode", w=130, h=44, fill=RED)
    d.line([(150, 456), (150, 478)], arrow="ok")
    d.final(150, 490)

    d.note_on(700, 588, None, "The reference melody is prepared in U03b: RMVPE by default",
              "extracts the vocal pitch directly from the instrumental mix.",
              "Source separation with htdemucs is an [optional] candidate.",
              target=(1000, 398), size=15)
    d.note_on(16, 588, None, "errorCode: audio_unreadable,", "processing_failed;",
              "if the job limit is exceeded", "processing_timed_out (U03).", target=(110, 456), size=14)
    d.write()


# ---------------------------------------------------------------------------
# Durum makinesi yardımcıları
# ---------------------------------------------------------------------------

def _st(d, x, y, w, name, code=None, acts=(), *, fill=BLUE, size=14, inline=False):
    """Durum: ad (17 kalın), isteğe bağlı kod satırı (14 soluk) ve iç etkinlikler.

    ``inline=True`` adı ve kodu tek satırda "Ad · kod" biçiminde yazar. Yüksekliği döndürür.
    """
    acts = list(acts)
    head = 36 if (inline or not code) else 52
    h = head + (8 + 18 * len(acts) if acts else 0)
    d.rect(x, y, w, h, fill, radius=14)
    cx = _num(x + w / 2)
    if inline and code:
        nw = text_width(name, 16, 700)
        tw = nw + 6 + text_width("· " + code, 14)
        x0 = cx - tw / 2
        d.text(_num(x0), y + 24, name, 16, weight=700)
        d.text(_num(x0 + nw + 6), y + 24, "· " + code, 14, color=MUTED)
    elif code:
        d.text(cx, y + 23, name, 17, anchor="middle", weight=700)
        d.text(cx, y + 42, code, 14, anchor="middle", color=MUTED)
    else:
        d.text(cx, y + 24, name, 17, anchor="middle", weight=700)
    if acts:
        d.line([(x, y + head), (x + w, y + head)], width=1.1)
        for i, v in enumerate(acts):
            d.text(x + 10, y + head + 18 * (i + 1) - 2, v, size)
    return h


def _tr(d, points, lines=None, at=None, anchor="middle", size=14):
    """Geçiş: açık oklu çizgi ve satır satır "tetik [koşul] / etki" etiketi."""
    d.line(points, arrow="ok")
    if lines:
        _labels(d, at[0], at[1], [lines] if isinstance(lines, str) else lines, size, anchor=anchor, step=18)


# ---------------------------------------------------------------------------
# 03 · Durum makinesi: analiz sürümü
# ---------------------------------------------------------------------------

def state_machine():
    d = Diagram("03", "State machine", "State of an analysis version",
                "An analysis version starts as pending; once a worker takes the lease, it decodes, measures, "
                "aligns (if a reference exists) and publishes in the processing state. Every 20 seconds the "
                "worker extends the lease by 60 seconds with a heartbeat. If the lease token matches and the "
                "source is not deleted, publishing yields ready or insufficient; if the source was deleted, the "
                "result is discarded. A processing row whose lease expired does not return to pending; if "
                "ANALYSIS_MAX_AGE (default 30 min), measured from queuedAt, has not elapsed, another worker "
                "re-claims it directly with a new lease token. The sweeper marks a pending or processing row "
                "failed with processing_timed_out once this limit is exceeded. The reference branch holds its "
                "own state in a separate region and is withdrawn when the reference is deleted.", 700, width=1240)
    d.frame(16, 92, 1208, 598, "stm Analysis version", 172)
    d.text(30, 496, "own-audio branch · analyses.state", 14, weight=700, color=MUTED)

    # Beklemede
    d.initial(34, 236)
    d.line([(42, 236), (60, 236)], arrow="ok")
    _st(d, 60, 204, 160, "Pending", "pending", ["entry / queuedAt := now"], size=14)
    _tr(d, [(220, 236), (380, 236)], ["claim(worker) [lease free]", "/ leaseToken := new,", "leaseUntil := now + 60 s"],
        (300, 182))

    # İşleniyor (bileşik)
    d.composite_state(380, 136, 400, 290, "Processing · processing", size=15)
    for i, v in enumerate(["heartbeat (every 20 s) / leaseUntil := now + 60 s",
                           "publish [leaseToken mismatch] / discard result",
                           "exit / leaseToken := null, leaseUntil := null"]):
        d.text(392, 160 + 19 * i, v, 14)
    d.line([(380, 206), (780, 206)], width=1.1, dashed=False)
    d.initial(400, 246)
    d.line([(408, 246), (420, 246)], arrow="ok")
    _st(d, 420, 218, 150, "Decoding", None, ["do / ffmpeg → PCM"], fill=WHITE)
    d.line([(570, 246), (610, 246)], arrow="ok")
    _st(d, 610, 218, 156, "Measuring", None, ["do / pYIN, VAD"], fill=WHITE)
    d.line([(688, 280), (688, 294)], arrow="ok")
    d.choice(688, 308)
    _tr(d, [(674, 308), (495, 308), (495, 338)], "[reference exists]", (585, 300))
    _tr(d, [(688, 322), (688, 338)], "[none]", (696, 334), anchor="start")
    _st(d, 420, 338, 150, "Aligning", None, ["do / anchor, lag"], fill=WHITE)
    d.line([(570, 366), (610, 366)], arrow="ok")
    _st(d, 610, 338, 156, "Publishing", None, ["entry / lock rows"], fill=WHITE)

    # Kira dolması: aynı durumda yeni kirayla yeniden kiralama (öz geçiş)
    _tr(d, [(380, 296), (352, 296), (352, 364), (380, 364)],
        ["at(leaseUntil)", "[now − queuedAt <", "ANALYSIS_MAX_AGE]", "/ re-claimable with", "new leaseToken"],
        (344, 300), anchor="end")
    d.note_on(30, 390, None, "ANALYSIS_MAX_AGE (default 30 min)", "is measured from queuedAt. On a transient",
              "error the heartbeat stops and the lease expires.", "GET …/analyses/{id} is read-only.", size=14)

    # Süpürücü: beklemede ve işleniyor için ortak zaman aşımı (kavşak)
    fail_h = _st(d, 1046, 124, 170, "Failed", "failed", ["entry / finishedAt := now"], fill=RED)
    d.line([(200, 204), (200, 104), (794, 104), (794, 151)])
    d.line([(780, 158), (794, 158)])
    d.junction(794, 158)
    _tr(d, [(801, 158), (1046, 158)], ["sweep [now − queuedAt", "≥ ANALYSIS_MAX_AGE]",
                                       "/ errorCode := processing_timed_out"], (806, 112), anchor="start")
    _tr(d, [(780, 182), (1046, 182)], ["processingError [permanent] / errorCode :=",
                                         "processing_failed | audio_unreadable"], (912, 202))

    # Yayın seçimi
    _tr(d, [(766, 366), (866, 366)], "publish", (816, 358))
    d.choice(880, 366)
    _st(d, 1046, 240, 170, "Ready", "ready", ["entry / finishedAt := now"], fill=TEAL)
    _tr(d, [(880, 352), (880, 270), (1046, 270)], ["[leaseToken matches ∧", "¬deleted ∧ measurement sufficient]"], (963, 244))
    _st(d, 1046, 336, 170, "Insufficient", "insufficient", ["entry / gap reasons"], fill=AMBER)
    _tr(d, [(894, 366), (1046, 366)], ["[matches ∧ ¬deleted", "∧ evidence insufficient]"], (970, 340))
    _tr(d, [(880, 380), (880, 452)], "[source deleted] / discard result", (890, 424), anchor="start")
    d.terminate(880, 462)
    d.text(896, 482, "Not published: discarded (U03d)", 14, color=MUTED)

    # Referans dalı (dik bölge)
    d.region_separator(16, 504, 1224, 504)
    d.text(30, 528, "reference branch · analysis_reference_inputs.state (referenceState in response)", 14,
           weight=700, color=MUTED)
    d.initial(40, 600)
    d.line([(48, 600), (64, 600)], arrow="ok")
    _st(d, 64, 582, 168, "Pending", "pending", inline=True)
    _tr(d, [(232, 600), (300, 600)], "claim", (266, 592))
    _st(d, 300, 582, 190, "Processing", "processing", inline=True)
    _tr(d, [(490, 600), (536, 600)])
    d.choice(550, 600)
    d.label(513, 592, "publish", 14)
    _st(d, 640, 534, 236, "Ready", "ready", fill=TEAL, inline=True)
    _tr(d, [(550, 586), (550, 552), (640, 552)], "[sufficient]", (595, 544))
    _st(d, 640, 582, 236, "Insufficient", "insufficient", fill=AMBER, inline=True)
    _tr(d, [(564, 600), (640, 600)], "[insufficient]", (602, 592))
    _st(d, 640, 638, 236, "Failed", "failed", fill=RED, inline=True)
    _tr(d, [(395, 618), (395, 656), (640, 656)], "error ∨ deleteReference / errorCode", (517, 648))
    d.junction(898, 576)
    d.line([(876, 552), (898, 552), (898, 569)])
    d.line([(876, 600), (898, 600), (898, 583)])
    _st(d, 1024, 554, 190, "Withdrawn", "derived, filtered on read", fill=WHITE)
    _tr(d, [(905, 576), (1024, 576)], "deleteReference", (912, 568), anchor="start")
    d.text(1024, 640, "Own audio stays ready.", 14, color=MUTED)
    d.text(1024, 660, "Lease and heartbeat as above.", 14, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# 03b · Durum makinesi: referans sürümünün hazırlanması
# ---------------------------------------------------------------------------

def reference_prep():
    d = Diagram("03b", "State machine", "Preparing a reference version",
                "An uploaded reference version starts as pending; once a worker takes the lease, it validates "
                "the file and fails with audio_unreadable if it cannot be read. For a valid file, the vocal melody "
                "is extracted directly from the instrumental mix with RMVPE; separation with htdemucs is only an "
                "optional intermediate step. Segmentation separates valid segments from reason-labelled gaps; the "
                "version is ready if at least one valid segment exists, otherwise insufficient. Deleting an own "
                "reference closes access from every state and withdraws the linked comparisons.", 700, width=1240)
    d.frame(16, 92, 1208, 598, "stm Reference version", 180)
    d.composite_state(30, 156, 870, 524, "Active", size=15)

    d.initial(150, 178)
    _tr(d, [(150, 186), (150, 200)], "uploadReference / 202", (162, 196), anchor="start")
    _st(d, 46, 200, 176, "Uploaded", "pending", ["entry / queuedAt := now"])
    _tr(d, [(222, 240), (330, 240)], "claim [lease free]", (276, 232))
    _st(d, 46, 330, 180, "Failed", "failed", ["entry / finishedAt := now"], fill=RED)

    # Hazırlanıyor
    d.composite_state(330, 210, 556, 360, "Preparing · processing", size=15)
    d.text(342, 236, "heartbeat / leaseUntil := now + 60 s  ·  lease and job limit as in U03", 14)
    d.line([(330, 248), (886, 248)], width=1.1)
    d.initial(350, 290)
    d.line([(358, 290), (366, 290)], arrow="ok")
    _st(d, 366, 262, 190, "Validating", None, ["do / container, codec"], fill=WHITE)
    d.line([(461, 324), (461, 334)], arrow="ok")
    d.choice(461, 348)
    _tr(d, [(447, 348), (226, 348)], ["[unreadable] /", "errorCode :=", "audio_unreadable"], (280, 304))
    _tr(d, [(475, 348), (640, 348)], "[valid ∧ separation on]", (558, 340))
    _st(d, 640, 320, 230, "Separating vocals", None, ["do / htdemucs [optional]"], fill=WHITE)
    _tr(d, [(461, 362), (461, 412)], ["[valid ∧", "separation off]"], (469, 382), anchor="start")
    _st(d, 366, 412, 250, "Extracting vocal melody", None, ["do / RMVPE, directly from mix"], fill=WHITE)
    d.line([(755, 382), (755, 440), (616, 440)], arrow="ok")
    d.line([(491, 474), (491, 490)], arrow="ok")
    _st(d, 366, 490, 250, "Segmenting", None, ["do / valid segment and gap reason"], fill=WHITE)
    _tr(d, [(491, 552), (491, 598)], "publish [leaseToken matches]", (500, 588), anchor="start")
    d.choice(491, 612)
    _st(d, 200, 630, 190, "Ready", "ready", fill=TEAL, inline=True)
    _tr(d, [(477, 612), (295, 612), (295, 630)], "[≥ 1 valid segment]", (390, 604))
    _st(d, 600, 630, 230, "Insufficient", "insufficient", fill=AMBER, inline=True)
    _tr(d, [(505, 612), (715, 612), (715, 630)], "[no valid segment]", (610, 604))
    d.note_on(650, 486, 228, "Gap reasons: silent,", "instrumental, vocal_uncertain", size=14,
              target=(616, 520))

    # Silme
    _tr(d, [(900, 370), (1020, 370)], ["deleteReference", "[uploaded ∧ confirmed]"], (960, 340))
    _st(d, 1020, 310, 194, "Deleted", "deleted_at set",
        ["entry / write tombstone,", "close access (404),", "withdraw linked", "comparisons and summary", "evidence"],
        fill=RED)
    d.text(1020, 488, "Cleanup and backup: U03d", 14, color=MUTED)
    d.note_on(916, 112, 296, "POST /references repeated with the same", "Idempotency-Key returns the same resource",
              "and version: 202 while running, 200 when final.", size=14)
    d.note_on(916, 520, 296, "GET …/melody: ready → frames and", "gaps; insufficient → gaps;",
              "pending, processing, failed → 409.", "A catalogue source cannot be deleted (404).", size=14)
    d.write()


# ---------------------------------------------------------------------------
# 03c · Durum makinesi: tarayıcıda kayıt ve kaydetme
# ---------------------------------------------------------------------------

def browser_capture():
    d = Diagram("03c", "State machine", "Browser recording and saving",
                "When recording starts from idle, microphone permission is requested; denied permission and a "
                "missing device are separate states, and the user returns to history. If the microphone is lost "
                "during recording, the partial recording is saved or discarded. In the Unsaved audio composite "
                "state the WAV and idempotency key K are kept in the tab, leaving the page raises a warning, and a "
                "network error or 503 retries with the same K. 201/200 means saved, 409 conflict, 413/415/422 a "
                "permanent error; after 401, sign-in returns to submission via the history state with the same K.",
                700, width=1240)
    d.frame(16, 92, 1208, 598, "stm Recording and saving", 205)

    # Kayda hazırlık
    d.initial(34, 160)
    d.line([(42, 160), (52, 160)], arrow="ok")
    _st(d, 52, 142, 76, "Idle")
    _tr(d, [(128, 160), (210, 160)], "start", (169, 152))
    _st(d, 210, 130, 190, "Asking permission", None, ["entry / getUserMedia"])
    _tr(d, [(400, 160), (490, 160)], "granted", (445, 152))
    _st(d, 490, 130, 220, "Recording", None, ["do / buffer PCM,", "draw live trace"])
    _tr(d, [(710, 160), (820, 160)], "microphone lost", (765, 152))
    _st(d, 820, 130, 200, "Partial recording", None, ["entry / show duration"], fill=AMBER)
    _tr(d, [(1020, 160), (1060, 160)])
    d.label(1040, 124, "discard", 14)
    _st(d, 1060, 130, 150, "Discarded", None, ["entry / free memory"], fill=WHITE)
    d.line([(1135, 192), (1135, 224)], arrow="ok")
    d.final(1135, 236)

    d.line([(270, 192), (270, 222)], arrow="ok")
    d.label(278, 212, "getUserMedia rejected", 14, anchor="start")
    d.choice(270, 236)
    _st(d, 30, 205, 150, "No permission", None, ["entry / record reason"], fill=RED)
    _tr(d, [(256, 236), (180, 236)], "[denied]", (218, 228))
    _st(d, 90, 300, 150, "No device", None, ["entry / record reason"], fill=RED)
    _tr(d, [(270, 250), (270, 331), (240, 331)], "[no device]", (262, 290), anchor="end")
    d.line([(60, 267), (60, 420)], arrow="ok")
    d.line([(165, 362), (165, 432), (72, 432)], arrow="ok")
    d.final(60, 432)
    d.text(60, 464, "to history", 14, anchor="middle", color=MUTED)

    # Kaydedilmemiş ses (bileşik)
    d.composite_state(340, 280, 560, 240, "Unsaved audio", size=15)
    d.text(352, 304, "beforeunload / show leave warning", 14)
    d.line([(340, 314), (900, 314)], width=1.1)
    _tr(d, [(540, 210), (540, 330)], "finish", (548, 262), anchor="start")
    _tr(d, [(870, 192), (870, 240), (580, 240), (580, 330)], "save", (725, 232))
    _st(d, 360, 330, 240, "Finished", None, ["entry / encode WAV, K := new UUID"])
    _tr(d, [(600, 360), (660, 360)], "submit", (630, 352))
    _st(d, 660, 330, 190, "Submitting", None, ["entry / POST /attempts,", "Idempotency-Key: K"])
    _tr(d, [(690, 410), (690, 456), (620, 456)], "[network error ∨ 503]", (682, 426), anchor="end")
    _st(d, 440, 432, 180, "Retryable", None, ["entry / “retry”"], fill=AMBER)
    _tr(d, [(620, 484), (720, 484), (720, 410)], ["after(backoff) ∨", "user / same K"], (670, 507))
    d.history(400, 470)

    # Yanıtlar
    _st(d, 990, 330, 190, "Saved", None, ["entry / D1 in history"], fill=TEAL)
    _tr(d, [(850, 345), (990, 345)], "[201 ∨ 200]", (930, 337))
    d.line([(1180, 361), (1197, 361)], arrow="ok")
    d.final(1209, 361)
    _st(d, 990, 420, 190, "Conflict", None, ["entry / show reason"], fill=RED)
    _tr(d, [(850, 375), (960, 375), (960, 451), (990, 451)], "[409]", (968, 418), anchor="start")
    d.line([(1180, 451), (1197, 451)], arrow="ok")
    d.final(1209, 451)
    _st(d, 720, 566, 180, "Permanent error", None, ["entry / show reason"], fill=RED)
    _tr(d, [(810, 410), (810, 566)], "[413/415/422]", (818, 550), anchor="start")
    d.line([(720, 597), (704, 597)], arrow="ok")
    d.final(692, 597)
    _st(d, 380, 566, 220, "Sign-in required", None,
        ["entry / ask for sign-in;", "audio and K stay in tab", "beforeunload / warn"], fill=AMBER)
    _tr(d, [(850, 395), (940, 395), (940, 650), (600, 650)], "[401]", (932, 500), anchor="end")
    _tr(d, [(400, 566), (400, 484)], ["sign-in succeeded", "/ same K"], (392, 534), anchor="end")
    d.note_on(30, 492, 240, "H: after sign-in, return to the", "last substate (Submitting)", "with the same K.",
              target=(386, 470), size=14)
    _tr(d, [(900, 296), (1080, 296), (1080, 192)], "discard [confirmed]", (990, 288))
    d.write()


# ---------------------------------------------------------------------------
# 03d · Durum makinesi: silme yaşam döngüsü
# ---------------------------------------------------------------------------

def deletion_lifecycle():
    d = Diagram("03d", "State machine", "Deletion lifecycle",
                "A confirmed deletion writes a tombstone, sets activeDueAt to requestedAt + 24 hours, closes "
                "access immediately and invalidates summaries; repeating the deletion returns 204 in the same "
                "state. The purge in the worker's hourly maintenance loop deletes the active copies of every "
                "tombstone whose activeErasedAt is empty; activeDueAt is only a warning threshold. A backup copy "
                "drops when the oldest backup expires: the oldest backup is at most 28 days, the limit 30 days. "
                "On restore from backup, data is loaded into an isolated area and the deletion ledger is "
                "re-applied; a resource in the ledger is deleted again, one not in it regains access.",
                700, width=1240)
    d.frame(16, 92, 1208, 598, "stm Attempt or own reference", 272)

    d.initial(40, 167)
    d.line([(48, 167), (60, 167)], arrow="ok")
    _st(d, 60, 136, 200, "Active", None, ["GET → 200, playback open"], fill=TEAL)
    _tr(d, [(160, 198), (160, 320)], ["deleteAttempt ∨ deleteReference [confirmed]", "/ write tombstone, activeDueAt :=",
                                       "requestedAt + 24 h, close access,", "invalidate summaries"],
        (168, 228), anchor="start")

    d.composite_state(30, 300, 490, 270, "Deleted", size=15)
    _st(d, 60, 320, 210, "Access closed", None, ["entry / stop streams", "GET → 404",
                                                 "at(activeDueAt) / raise warning"], fill=RED)
    _tr(d, [(270, 338), (300, 338), (300, 372), (270, 372)], ["repeated delete", "/ 204, same result"], (308, 352),
        anchor="start")
    _tr(d, [(160, 418), (160, 486)], ["purge (hourly) [activeErasedAt = null]", "/ delete active copies,",
                                       "activeErasedAt := now"], (168, 436), anchor="start")
    _st(d, 50, 486, 230, "Active copies deleted", None, ["copies only in backup"], fill=AMBER)
    _tr(d, [(160, 548), (160, 636)], ["at(backupDueAt) / backupErasedAt := now",
                                       "{oldest backup ≤ 28 days (limit 30 days)}"], (168, 592), anchor="start")
    _st(d, 60, 636, 210, "Dropped from backups", fill=WHITE)
    d.line([(270, 654), (288, 654)], arrow="ok")
    d.final(300, 654)

    # Yedekten dönüş
    d.composite_state(640, 300, 570, 250, "Restore from backup", size=15)
    d.initial(676, 411)
    d.line([(684, 411), (700, 411)], arrow="ok")
    _st(d, 700, 380, 210, "In isolated area", None, ["entry / load backup isolated"], fill=WHITE)
    d.line([(910, 398), (960, 398)], arrow="ok")
    _st(d, 960, 330, 236, "Applying ledger", None,
        ["do / apply deletion ledger,", "delete old jobs and objects"], fill=WHITE)
    d.line([(1078, 410), (1078, 486)], arrow="ok")
    d.choice(1078, 500)
    _tr(d, [(1064, 500), (280, 500)], "[source in ledger] / delete copy again", (790, 492))
    _tr(d, [(1092, 500), (1196, 500), (1196, 160), (260, 160)], "[not in ledger] / reopen access", (720, 152))
    _tr(d, [(260, 184), (600, 184), (600, 345), (640, 345)], "restore(backup)", (430, 176))
    _tr(d, [(520, 380), (640, 380)], "restore(backup)", (580, 372))

    d.note_on(640, 204, 470, "Late analysis result: publish [deleted] is rejected (U03).",
              "When an own reference is deleted, linked comparisons and summary",
              "evidence are withdrawn; the attempt's own audio stays open.", size=14)
    d.note_on(640, 588, 570, "The deletion ledger is an append-only file on a remote target,",
              "outside the backup set. Access is not reopened before the ledger is applied.", size=14)
    d.write()


FIGURES = {
    "01": use_case,
    "02": activity,
    "02b": worker_pipeline,
    "03": state_machine,
    "03b": reference_prep,
    "03c": browser_capture,
    "03d": deletion_lifecycle,
}
