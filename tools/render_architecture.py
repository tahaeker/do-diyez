"""VocalScope architecture report (04): generates the editable SVG figures.

The figures use the ``tools/uml`` core (``core.Diagram`` and the layout helpers).
Output is the files ``docs/mimari/sekiller/A01.svg`` … ``A16.svg``. Usage::

    python tools/render_architecture.py                  # all figures → docs/mimari/sekiller
    python tools/render_architecture.py --only A03,A08   # selected codes only
    python tools/render_architecture.py --out /tmp/a     # write to another folder
    python tools/render_architecture.py --strict         # exit code 1 on any lint warning

Size rule: figures are printed in the portrait A4 body at 172 mm width and at most 210 mm height.
The printed point size ``text_px × min(172/W, 210/H) × 2.835`` must be at least 7.5. So the width
is kept at 940 px, the smallest text at 15 px and the height at most 1140 px. The generator checks
this condition for every figure and reports a violation as a lint warning.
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
W = 940          # width of every figure
FS = 15          # smallest text size
NS = 17          # box name
STEP = line_step(FS)   # 20
MIN_PT = 7.5
FAINT = "#f4f8fd"
GREEN = "#e3f4e1"
REPORT = []      # (code, W, H, smallest px, printed pt)


# ---------------------------------------------------------------------------
# Diagram uyarlaması: başlık kodu "A01" olarak yazılır, boyut denetimi eklenir
# ---------------------------------------------------------------------------

class Sheet(core.Diagram):
    """Same as ``core.Diagram``; writes the plain code (A01) in the title instead of the ``UML-`` prefix."""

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
                core._warn(f"warning: {self.number}: font size {t[5]} < {FS}: \"{t[4]}\"")
        if pt < MIN_PT:
            core._warn(f"warning: {self.number}: smallest text prints at {pt:.2f} pt (< {MIN_PT})")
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
    """Prepares the lines inside a box as ``(text, size, weight, colour, left_aligned)``."""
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
    """Height required by a box drawn with ``box``."""
    extra = {"db": 24, "store": 12, "browser": 22}.get(shape, 0)
    return int(round(_measure(_content(w, name, meta, desc, items, size, dsize))[0] + 2 * pad + extra))


def box(d, x, y, w, name=None, meta=None, desc=None, items=None, *, h=None, fill=TEAL, shape="rect",
        size=NS, dsize=FS, pad=12, radius=8, valign="middle", stroke=LINE, dashed=False, width=1.7):
    """Box with a name (bold), a kind line (muted), a description and a bullet list; returns a ``Box``.

    ``shape``: rect | db | store | queue | browser | ext (ext = external element with a shadow).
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
    """C4 person: head circle and shoulder box. (cx, y) is the top centre of the head; returns the (body) ``Box``."""
    fill = AMBER if external else BLUE
    meta = "[Person, external]" if external else "[Person]"
    body_h = box_height(w, name, meta, desc, pad=14)
    top = y + 48
    d.ellipse(cx, y + 24, 24, 24, fill)
    return box(d, _num(cx - w / 2), top, w, name, meta, desc, h=body_h, fill=fill, radius=22, pad=14)


def rel(d, pts, label=None, tech=None, *, at=None, anchor=None, dashed=True, end="ok", start=None, size=FS):
    """C4 relationship: dashed line, open arrow, haloed label and "[technology]" below it.

    ``label`` may be a list of lines. Without ``at`` the label goes at the middle of the longest
    segment: above a horizontal line, to the right of a vertical one.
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


def legend(d, x, y, items, *, title="Key", w=None):
    """Key box. ``items``: [(kind, text)], kind: colour code | "sınır" | "ilişki" | "akış" | "kesik"."""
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
    """Dashed boundary; the label sits bottom left (top left if ``top=True``)."""
    d.rect(x, y, w, h, "none", radius=10, dashed=True, stroke=color, width=1.6)
    ty = y + 24 if top else y + h - 14
    d.text(x + 14, ty, label, 16, weight=700, color=INK if color == MUTED else color)
    if kind:
        d.text(_num(x + 20 + text_width(label, 16, 700)), ty, f"[{kind}]", FS, color=MUTED)


def note(d, x, y, w, lines, *, fill=AMBER, title=None):
    """Folded-corner note; lines wrap at width ``w``. Returns a ``Box``."""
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
    """Flow step: bold title and centred detail lines."""
    return box(d, x, y, w, title, None, None, None, h=h, fill=fill, size=size, radius=radius) if not lines else \
        box(d, x, y, w, title, None, list(lines), h=h, fill=fill, size=size, radius=radius)


def arrow(d, pts, label=None, *, at=None, anchor="middle", dashed=False, color=INK, end="ok"):
    """Solid flow arrow with a haloed label."""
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


C4_LEGEND = [(BLUE, "Person / software system"), (TEAL, "Container"), (AMBER, "External element"),
             ("sınır", "System boundary"), ("ilişki", "Relationship [technology]")]


# ---------------------------------------------------------------------------
# A01 · C4 sistem bağlamı
# ---------------------------------------------------------------------------

def a01():
    d = Sheet("A01", "C4 context", "VocalScope and the people and systems around it",
              "VocalScope is the single software system used by the recording owner, the sessionless visitor "
              "and the development team. For optional explanations the system sends only allow-listed numeric "
              "measurements to the Anthropic API, writes the encrypted backup to the remote store, obtains its "
              "TLS certificate through ACME and is deployed via GitHub. No e-mail is sent.", 880)
    p1 = person(d, 150, 96, "Recording owner", "Records their voice, inspects the live trace and evidence.", w=220)
    p2 = person(d, 440, 96, "Visitor", "Sessionless; introduction, sign-up and sign-in.", w=200)
    p3 = person(d, 800, 96, "Developer", "Two-person team; writes the code and releases it.", w=200)
    s = box(d, 40, 370, 560, "VocalScope", "[Software system]",
            "Live pitch trace in the browser; on the server recording storage, evidence-window analysis, "
            "clip playback and history summary. Runs on a single VPS with Docker Compose.", fill=BLUE, h=116)
    gh = box(d, 710, 370, 200, "GitHub", "[Software system, external]",
             "Source repository, Actions CI/CD, GHCR image registry.", fill=AMBER, shape="ext", h=116)
    rel(d, [(p1.cx, p1.b), (p1.cx, s.y)], "Records, listens", "HTTPS, browser")
    rel(d, [(p2.cx, p2.b), (p2.cx, s.y)], "Signs up, signs in", "HTTPS", at=(p2.cx - 8, 300), anchor="end")
    rel(d, [(p3.cx, p3.b), (p3.cx, gh.y)], ["Code, PR,", "release tag"], "git", at=(p3.cx - 8, 296), anchor="end")
    rel(d, [(p3.x, 200), (570, 200), (570, s.y)], ["Monitors, operates"], "HTTPS, SSH", at=(578, 300), anchor="start")
    rel(d, [(gh.x, 428), (s.r, 428)], "Deploys", "SSH", at=(655, 420))
    by = 600
    ext = [
        ("Anthropic API", "Optional explanation; only allow-listed numeric measurements are sent."),
        ("Remote backup store", "Storage Box; encrypted; oldest backup ≤ 28 days (limit 30 days)."),
        ("DNS provider", "Domain name and A/AAAA records."),
        ("Let's Encrypt", "ACME certificate authority."),
    ]
    xs = [20, 250, 480, 710]
    boxes = []
    for x, (name, desc) in zip(xs, ext):
        boxes.append(box(d, x, by, 205, name, "[Software system, external]", desc, fill=AMBER, shape="ext", h=124))
    a, b, c, e = boxes
    rel(d, [(a.cx, s.b), (a.cx, by)], "Requests explanation", "HTTPS, JSON schema, 4 s", at=(a.cx + 8, 520), anchor="start")
    rel(d, [(b.cx, s.b), (b.cx, by)], "Backup, deletion ledger", "SFTP, encrypted", at=(b.cx + 8, 520), anchor="start")
    rel(d, [(c.cx, by), (c.cx, s.b)], "Name resolution", "DNS", at=(c.cx + 8, 510), anchor="start")
    rel(d, [(s.r, 470), (650, 470), (650, 560), (e.cx, 560), (e.cx, by)], "Obtains certificate", "ACME",
        at=(e.cx + 8, 520), anchor="start")
    note(d, 20, 755, 470, ["E-mail is only a sign-in identifier. The system sends no e-mail: there is no "
                           "verification, password-reset or notification mail, and no SMTP service is connected."],
         title="No e-mail")
    legend(d, 700, 745, [(BLUE, "Person / internal system"), (AMBER, "External person / system"), ("ilişki", "Relationship [technology]")])
    d.write()


# ---------------------------------------------------------------------------
# A02 · C4 kapsayıcılar
# ---------------------------------------------------------------------------

def a02():
    d = Sheet("A02", "C4 container", "Containers and the protocols between them",
              "The single-page application in the browser reaches the API through Caddy with HTTPS JSON and "
              "Range audio requests. The API and the analysis worker keep data and the job queue in PostgreSQL "
              "and audio in Garage's private buckets; the backup job copies both to the remote store in "
              "encrypted form. The monitoring stack collects metrics and logs; the explanation request goes "
              "only from the API to Anthropic.", 1120)
    p = person(d, 470, 88, "Recording owner", None, w=200)
    boundary(d, 15, 240, 910, 750, "VocalScope", "Software system", top=True)
    mx, mw = 330, 280
    spa = box(d, mx, 262, mw, "Single-page application", "[React 19.3, TypeScript 6, Vite 8]",
              "Recording, live trace, review and history; audio is measured in the browser.", shape="browser", h=128)
    cad = box(d, mx, 460, mw, "Edge server", "[Caddy 2.11]",
              "TLS, headers, rate limit; forwards /api/v1 to the API.", h=104)
    api = box(d, mx, 620, mw, "Web API", "[FastAPI, Python 3.14]",
              "Session, ownership, recording, analysis request, clip, summary.", h=104)
    wrk = box(d, mx, 760, mw, "Analysis worker", "[Python 3.14]",
              "Claims jobs; pYIN, RMVPE, Silero VAD; publishes evidence.", h=104)
    bak = box(d, mx, 890, mw, "Backup job", "[pgBackRest 2.60, restic]", "WAL, daily backup, objects.", h=80)
    pg = box(d, 30, 620, 210, "Data and job queue", "[PostgreSQL 18]",
             ["18 tables. Queue: state, lease_until on rows of analyses, reference_versions and analysis_reference_inputs."],
             shape="db", h=356)
    gar = box(d, 700, 620, 210, "Object store", "[Garage 2.x, S3]",
              ["Private buckets:"], ["attempt-audio", "reference-audio", "tmp-uploads", "[no public URL]"],
              shape="store", h=356)
    ops = box(d, 30, 400, 210, "Monitoring", "[ops profile]",
              ["Prometheus 3, Grafana, Loki 3, Alloy"], h=124)
    ant = box(d, 700, 96, 210, "Anthropic API", "[External system]", "Optional explanation.", fill=AMBER, shape="ext", h=110)
    sto = box(d, mx, 1026, mw, "Remote backup store", "[Hetzner Storage Box]", None, fill=AMBER, shape="ext", h=74)
    rel(d, [(p.cx, p.b), (p.cx, spa.y)], "Uses", None)
    rel(d, [(510, spa.b), (510, cad.y)], "API calls", "HTTPS JSON, Range", at=(516, 416), anchor="start")
    rel(d, [(430, cad.y), (430, spa.b)], "Static files", "HTTPS", at=(422, 416), anchor="end")
    rel(d, [(cad.cx, cad.b), (cad.cx, api.y)], "Reverse proxy", "HTTP :8000, edge network")
    for src, y in ((api, 660), (wrk, 800), (bak, 926)):
        rel(d, [(src.x, y), (pg.r, y)], None, "SQL", at=(285, y + 20))
        rel(d, [(src.r, y), (gar.x, y)], None, "S3 API", at=(655, y + 20))
    rel(d, [(api.r, 640), (680, 640), (680, 151), (ant.x, 151)], "Requests explanation", "HTTPS, JSON schema, 4 s",
        at=(688, 300), anchor="start")
    rel(d, [(ops.r, 500), (285, 500), (285, 600), (360, 600), (360, api.y)], "Scrapes", "/metrics",
        at=(250, 470), anchor="start")
    rel(d, [(bak.cx, bak.b), (bak.cx, sto.y)], "Encrypted copy [SFTP]", at=(bak.cx + 8, 1012), anchor="start")
    legend(d, 30, 1000, [(TEAL, "Container"), (AMBER, "External element")], title="Key")
    d.write()


# ---------------------------------------------------------------------------
# A03 · Tarayıcı ses boru hattı ve gecikme bütçesi
# ---------------------------------------------------------------------------

def a03():
    d = Sheet("A03", "Browser pipeline", "Browser audio pipeline and latency budget",
              "Microphone audio is captured in the AudioWorklet in 128-frame blocks, sent in 2048-sample "
              "packets to the McLeod pitch detector in a Web Worker and drawn with requestAnimationFrame. The "
              "same blocks accumulate in tab memory, are converted to mono 16-bit WAV at the end and sent with "
              "an Idempotency-Key. The estimated end-to-end latency is about 120 ms and stays below the "
              "NFR-01 limit of 300 ms p95.", 1100)
    lx, lw, rx, rw = 20, 430, 510, 410
    d.text(lx, 112, "Live trace path (every audio block)", 17, weight=700)
    d.text(rx, 112, "Recording path (Finish and save)", 17, weight=700)
    left = [
        ("getUserMedia", "[main thread]", "Microphone permission; echo, noise and gain processing off.", BLUE),
        ("AudioContext", "[main thread]", "sampleRate is read from the device (e.g. 48000 Hz); never assumed.", BLUE),
        ("CaptureWorklet", "[AudioWorkletNode, audio thread]", "128-frame block (2.7 ms at 48 kHz), written to the ring buffer.", TEAL),
        ("PitchWorker", "[Web Worker, pitchy]", "McLeod pitch; if clarity < 0.9, a gap instead of a point.", TEAL),
        ("TraceRenderer", "[uPlot / Canvas, main thread]", "Draws new points with requestAnimationFrame.", BLUE),
    ]
    ys, y = [], 130
    boxes = []
    for name, meta, desc, fill in left:
        b = box(d, lx, y, lw, name, meta, desc, fill=fill, h=84)
        boxes.append(b)
        y = b.b + 40
    labels = ["MediaStream", "Float32 blocks", "MessagePort: 2048 samples", "{t, f0, clarity} | gap reason"]
    for a, b, lab in zip(boxes, boxes[1:], labels):
        arrow(d, [(a.cx, a.b), (a.cx, b.y)], lab, at=(a.cx + 10, a.b + 25), anchor="start")
    scr = box(d, lx, y, lw, "Screen", None, "The first trace point appears on the next presentation frame.", fill=WHITE, h=64)
    arrow(d, [(boxes[-1].cx, boxes[-1].b), (scr.cx, scr.y)], "presentation", at=(scr.cx + 10, scr.y - 15), anchor="start")
    # performance.mark noktaları
    for b, mark in ((boxes[2], "vs:capture"), (boxes[3], "vs:pitch"), (boxes[4], "vs:draw")):
        d.label(_num(b.cx - 10), _num(b.b + 25), f"mark {mark}", FS, anchor="end", color=BOUNDARY)
    right = [
        ("PCM accumulator", "[main thread]", "Blocks are collected as Float32 throughout the recording.", TEAL),
        ("WavEncoder", "[main thread]", "Mono, 16-bit PCM WAV; actual sample rate in the header.", TEAL),
        ("UploadQueue", "[tab memory; not persistent]", "WAV and Idempotency-Key are kept for retries only in this tab "
         "(TK-02).", AMBER),
        ("ApiClient", "[openapi-fetch]", "POST /api/v1/attempts (multipart, audio/wav). 201 new, 200 duplicate; "
         "on error retries with the same key.", BLUE),
    ]
    y = boxes[2].y
    rb = []
    for name, meta, desc, fill in right:
        h = max(84, box_height(rw, name, meta, desc))
        b = box(d, rx, y, rw, name, meta, desc, fill=fill, h=h)
        rb.append(b)
        y = b.b + 30
    arrow(d, [(boxes[2].r, boxes[2].cy), (rx, rb[0].cy)], "copy", at=(480, boxes[2].cy - 8))
    for a, b in zip(rb, rb[1:]):
        arrow(d, [(a.cx, a.b), (b.cx, b.y)])
    # gecikme bütçesi
    top = 890
    d.line([(20, top - 22), (920, top - 22)], color="#cfdae7", width=1)
    d.text(20, top, "Latency budget: from audio event to first trace point on screen (estimate)", 17, weight=700)
    x0, scale, by, bh = 40, 2.8, top + 64, 34
    parts = [("Input", "~20", 20, BLUE), ("Window", "42.7", 42.7, TEAL), ("Compute", "<5", 5, AMBER),
             ("rAF", "≤16.7", 16.7, BLUE), ("Presentation", "~33", 33, TEAL)]
    x = x0
    above = {"Input", "Window", "rAF"}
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
    d.text(_num(total_x + 8), by + bh + 26, "total ≈ 120 ms", FS, weight=700)
    lim = x0 + 300 * scale
    d.line([(_num(lim), by - 40), (_num(lim), by + bh + 30)], color=BOUNDARY, width=2.2, dashed=True)
    d.text(_num(lim - 8), by - 26, "NFR-01: p95 ≤ 300 ms", FS, anchor="end", weight=700, color=BOUNDARY)
    d.label(_num((total_x + lim) / 2), by - 8, "margin ≈ 180 ms", FS, anchor="middle", color=MUTED)
    d.line([(_num(total_x), by + bh / 2), (_num(lim), by + bh / 2)], color=MUTED, width=1, dashed=True)
    d.text(20, by + bh + 72, "Input latency is estimated from AudioContext.baseLatency and device information; the "
           "other parts are measured with performance.mark.", FS, color=MUTED)
    d.text(20, by + bh + 94, "The KAB-03 rig also measures the end-to-end time separately on each desktop profile.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A04 · C4 API bileşenleri (altıgen düzen)
# ---------------------------------------------------------------------------

def a04():
    d = Sheet("A04", "C4 component", "Web API components: hexagonal layout",
              "HTTP routers and middleware call the application services; the services use the domain model "
              "and the port interfaces. PostgreSQL, S3, Anthropic and local-template adapters implement the "
              "ports. All dependency arrows point inward, towards the domain model; the domain model is tied "
              "to no framework.", 1000)
    # altıgen çekirdek
    hx0, hx1, ht, hb, a = 245, 685, 120, 960, 60
    cy = (ht + hb) / 2
    d.polygon([(hx0, cy), (hx0 + a, ht), (hx1 - a, ht), (hx1, cy), (hx1 - a, hb), (hx0 + a, hb)], FAINT)
    d.text(hx0 + a + 10, ht + 26, "Application core", 16, weight=700)
    d.text(hx0 + a + 10, ht + 46, "[framework-independent Python]", FS, color=MUTED)
    app = box(d, 320, 190, 300, "Application services", "[Component: use case]", None,
              ["AttemptService", "ReferenceService", "AnalysisService", "ClipService", "ComparisonService",
               "SummaryService", "ExplanationService", "DeletionService"], fill=WHITE, h=250)
    dom = box(d, 320, 490, 300, "Domain model", "[packages/domain-py: domain]", None,
              ["Attempt, Analysis, EvidenceWindow, Measurement, Finding, ReferenceSource/Version",
               "Rules: interval [startMs, endMs), semitone difference, at least three attempts for a trend, ownership"],
              fill=WHITE, h=190)
    prt = box(d, 320, 730, 300, "Ports", "[«interface», packages/domain-py]", None,
              ["AttemptRepository", "ReferenceRepository", "JobQueue", "ObjectStore", "ExplanationProvider",
               "Clock, IdGenerator"], fill=WHITE, h=196)
    # sürücü adaptörler (sol)
    d.text(20, 112, "Driving adapters", 16, weight=700)
    mid = box(d, 20, 130, 210, "Middleware", "[Starlette middleware]", None,
              ["request ID", "session cookie", "Origin check", "Cache-Control: no-store"], fill=TEAL, h=176)
    rtr = box(d, 20, 350, 210, "HTTP routers", "[FastAPI APIRouter]", None,
              ["auth (accounts, session)", "attempts", "references", "analyses", "clips", "comparisons",
               "history"], fill=TEAL, h=230)
    rel(d, [(mid.cx, mid.b), (mid.cx, rtr.y)], "wraps", None)
    rel(d, [(rtr.r, 400), (app.x, 400)], "calls", None, at=(285, 392))
    rel(d, [(app.cx, app.b), (app.cx, dom.y)], "uses", None)
    rel(d, [(app.r - 30, app.b), (app.r - 30, 465), (645, 465), (645, 760), (prt.r, 760)], "uses", None,
        at=(653, 600), anchor="start")
    rel(d, [(prt.cx, prt.y), (prt.cx, dom.b)], "uses types", None)
    # sürülen adaptörler (sağ)
    d.text(720, 112, "Driven adapters", 16, weight=700)
    ad = [
        ("PostgresAdapter", ["[SQLAlchemy 2,", "psycopg 3]"], "AttemptRepository, ReferenceRepository, JobQueue"),
        ("S3 client", "[boto3 → Garage]", "ObjectStore"),
        ("AnthropicAdapter", "[Anthropic SDK]", "ExplanationProvider; json_schema output, 4 s"),
        ("LocalTemplate", "[Jinja template]", "ExplanationProvider; when the external service is unavailable"),
        ("Clock, ID generator", "[stdlib, UUIDv7]", "Clock, IdGenerator"),
    ]
    y = 130
    for name, meta, desc in ad:
        b = box(d, 720, y, 205, name, meta, desc, fill=AMBER if "Anthropic" in name else TEAL,
                h=136 if y == 130 else 104)
        d.link([(b.x, b.cy), (702, b.cy)], dashed=True)
        y = b.b + 26
    d.link([(702, 198), (702, 830), (prt.r, 830)], end="genel", dashed=True)
    d.label(661, 822, "«realize»", FS, anchor="middle")
    legend(d, 20, 760, [(TEAL, "Adapter"), (WHITE, "Core component"), (AMBER, "External service"),
                        ("ilişki", "Dependency"), ("gerçekleştirme", "Implements the port")], w=210)
    d.write()


# ---------------------------------------------------------------------------
# A05 · Sözleşme önce gelen API iş akışı
# ---------------------------------------------------------------------------

def a05():
    d = Sheet("A05", "Activity", "Contract-first API workflow",
              "Changes are made first in contracts/openapi.yaml and checked with Spectral. The web client "
              "types are generated from the contract; the schema exported by the FastAPI application is "
              "checked against the contract with oasdiff, and Schemathesis tests the running API against the "
              "contract. A PR cannot be merged until all gates are green.", 1060)
    lanes = d.swimlanes(20, 96, [225, 225, 225, 225], ["Contract", "Web (apps/web)", "API (services/api)",
                                                       "CI gate"], 950, size=16)
    (l0, c0, r0), (l1, c1, r1), (l2, c2, r2), (l3, c3, r3) = lanes
    bw = 205

    def act(cx, y, *lines, fill=BLUE):
        h = 22 + STEP * len(lines)
        b = Box(_num(cx - bw / 2), y, bw, h)
        d.action(b.x, y, bw, h, *lines, fill=fill, size=FS)
        return b

    d.initial(c0, 150)
    s1 = act(c0, 176, "contracts/openapi.yaml", "change (PR)")
    s2 = act(c0, 270, "Spectral lint:", "operationId, example,", "Problem body")
    arrow(d, [(c0, 158), (c0, s1.y)])
    arrow(d, [(c0, s1.b), (c0, s2.y)])
    fork_y = 380
    d.bar(c0 - 40, c3 + 40, fork_y)
    arrow(d, [(c0, s2.b), (c0, fork_y - 3)])
    s3 = act(c1, 420, "openapi-typescript:", "generates schema.d.ts")
    s5 = act(c2, 420, "FastAPI application,", "Pydantic models")
    s7 = act(c3, 420, "oasdiff breaking:", "main ↔ PR contract", fill=TEAL)
    for c, b in ((c1, s3), (c2, s5), (c3, s7)):
        arrow(d, [(c, fork_y + 3), (c, b.y)])
    s4 = act(c1, 524, "ApiClient", "(openapi-fetch),", "tsc type check")
    s6 = act(c2, 524, "Export schema:", "app.openapi() →", "openapi.json")
    s8 = act(c3, 524, "oasdiff diff:", "contract ↔ exported", "schema", fill=TEAL)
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
    s9 = act(c3, 770, "Schemathesis:", "against the running API", "(Postgres service)", fill=TEAL)
    arrow(d, [(c3, 729), (c3, s9.y)], "[green]", at=(c3 + 10, 752), anchor="start")
    d.decision(c3, 900)
    arrow(d, [(c3, s9.b), (c3, 887)])
    s10 = act(c3, 950, "Merge (squash)", fill=GREEN)
    arrow(d, [(c3, 913), (c3, s10.y)], "[compatible]", at=(c3 + 10, 936), anchor="start")
    d.final(c3, s10.b + 30)
    arrow(d, [(c3, s10.b), (c3, s10.b + 17)])
    red = act(c2, 840, "PR red:", "fix the contract or", "the implementation", fill=RED)
    arrow(d, [(c3 - 19, 716), (c2, 716), (c2, red.y)], ["[breaking diff,", "type error]"], at=(c2 + 8, 750), anchor="start")
    arrow(d, [(c3 - 19, 900), (red.r, 900)], None)
    d.label(_num(c3 - 26), 872, "[response outside", FS, anchor="end")
    d.label(_num(c3 - 26), 892, "schema]", FS, anchor="end")
    d.flow_final(c2, red.b + 34)
    arrow(d, [(c2, red.b), (c2, red.b + 22)])
    note(d, 30, 470, 205, ["A breaking difference is accepted only through a new version (/api/v2). Within /api/v1 "
                           "no field is removed and no optional field is made required."], title="Versioning rule")
    d.write()


# ---------------------------------------------------------------------------
# A06 · Analiz işçisi ve değerlendirme düzeneği
# ---------------------------------------------------------------------------

def a06():
    d = Sheet("A06", "Pipeline", "Analysis worker and evaluation harness",
              "The worker claims jobs from the PostgreSQL queue with SKIP LOCKED, extends the 60-second lease with a "
              "heartbeat, decodes audio with ffmpeg and publishes pitch, pause, rate and alignment measurements as "
              "evidence in a single transaction. The reference melody is extracted once with RMVPE in a separate "
              "preparation job, and the analysis reads it from the reference_track_segments table; the hourly "
              "maintenance loop sweeps timeouts and clears deletions. In the offline evaluation harness, a "
              "processor_version is not released until the KAB-11, KAB-12 and KAB-13 thresholds are passed.", 1030)
    d.text(20, 112, "Production worker (vocalscope-worker, for every job)", 17, weight=700)
    steps = [
        ("1 Claim job", "SELECT … FOR UPDATE SKIP LOCKED; lease_token, lease_until = now + 60 s; heartbeat 20 s"),
        ("2 Decode", "ffmpeg: mono PCM, 16 kHz, 10 ms grid"),
    ]
    b1 = box(d, 20, 130, 440, steps[0][0], None, steps[0][1], fill=BLUE, h=96)
    b2 = box(d, 20, 262, 440, steps[1][0], None, steps[1][1], fill=BLUE, h=76)
    arrow(d, [(b1.cx, b1.b), (b2.cx, b2.y)])
    c1 = box(d, 20, 380, 210, "3a Own recording", None, "librosa 1.0 pYIN pitch, voiced probability", fill=TEAL, h=100)
    c2 = box(d, 250, 380, 210, "3b Reference", None, "ready melody is read from the reference_track_segments table", fill=TEAL, h=100)
    c3 = box(d, 20, 516, 210, "4 Speech", None, "Silero VAD pauses; syllable-nucleus rate (our own code)", fill=TEAL, h=100)
    c4 = box(d, 250, 516, 210, "5 Alignment", None, "key and octave shift, passage alignment with two anchors", fill=TEAL, h=100)
    arrow(d, [(b2.cx - 110, b2.b), (c1.cx, c1.y)])
    arrow(d, [(b2.cx + 110, b2.b), (c2.cx, c2.y)])
    arrow(d, [(c1.cx, c1.b), (c3.cx, c3.y)])
    arrow(d, [(c2.cx, c2.b), (c4.cx, c4.y)])
    arrow(d, [(c3.r, c3.cy), (c4.x, c4.cy)])
    pub = box(d, 20, 656, 440, "6 Evidence publication (single transaction)", None,
              "evidence_windows, measurements, findings are written; if lease_token does not match, the result is discarded.", fill=GREEN, h=96)
    arrow(d, [(c4.cx, c4.b), (c4.cx, pub.y)])
    pitems = ["reference_versions queue", "ffmpeg → RMVPE melody", "[0..1 htdemucs, eval only]",
              "writes: reference_track_segments"]
    ph = box_height(220, "Reference-preparation job", "[separate job, once]", None, pitems, size=16)
    prep = box(d, 486, 370, 220, "Reference-preparation job", "[separate job, once]", None, pitems, fill=WHITE, h=ph,
               valign="top", dashed=True, size=16)
    rel(d, [(prep.x, c2.cy), (c2.r, c2.cy)], None)
    mitems = ["timeout sweeper", "deletion cleanup: all pending deletion tombstones"]
    mh = box_height(220, "Maintenance loop", "[hourly]", None, mitems, size=16)
    box(d, 486, prep.b + 12, 220, "Maintenance loop", "[hourly]", None, mitems, fill=WHITE, h=mh, valign="top", size=16)
    store = box(d, 720, 112, 200, "PostgreSQL 18", None, "queue: analyses, reference_versions, "
                "analysis_reference_inputs", fill=TEAL, shape="db", h=144)
    gar = box(d, 720, 272, 200, "Garage", None, "attempt-audio, reference-audio", fill=TEAL, shape="store", h=86)
    rel(d, [(b1.r, 178), (store.x, 178)], "SQL: claim, heartbeat", None, at=(590, 170))
    rel(d, [(gar.x, 316), (b2.r, 316)], "S3 GET", None, at=(590, 308))
    note(d, 720, 376, 200, ["Another worker directly re-claims a processing row whose lease has expired, with a new "
                            "lease_token; the old worker's publication is discarded.", "Failure: state = failed and a reason code."],
         title="Lease and failure")
    rel(d, [(pub.r, 730), (930, 730), (930, 200), (store.r, 200)], None)
    d.label(820, 722, "COMMIT, state = ready", FS, anchor="middle")
    # değerlendirme düzeneği
    top = 790
    d.line([(20, top - 10), (920, top - 10)], color="#cfdae7", width=1)
    d.text(20, top + 20, "Offline evaluation harness (eval/, for every release candidate)", 17, weight=700)
    y = top + 40
    e1 = box(d, 20, y, 210, "Labelled sets", "[set version]", None,
             ["clean vocals", "accompanied vocals", "speech", "negatives: silence, accompaniment only"], fill=AMBER, h=170)
    e2 = box(d, 255, y, 200, "Runner", None, "Same pipeline; closed set split by person and song. Report is written under eval/reports.", fill=BLUE, h=170)
    e3 = box(d, 480, y, 210, "Metrics", "[mir_eval, own code]", None,
             ["pitch: ≤ 50 cent rate", "pause: ±150 ms matching", "negative false pitch", "parselmouth reference only"],
             fill=BLUE, h=170)
    e4 = box(d, 715, y, 205, "Release decision", None, None,
             ["KAB-11, 12, 13 thresholds", "if passed, processor_version = package version + model SHA-256", "if failed, no release"], fill=GREEN, h=170)
    arrow(d, [(e1.r, e1.cy), (e2.x, e2.cy)])
    arrow(d, [(e2.r, e2.cy), (e3.x, e3.cy)])
    arrow(d, [(e3.r, e3.cy), (e4.x, e4.cy)])
    d.write()

# ---------------------------------------------------------------------------
# A07 · Yedek, geri yükleme ve silme defteri
# ---------------------------------------------------------------------------

def a07():
    d = Sheet("A07", "Backup and deletion", "Backup, restore and deletion ledger",
              "PostgreSQL is backed up with pgBackRest and Garage objects with restic, encrypted, to the remote "
              "Storage Box; the oldest backup is ≤ 28 days old (limit 30 days). The deletion confirmation is written "
              "synchronously to the append-only deletion ledger, which is kept outside the backup set. The restore "
              "drill restores the data in an isolated environment, replays the ledger, verifies, and only then "
              "opens access.", 1090)
    d.text(20, 112, "Backup flow", 17, weight=700)
    pg = box(d, 20, 130, 200, "PostgreSQL 18", None, "pg_data, WAL", shape="db", h=100)
    ga = box(d, 20, 262, 200, "Garage", None, "garage_meta, garage_data", shape="store", h=90)
    de = box(d, 20, 384, 200, "DeletionService", "[API]", "deletion confirmation (COMMIT)", fill=BLUE, h=96)
    t1 = box(d, 270, 120, 330, "pgBackRest 2.60", None, None,
             ["WAL archive continuous, archive_timeout 60 s", "full: Sunday 02:30; diff: other days 02:30",
              "retention-full-type=time, 21 d → oldest ≤ 28 d", "repo AES-256 encrypted"], fill=TEAL, h=152)
    t2 = box(d, 270, 290, 330, "restic", None, None,
             ["daily 03:30 snapshot (read-only)", "forget --keep-within 28d --prune", "repo encrypted"],
             fill=TEAL, h=104)
    t3 = box(d, 270, 412, 330, "Deletion ledger", "[deletion-ledger.jsonl, append-only]", None,
             ["row appended before COMMIT, fsync", "only ID and time; no content", "immediately appended to the remote copy"],
             fill=AMBER, h=124)
    sb = box(d, 680, 120, 240, "Remote backup store", "[Hetzner Storage Box, SFTP :23]", None, fill=AMBER,
             shape="ext", h=416, valign="top")
    for y, name, desc in ((200, "/pgbackrest", "repo1"), (310, "/restic", "object store"),
                          (420, "/ledger", "outside the backup set")):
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
    d.text(20, top + 8, "Deletion clock (from confirmation)", 17, weight=700)
    x0, day = 170, 24
    axis_y = top + 140
    d.link([(x0, axis_y), (x0 + 31 * day, axis_y)], end="ok")
    for g in (0, 1, 7, 14, 21, 28, 30):
        x = x0 + g * day
        d.line([(x, axis_y - 5), (x, axis_y + 5)], width=1.4)
        if g != 1:
            d.text(x, axis_y + 24, "t0" if g == 0 else f"{g} d", FS, anchor="middle")
    d.text(20, top + 58, "Active store", FS, weight=700)
    d.rect(x0, top + 44, day, 20, RED, width=1.2)
    d.line([(x0 + day, top + 36), (x0 + day, top + 72)], color=BOUNDARY, width=2.2)
    d.text(x0 + day + 10, top + 59, "active_due_at = requested_at + 24 hours (warning threshold); hourly cleanup", FS)
    d.text(20, top + 104, "Backups", FS, weight=700)
    d.rect(x0, top + 90, 28 * day, 20, AMBER, width=1.2)
    d.rect(x0 + 28 * day, top + 90, 2 * day, 20, "none", width=1.2, dashed=True)
    d.text(x0 + 10, top + 105, "stays in backup; inaccessible, the ledger is reapplied on restore", FS)
    d.text(20, top + 190, "t0 = requested_at: access is cut at once; deletion_tombstones and the ledger row are written.",
           FS, color=MUTED)
    d.text(20, top + 212, "Hourly cleanup deletes the objects and rows of all pending tombstones (active_erased_at); "
           "warning if active_due_at passes.", FS, color=MUTED)
    d.text(20, top + 234, "Oldest backup ≤ 28 days (limit 30 days): backup_erased_at is written when the last copy expires.",
           FS, color=MUTED)
    # geri yükleme tatbikatı
    top = 862
    d.line([(20, top - 20), (920, top - 20)], color="#cfdae7", width=1)
    d.text(20, top + 8, "Restore drill (monthly and at U24)", 17, weight=700)
    steps = [
        ("1 Isolation", "separate compose project; external traffic and Anthropic off"),
        ("2 Restore", "pgbackrest restore; restic restore → Garage"),
        ("3 Replay ledger", "deletions and summary invalidations after the backup time"),
        ("4 Verify", "counts; deleted IDs 404; sample clip (KAB-17)"),
        ("5 Open access", "Caddy routing; result is written to the runbook"),
    ]
    xs = [20 + i * 182 for i in range(5)]
    bs = []
    for x, (name, desc) in zip(xs, steps):
        bs.append(box(d, x, top + 30, 164, name, None, desc, fill=GREEN if name.startswith("5") else BLUE, h=150,
                      size=16))
    for a, b in zip(bs, bs[1:]):
        arrow(d, [(a.r, a.cy), (b.x, b.cy)])
    d.text(20, top + 214, "Because the ledger is kept outside the backup set, a record returning from an old backup is "
           "deleted again before access is opened.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A08 · Docker Compose topolojisi
# ---------------------------------------------------------------------------

def _svc(d, x, y, w, h, name, image, items, fill=TEAL):
    return box(d, x, y, w, name, f"[{image}]", None, items, fill=fill, h=h, size=16, valign="top", pad=10)


def a08():
    d = Sheet("A08", "Deployment", "Docker Compose topology: single VPS",
              "On a single Hetzner VPS, Docker Compose sets up three networks: the edge network holds Caddy, the "
              "API and Grafana; the internal network, closed to the outside, holds the API, worker, PostgreSQL, "
              "Garage, backup job and monitoring stack; the egress network for external connections holds the API "
              "(Anthropic only), Grafana and the backup job. Only Caddy's ports 80 and 443 are open to the "
              "outside; staging runs on the same machine as a separate compose project with its own network and "
              "volumes.", 1100)
    d.text(918, 106, "Internet: HTTPS 443, HTTP 80 → 443", FS, anchor="end", weight=700)
    d.node3d(20, 134, 885, 952, "Hetzner Cloud CPX42 · 8 vCPU (shared) / 16 GB · Ubuntu 26.04 LTS · Finland")
    d.text(32, 200, "UFW: 22/tcp key only · 80/tcp · 443/tcp+udp · others closed · Docker Engine 29, "
           "Compose v5", FS, color=MUTED)
    d.text(32, 228, "Compose project: vocalscope", 16, weight=700)
    cad = _svc(d, 620, 244, 260, 126, "caddy", "caddy:2.11 + ratelimit",
               ["published: 80, 443/tcp, 443/udp", "vol: caddy_data, web_dist (ro)", "<domain>, ops.<domain>"])
    d.link([(820, 114), (820, cad.y)], end="ok")
    edge_y, int_y, egr_y = 404, 640, 852
    d.line([(40, edge_y), (880, edge_y)], color=LINE, width=4)
    d.label(48, edge_y - 10, "network: edge", FS, anchor="start", weight=700)
    d.line([(40, int_y), (880, int_y)], color=LINE, width=4)
    d.label(48, int_y - 10, "network: internal (internal: true)", FS, anchor="start", weight=700)
    d.line([(30, egr_y), (900, egr_y)], color=BOUNDARY, width=4)
    d.label(48, egr_y - 10, "network: egress (outbound HTTPS, SFTP)", FS, anchor="start", weight=700, color=BOUNDARY)
    d.line([(cad.cx, cad.b), (cad.cx, edge_y)], width=2)
    api = _svc(d, 40, 436, 250, 172, "api", "ghcr.io/…/api@sha256",
               ["internal port 8000, not published", "health: GET /healthz", "volume: ledger (append-only)",
                "egress: Anthropic HTTPS only", "depends_on: migrate done"])
    d.line([(api.cx, edge_y), (api.cx, api.y)], width=2)
    d.line([(api.cx, api.b), (api.cx, int_y)], width=2)
    d.line([(api.x, 590), (30, 590), (30, egr_y)], width=2, color=BOUNDARY)
    mig = _svc(d, 310, 436, 200, 172, "migrate", "api image, one-shot",
               ["alembic upgrade head", "restart: \"no\"", "runs first on deploy"], fill=WHITE)
    d.line([(mig.cx, mig.b), (mig.cx, int_y)], width=2)
    # ops profili
    boundary(d, 525, 418, 365, 214, "profile: ops", top=True)
    pro = _svc(d, 538, 450, 160, 84, "prometheus", "prometheus v3", ["prom_data, 15 d"], fill=BLUE)
    gra = _svc(d, 715, 450, 160, 84, "grafana", "grafana", ["login required"], fill=BLUE)
    lok = _svc(d, 538, 542, 160, 84, "loki", "loki 3.x", ["loki_data, 14 d"], fill=BLUE)
    allo = _svc(d, 715, 542, 160, 84, "alloy", "grafana/alloy", ["logs + OTLP"], fill=BLUE)
    d.line([(gra.x + 30, edge_y), (gra.x + 30, gra.y)], width=2)
    d.line([(707, 632), (707, int_y)], width=2)
    d.line([(gra.r, 480), (900, 480), (900, egr_y)], width=2, color=BOUNDARY)
    services = [
        ("worker", "ghcr.io/…/worker@sha256", ["no ports", "limit: 4 CPU, 6 GB", "health: heartbeat < 60 s"]),
        ("postgres", "postgres:18", ["5432 internal only", "volume: pg_data", "health: pg_isready"]),
        ("garage", "dxflrs/garage:v2", ["S3 3900 internal only", "volume: garage_meta, garage_data", "health: :3903/health"]),
        ("backup", "pgBackRest + restic", ["supercronic scheduler", "volume: ledger (ro)", "egress: SFTP :23"]),
    ]
    for i, (name, image, items) in enumerate(services):
        x = 46 + i * 211
        b = _svc(d, x, 676, 196, 150, name, image, items)
        d.line([(b.cx, int_y), (b.cx, b.y)], width=2)
        if name == "backup":
            d.line([(b.cx, b.b), (b.cx, egr_y)], width=2, color=BOUNDARY)
    notes = ["worker: hourly maintenance loop (cleanup + timeout sweeper); the ops profile also includes node- and "
             "postgres-exporter.",
             "api appends to the deletion ledger (deletion-ledger.jsonl); backup mounts it read-only "
             "and uploads it.",
             "Containers run as a non-root user with a read-only root filesystem; volumes are named Docker "
             "volumes."]
    for i, v in enumerate(notes):
        d.text(40, 884 + i * 22, v, FS, color=MUTED)
    box(d, 40, 950, 850, "Compose project: vocalscope-staging", "[staging.<domain>]", None,
        ["same image digests; networks stg_edge, stg_internal, stg_egress; volumes stg_pg_data, stg_garage_data",
         "Caddy is also attached to the stg_edge network and forwards staging.<domain> requests to the staging API",
         "no ops profile; worker limit 1 CPU, 2 GB; synthetic data only"],
        fill=FAINT, h=124, valign="top", dashed=True, size=16)
    d.write()


# ---------------------------------------------------------------------------
# A09 · Ortamlar ve yükseltme
# ---------------------------------------------------------------------------

def a09():
    d = Sheet("A09", "Environments", "Environments and promotion path",
              "Code is developed locally with devcontainer and docker compose, and every PR is tested in a "
              "temporary CI environment. The immutable image digest that CI builds once is promoted to staging "
              "when main is merged, and to production on a v* tag with manual approval. Configuration lives in "
              "environment files; secrets are kept encrypted with SOPS and age.", 860)
    envs = [
        ("Local", ["[devcontainer,", "docker compose]"], ["seed data", "Garage or filesystem adapter",
                                                     "Anthropic off: LocalTemplate", "image built locally"], BLUE),
        ("CI (temporary)", "[GitHub Actions]", ["services: postgres:18", "from scratch for every PR", "image built once",
                                             "secrets: GitHub Secrets"], TEAL),
        ("Staging", "[same VPS, own project]", ["automatic on merge to main", "synthetic data only", "staging.<domain>",
                                               "Anthropic test key"], TEAL),
        ("Production", "[same VPS, main project]", ["v* tag + manual approval", "real user data", "<domain>",
                                                 "rollback: previous digest"], GREEN),
    ]
    xs = [20 + i * 240 for i in range(4)]
    bs = []
    for x, (name, meta, items, fill) in zip(xs, envs):
        bs.append(box(d, x, 150, 180, name, meta, None, items, fill=fill, h=240, valign="top", size=18))
    labels = ["git push, PR →", "merge to main →", "v* tag + approval →"]
    for a, b, lab in zip(bs, bs[1:], labels):
        arrow(d, [(a.r, 300), (b.x, 300)])
        d.text(_num((a.r + b.x) / 2), 132, lab, FS, anchor="middle", weight=700, color=MUTED)
    # imaj özeti bandı
    y = 430
    d.rect(260, y, 660, 92, BLUE, radius=10)
    d.text(278, y + 28, "Immutable image digest (GHCR)", 17, weight=700)
    d.text(278, y + 54, "ghcr.io/<organisation>/vocalscope-api@sha256:… and vocalscope-worker@sha256:…", FS)
    d.text(278, y + 76, "Staging and production do not rebuild; they pull the same digest.", FS)
    for b in bs[1:]:
        d.link([(b.cx, b.b), (b.cx, y)], end="ok", dashed=True)
    # yapılandırma bandı
    y = 570
    d.text(20, y, "Configuration and secrets", 17, weight=700)
    cfg = [
        ("Environment file", "infra/env/<environment>.env: non-secret settings (domain, limits, feature flags)"),
        ("Encrypted secrets", "infra/secrets/<environment>.sops.yaml: SOPS + age; separate age key per environment"),
        ("At deploy", "sops -d → tmpfs; docker compose --env-file; the secret never enters the image or the log"),
    ]
    for i, (name, desc) in enumerate(cfg):
        box(d, 20 + i * 305, y + 20, 290, name, None, desc, fill=AMBER if i == 1 else WHITE, h=120, size=16)
    note(d, 20, y + 170, 900, ["The same configuration schema is validated in every environment (pydantic-settings); "
                               "a missing or extra key stops the application from starting. The production age key "
                               "is kept only on the VPS and in the password managers of the two team members."], title="Rule")
    d.write()


# ---------------------------------------------------------------------------
# A10 · Güvenlik katmanları
# ---------------------------------------------------------------------------

def a10():
    d = Sheet("A10", "Security", "Security layers",
              "Defence is built in six layers: supply chain, edge, application, data, host and the external "
              "language-model boundary. Each layer carries its own checks; for example, ownership is re-checked on "
              "every request and every Range chunk, and a resource belonging to someone else is answered with 404. "
              "Only allow-listed numeric fields go to the external explanation service, and the response is "
              "validated against the schema.", 840)
    layers = [
        ("Edge", "Caddy 2.11", BLUE, [
            "TLS 1.3, HSTS (max-age 1 year)", "CSP: default-src 'self'", "Permissions-Policy: microphone=(self)",
            "rate limit: sign-in and recording", "X-Content-Type-Options: nosniff", "request body size limit"]),
        ("Application", "FastAPI", TEAL, [
            "cookie __Host-vocalscope_session", "HttpOnly, Secure, SameSite=Lax", "Origin check on state changes",
            "Argon2id password hash", "ownership on every request and Range chunk", "foreign resource: 404, same body",
            "Cache-Control: no-store", "session: 7 d idle, 30 d absolute"]),
        ("Data", "PostgreSQL, Garage", AMBER, [
            "private buckets; no public URL", "audio flows only through the API", "DB roles: api, worker, migrate",
            "least privilege; migrate DDL only", "backup encrypted on client (AES-256)", "repo key stored apart from backup"]),
        ("Host", "Ubuntu 26.04", WHITE, [
            "UFW: 22, 80, 443", "SSH key only; password off", "fail2ban (sshd)", "unattended-upgrades",
            "containers as non-root user", "read-only root filesystem"]),
        ("Supply chain", "GitHub", WHITE, [
            "Actions pinned by full commit SHA", "Dependabot updates", "Trivy image and file scan",
            "pip-audit, pnpm audit", "GHCR image cosign-signed, by digest", "CODEOWNERS + required review"]),
        ("External LLM", "Anthropic API", RED, [
            "allow-list: numeric measurements only", "no audio, identity or free text sent", "json_schema output validation",
            "4 s time limit → LocalTemplate", "key only on the server", "when off, external requests = 0"]),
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
    d.text(20, y + 16, "Reading: an upper layer does not replace a lower one; if one layer is bypassed, the next still protects the record.",
           FS, color=MUTED)
    d.write()

# ---------------------------------------------------------------------------
# A11 · Gözlemlenebilirlik
# ---------------------------------------------------------------------------

def a11():
    d = Sheet("A11", "Observability", "Observability: metrics, logs and alerts",
              "The API and worker write JSON logs with structlog and expose OpenTelemetry metrics at /metrics. "
              "Alloy ships container logs to Loki, Prometheus scrapes metrics every 15 seconds, and Grafana runs "
              "the dashboards and alert rules. Uptime Kuma, outside the VPS, independently checks the domain and "
              "certificate; logs contain no audio, free text or plain identifiers.", 1040)
    d.text(20, 112, "Sources", 16, weight=700)
    src = [
        ("api", "[FastAPI]", "structlog JSON, /metrics"),
        ("worker", "[Python 3.14]", "structlog JSON, :9100"),
        ("caddy", "[Caddy 2.11]", "access log, :2019"),
        ("garage", "[Garage 2.x]", "/metrics :3903"),
        ("exporters", "[ops profile]", "node, postgres"),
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
    alloy = box(d, 330, 126, 220, "Alloy", "[grafana/alloy]", "Reads Docker logs, labels, masks",
                fill=BLUE, h=104)
    loki = box(d, 330, 270, 220, "Loki 3.x", "[loki_data, 14 d]", "log store", fill=BLUE, shape="db", h=110)
    prom = box(d, 330, 420, 220, "Prometheus 3", "[prom_data, 15 d]", "15 s scrape; recording rules",
               fill=BLUE, shape="db", h=120)
    arrow(d, [(bus, 160), (alloy.x, 160)], "stdout", at=(296, 152))
    arrow(d, [(alloy.cx, alloy.b), (alloy.cx, loki.y)], "push", at=(alloy.cx + 8, 255), anchor="start")
    arrow(d, [(prom.x, 480), (bus, 480)], "scrapes", at=(296, 472))
    gra = box(d, 640, 126, 280, "Grafana", "[ops.<domain>, login required]", None,
              ["dashboard: service (rate, errors, duration)", "dashboard: queue and worker", "dashboard: host and backup",
               "alert rules (below)"], fill=BLUE, h=170)
    arrow(d, [(gra.x, 220), (605, 220), (605, 325), (loki.r, 325)], "LogQL", at=(577, 317))
    arrow(d, [(gra.x, 270), (620, 270), (620, 480), (prom.r, 480)], "PromQL", at=(585, 472))
    hook = box(d, 700, 340, 220, "Team notification", "[webhook]", "chat channel; no e-mail", fill=WHITE, h=96)
    arrow(d, [(gra.cx + 60, gra.b), (gra.cx + 60, hook.y)], "alert", at=(gra.cx + 68, 322), anchor="start")
    kuma = box(d, 700, 470, 220, "Uptime Kuma 2", "[outside the VPS]", "HTTPS + certificate, 60 s",
               fill=AMBER, shape="ext", h=96)
    arrow(d, [(kuma.cx, kuma.y), (kuma.cx, hook.b)], None)
    # ölçümler ve uyarılar
    top = 600
    d.line([(20, top - 16), (920, top - 16)], color="#cfdae7", width=1)
    box(d, 20, top, 440, "Key metrics", None, None,
        ["http_request_duration_seconds (p95, by route template)", "analysis_queue_depth, age of oldest pending job",
         "lease_takeovers_total, publish_discards_total", "explanation_fallback_total (LocalTemplate)",
         "backup_last_success_timestamp_seconds", "node_filesystem_avail_bytes"], fill=WHITE, h=196, valign="top")
    box(d, 480, top, 440, "Alert rules", None, None,
        ["queue depth > 20, 10 min", "5xx rate > 2%, 5 min", "disk usage > 80%",
         "last successful backup > 26 hours", "certificate expiry < 14 days (Uptime Kuma)", "lease takeover increase, 15 min"],
        fill=WHITE, h=196, valign="top")
    note(d, 20, top + 218, 440, ["Logs contain no audio, free text, e-mail or plain identifiers; identifiers are "
                                 "masked with a shortened digest. There is no trace store; trace_id and request_id "
                                 "correlate entries in the log. Browser latency is not collected in production; it is "
                                 "measured in the KAB-03 rig."],
         title="Privacy")
    box(d, 480, top + 218, 440, "Runbooks (docs/runbooks)", None, None,
        ["queue backlog", "backup stale or failed", "disk filling up", "certificate not renewed",
         "Anthropic outage", "restore"], fill=FAINT, h=196, valign="top")
    d.write()


# ---------------------------------------------------------------------------
# A12 · Monorepo yapısı
# ---------------------------------------------------------------------------

def _tree(d, x, y, entries, *, step=24, indent=24, name_w=None):
    """Folder tree. ``entries``: [(depth, name, description)]. Returns the final y."""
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
    # connector lines: a horizontal tick from the parent folder for each child row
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
    d = Sheet("A12", "Repository", "Monorepo structure",
              "A single repository versions the web application, API, worker, shared domain package, contracts, "
              "infrastructure, evaluation harness and reports together. The contracts under contracts/ are the "
              "single source; the web client takes its types from there, and the API takes its schema checks.", 840)
    left = [
        (0, "apps/web/", "React 19.3 + Vite 8"),
        (1, "src/routes/", "pages (React Router 8)"),
        (1, "src/audio/", "CaptureWorklet, PitchWorker"),
        (1, "src/api/", "ApiClient, schema.d.ts"),
        (1, "tests/", "vitest, Playwright"),
        (0, "services/api/", "FastAPI, Python 3.14"),
        (1, "app/http/", "routers, middleware"),
        (1, "app/application/", "use case services"),
        (1, "app/adapters/", "Postgres, S3, Anthropic"),
        (1, "migrations/", "Alembic"),
        (1, "tests/", "pytest"),
        (0, "services/worker/", "vocalscope-worker"),
        (1, "pipeline/", "job claiming, publication"),
        (1, "measurement/", "pYIN, RMVPE, VAD"),
        (1, "alignment/", "key, anchor alignment"),
        (1, "tests/", "pytest"),
        (0, "packages/domain-py/", "shared by api and worker"),
        (1, "domain/", "entities, rules"),
        (1, "ports/", "AttemptRepository, JobQueue …"),
    ]
    right = [
        (0, "contracts/", "single source"),
        (1, "openapi.yaml", "/api/v1"),
        (1, "veri-modeli.sql", "18 tables"),
        (0, "infra/", "deployment"),
        (1, "compose/", "prod, staging, ops"),
        (1, "caddy/", "Caddyfile"),
        (1, "backup/", "pgBackRest, restic"),
        (1, "ops/", "Prometheus, Grafana, Loki"),
        (1, "env/, secrets/", "SOPS + age"),
        (0, "eval/", "evaluation"),
        (1, "sets/", "labelled set manifests"),
        (1, "harness/", "runner, metrics"),
        (1, "reports/", "release reports"),
        (0, "docs/", "reports, runbooks"),
        (0, ".github/", ""),
        (1, "workflows/", "pr, main, release"),
        (1, "CODEOWNERS", "required review"),
        (0, "tools/", "figure and report generators"),
    ]
    d.rect(20, 100, 440, 500, FAINT, radius=10, width=1.2)
    d.rect(480, 100, 440, 500, FAINT, radius=10, width=1.2)
    end = _tree(d, 36, 130, left)
    _tree(d, 496, 130, right)
    box(d, 20, 630, 440, "Rule: dependency direction", None, None,
        ["apps/web → contracts (generated types)", "services/api → packages/domain-py, contracts",
         "services/worker → packages/domain-py", "domain-py imports no framework (import-linter)"],
        fill=WHITE, h=150, valign="top")
    box(d, 480, 630, 440, "Tools", None, None,
        ["pnpm 12 workspace (apps/*)", "uv workspace (services/*, packages/*)", "Node 26 LTS, Python 3.14",
         "single root: Makefile and .devcontainer/"], fill=WHITE, h=150, valign="top")
    d.text(20, 816, "Folder names are code identifiers. Reports stay under docs/, figure sources under "
           "tools/.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A13 · Dal ve sürüm akışı
# ---------------------------------------------------------------------------

def a13():
    d = Sheet("A13", "Release flow", "Branch and release flow (trunk-based)",
              "main is the single protected trunk; short-lived feature branches are squash-merged after a PR, "
              "the other member's approval and green CI, and every merge goes to staging. A vMAJOR.MINOR.PATCH "
              "tag goes to production after manual approval; a hotfix is made on a branch opened from the tag and "
              "carried back to main.", 760)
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
    note(d, 560, 110, 360, ["PR: the other member's approval + all CI checks green.",
                            "Squash title is a Conventional Commit: feat(IS-02): live trace gap reason"],
         title="Merge condition")
    # alt bant: olaylar
    y = 560
    d.line([(20, y - 16), (920, y - 16)], color="#cfdae7", width=1)
    events = [
        ("Every merge", "main image to GHCR and to staging automatically", TEAL),
        ("v* tag", "manual approval → production; same image digest", GREEN),
        ("Release notes", "from commit titles with git-cliff", WHITE),
        ("Hotfix", "branch from tag, PATCH increases, carried to main", RED),
    ]
    for i, (name, desc, fill) in enumerate(events):
        box(d, 20 + i * 228, y, 212, name, None, desc, fill=fill, h=96, size=16)
    d.text(20, y + 136, "Branches live at most two days; long work enters main piece by piece behind a feature flag.",
           FS, color=MUTED)
    d.text(20, y + 158, "Direct push to main, force push and unsigned tags are disabled.", FS, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A14 · CI/CD hattı
# ---------------------------------------------------------------------------

def a14():
    d = Sheet("A14", "CI/CD", "CI/CD pipeline and quality gates",
              "On every PR, the lint, unit, contract, migration, end-to-end, security and image-build jobs run in "
              "parallel, and all are required status checks. A merge to main pushes the image to GHCR by digest, "
              "deploys to staging over SSH and runs a smoke test. After manual approval, a v* tag promotes the same "
              "digest to production; if the health check fails, it rolls back automatically to the previous "
              "digest.", 900)
    cols = [(20, "On PR open", BLUE), (330, "On merge to main", TEAL), (640, "On v* tag", GREEN)]
    for x, title, fill in cols:
        d.rect(x, 96, 280, 40, fill, radius=8)
        d.text(x + 140, 122, title, 17, anchor="middle", weight=700)
    pr = [
        ("lint", "ruff, mypy, eslint, tsc"),
        ("unit", "pytest, vitest"),
        ("contract", "Spectral, oasdiff, Schemathesis"),
        ("migration", "alembic upgrade/downgrade, postgres:18"),
        ("end-to-end", "Playwright + axe; Chromium, WebKit"),
        ("security", "Trivy fs, pip-audit, pnpm audit"),
        ("image build", "api, worker; no push"),
    ]
    y = 160
    for name, tools in pr:
        box(d, 40, y, 260, name, None, tools, fill=WHITE, h=70, size=16)
        y += 84
    d.line([(30, 160), (30, y - 14)], width=2)
    d.text(36, y + 12, "parallel; all required", FS, color=MUTED)
    gate = box(d, 20, y + 30, 280, "Gate: merge", None, "7 checks green + the other member's approval", fill=AMBER, h=84)
    main = [
        ("push image", ["GHCR, cosign signature;", "digest recorded"]),
        ("staging deployment", ["SSH: docker compose pull;", "up -d --wait"]),
        ("smoke test", "Playwright @smoke, staging.<domain>"),
    ]
    y2 = 160
    prev = None
    for name, tools in main:
        b = box(d, 350, y2, 260, name, None, tools, fill=WHITE, h=84, size=16)
        if prev:
            arrow(d, [(prev.cx, prev.b), (b.cx, b.y)])
        prev = b
        y2 += 116
    box(d, 330, y2 + 10, 280, "Gate: staging green", None, "no tag if the smoke test fails", fill=AMBER, h=84)
    arrow(d, [(prev.cx, prev.b), (prev.cx, y2 + 10)])
    tag = [
        ("manual approval", "GitHub Environment production; approved by the other member"),
        ("migration", "migrate job; expand-contract compatible schema"),
        ("production deployment", ["same digest;", "up -d --wait"]),
        ("health check", "/healthz and smoke test, 5 min"),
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
    ok = box(d, 660, y3 + 60, 120, "release notes", None, None, fill=GREEN, h=56, size=16)
    rb = box(d, 800, y3 + 60, 120, "rollback", None, None, fill=RED, h=56, size=16)
    arrow(d, [(771, y3 + 6), (720, y3 + 6), (720, ok.y)], "[green]", at=(712, y3 + 40), anchor="end")
    arrow(d, [(809, y3 + 6), (860, y3 + 6), (860, rb.y)], "[failure]", at=(868, y3 + 40), anchor="start")
    note(d, 640, y3 + 140, 280, ["Rollback restarts the previous image digest; with the expand-contract rule the "
                                 "schema stays compatible with the old version."], title="Automatic rollback")
    d.line([(315, 146), (315, 880)], color="#cfdae7", width=1)
    d.line([(625, 146), (625, 880)], color="#cfdae7", width=1)
    arrow(d, [(300, 116), (330, 116)])
    arrow(d, [(610, 116), (640, 116)])
    note(d, 330, y2 + 130, 280, ["All actions are pinned by full commit SHA; Dependabot opens the updates. "
                                 "Secrets live in GitHub Environments, separate for each environment."], title="Supply chain")
    d.write()


# ---------------------------------------------------------------------------
# A15 · Test piramidi ve kabul eşlemesi
# ---------------------------------------------------------------------------

def a15():
    d = Sheet("A15", "Test", "Test pyramid and acceptance mapping",
              "Tests are built on eight levels, from fast and numerous unit tests up to human observation. Each "
              "level works with its own tools, and every acceptance criterion from KAB-01 to KAB-26 is tied to at "
              "least one level; for example, live latency is tested in the KAB-03 performance rig, and audio "
              "measurement accuracy (KAB-11, 12 and 13) in the worker component evaluation.", 1000)
    levels = [
        ("Human", "device matrix, 6 + 6 participants, explanation reading, hand-over records",
         "KAB-07, 22, 23, 26", WHITE),
        ("Operations", "restore drill, schema comparison, domain-name smoke test", "KAB-17, 24, 25", WHITE),
        ("Performance", "live latency rig (screen capture), playback drift measurement", "KAB-03, 06", AMBER),
        ("End-to-end UI", "Playwright + axe-core; Chromium, WebKit", "KAB-01, 02, 06, 08, 10, 21", AMBER),
        ("Worker component", "eval harness, mir_eval, labelled closed sets", "KAB-04, 05, 11, 12, 13", TEAL),
        ("Contract", "Spectral, oasdiff, Schemathesis", "KAB-16", TEAL),
        ("Integration", "pytest + real PostgreSQL 18; queue lease, Idempotency-Key, fake Anthropic",
         "KAB-02, 09, 14, 15, 18, 19, 20", BLUE),
        ("Unit", "pytest + Hypothesis, vitest; interval [startMs, endMs), semitone, trend rules",
         "feeds the rules", BLUE),
    ]
    y, rh, cx = 110, 106, 192
    d.text(20, 102, "few, slow, costly ↑", FS, color=MUTED)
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
    d.text(20, y + 16, "many, fast, cheap ↓", FS, color=MUTED)
    d.text(390, y + 16, "Each KAB is covered at least once; see the KAB table in the work plan.", FS,
           color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# A16 · Uygulama takvimi
# ---------------------------------------------------------------------------

def a16():
    d = Sheet("A16", "Schedule", "Implementation schedule: U0–U30",
              "The hand-over record of the three course reports (IS-00, KAB-26) is a precondition; at U0 a walking "
              "skeleton runs on the domain name. Work proceeds in order from IS-01 to IS-04, IS-05 and IS-06 run in "
              "parallel after IS-04, IS-07 ends at U29 and IS-08 at U30. Arrows show the dependencies in the work "
              "plan.", 910)
    x0, ppd, top = 330, 18.4, 120
    xu = lambda u: _num(x0 + u * ppd)
    rows = [
        ("IS-00", "three-report hand-over", "Report · KAB-26", None, None),
        ("U0", "walking skeleton on domain", "Release", 0, 0),
        ("IS-01", "recording, consent, ownership", "Application · ← IS-00", 1, 4),
        ("IS-02", "live trace, speech metrics", "Audio measurement · ← IS-01", 5, 9),
        ("IS-03", "reference and alignment", "Audio measurement · ← IS-01, 02", 10, 14),
        ("IS-04", "clip, explanation, versions", "Analysis · ← IS-02, 03", 15, 19),
        ("IS-06", "external request limit, outage", "Analysis · ← IS-04", 20, 23),
        ("IS-05", "comparison, history, deletion", "Data · ← IS-01, 04", 20, 24),
        ("IS-07", "accessibility, human testing", "Verification · ← IS-05, 06", 25, 29),
        ("IS-08", "schema and go-live", "Release · ← IS-05, 06, 07", 30, 30),
    ]
    rh = 58
    # eksen
    for u in range(0, 31):
        x = xu(u)
        major = u % 5 == 0
        d.line([(x, top - 4), (x, top + rh * len(rows))], color="#dde6f0" if not major else "#b9c7d8", width=1)
        if major:
            d.text(_num(x + ppd / 2), top - 12, f"U{u}", FS, anchor="middle", weight=700)
    d.text(_num(x0 - 34), top - 12, "before", FS, anchor="middle", color=MUTED)
    fills = {"Application": BLUE, "Audio measurement": TEAL, "Analysis": AMBER, "Data": GREEN, "Verification": WHITE,
             "Release": BLUE, "Report": WHITE}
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
    d.label(_num(xu(20) - 12), _num(y5 + 5), "U24 restore", FS, anchor="end", color=BOUNDARY)
    yb = top + len(rows) * rh + 34
    d.text(20, yb, "Note: the KAB-17 backup-erasure record arises when the oldest backup is ≤ 28 days old (limit 30 days); acceptance stays open until then.",
           FS, color=MUTED)
    d.text(20, yb + 22, "IS-05 and IS-06 run in parallel once the shared measurement chain is ready. Roles follow "
           "the work plan.", FS, color=MUTED)
    legend(d, 20, yb + 46, [(BLUE, "Application / release"), (TEAL, "Audio measurement"), (AMBER, "Analysis")], title="Role")
    legend(d, 260, yb + 46, [(GREEN, "Data"), (WHITE, "Verification"), (INK, "Precondition (hand-over)")], title="Role")
    d.write()


FIGURES = {f"A{i:02d}": globals()[f"a{i:02d}"] for i in range(1, 17)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generates the VocalScope architecture SVG figures.")
    parser.add_argument("--only", help="comma-separated figure codes, e.g. A03,A08")
    parser.add_argument("--out", help="output folder (default docs/mimari/sekiller)")
    parser.add_argument("--strict", action="store_true", help="exit non-zero on any lint warning")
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
            parser.error(f"unknown figure code: {', '.join(unknown)} (known: {', '.join(codes)})")
        codes = [c for c in codes if c in wanted]
    core.set_target(args.out or OUT)
    core.set_strict(args.strict)
    core.reset_lint()
    for code in codes:
        FIGURES[code]()
    for code, w, h, px, pt in REPORT:
        print(f"{code}: viewBox {w}×{h}, smallest text {px} px → {pt:.2f} pt")
    count = core.lint_warning_count()
    if count:
        print(f"{len(codes)} figures generated, {count} lint warnings.", file=sys.stderr)
        if args.strict:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
