"""Yapı şekilleri: sınıf (04, 04b, 04c), nesne (05), paket (06), bileşen (07), birleşik yapı (08),
dağıtım (09), profil (10).

Sınıf şekillerinde öznitelik adları ``veri-modeli.sql`` sütunlarının camelCase karşılığıdır.
İlişki ucu olarak çizilen yabancı anahtar sütunları ayrıca öznitelik olarak yazılmaz; ``ownerId``
her satırda tekrar ettiği için yazılır. Yoğun şekiller 14 px yazı kullanır: dikey 900 × 1180
sayfada 7,57 pt, yatay 1240 × 700 sayfada 8,48 pt basılır.
"""

from .core import Diagram, MUTED, WHITE, BLUE, TEAL, AMBER, INK, text_width, line_step

S = 14          # yoğun şekillerde öznitelik ve etiket boyu
FAINT = "#f4f8fd"


# ---------------------------------------------------------------------------
# Yerel yardımcılar
# ---------------------------------------------------------------------------

class Box:
    """Çizilmiş bir kutunun ölçüsü ve kenar noktaları."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def r(self):
        return self.x + self.w

    @property
    def b(self):
        return self.y + self.h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def top(self, dx=None):
        return (self.cx if dx is None else self.x + dx, self.y)

    def bottom(self, dx=None):
        return (self.cx if dx is None else self.x + dx, self.b)

    def left(self, dy=None):
        return (self.x, self.cy if dy is None else self.y + dy)

    def right(self, dy=None):
        return (self.r, self.cy if dy is None else self.y + dy)


def _cons(values):
    return [c if c.startswith("{") else "{ " + c + " }" for c in values]


def class_size(name, attrs=(), ops=(), cons=(), stereotype=None, size=S, pad=22):
    """``typed_class`` ile aynı yükseklik ve metne yeten genişlik."""
    step = line_step(size)
    head = 56 if stereotype else 37
    h = head + (step * len(attrs) + 8 if attrs else 12) + (step * len(ops) + 8 if ops else 12)
    h += step * len(cons) + 8 if cons else 0
    w = max([text_width(name, 18, 700) + 2 * pad]
            + [text_width(v, size) + pad for v in list(attrs) + list(ops)]
            + [text_width(v, 14) + pad for v in _cons(cons)]
            + ([text_width(stereotype, 15) + 2 * pad] if stereotype else []))
    return int(round(w)), h


def klass(d, x, y, name, attrs=(), ops=(), cons=(), *, w=None, stereotype=None, fill=BLUE,
          size=S, abstract=False):
    """Sınıf çizer, ``Box`` döndürür. ``w=None`` genişliği metinden hesaplar."""
    cw, _ = class_size(name, attrs, ops, cons, stereotype, size)
    w = w or cw
    h = d.typed_class(x, y, w, name, list(attrs), list(ops), stereotype=stereotype,
                      constraints=list(cons) or None, fill=fill, size=size, abstract=abstract)
    return Box(x, y, w, h)


def enum(d, x, y, name, literals, *, w=None, size=S, fill=AMBER):
    w = w or int(round(max([text_width(name, 18, 700) + 30, text_width("«enumeration»", 15) + 30]
                           + [text_width(v, size) + 24 for v in literals])))
    h = d.enum_class(x, y, w, name, literals, fill=fill, size=size)
    return Box(x, y, w, h)


def note(d, x, y, *values, w=None, target=None, size=S, fill=AMBER):
    w, h = d.note_on(x, y, w, *values, target=target, size=size, fill=fill)
    return Box(x, y, w, h)


def assoc(d, points, **kw):
    kw.setdefault("size", S)
    d.association(points, **kw)


def comp(d, points, **kw):
    kw.setdefault("size", S)
    d.association(points, kind="composition", **kw)


def stub(d, x, y, name, ref, *, w=None, fill=WHITE):
    """Başka levhada ayrıntılanan sınıfın yalnız ad bölmeli kısa gösterimi."""
    w = w or int(round(max(text_width(name, 18, 700), text_width(ref, 14)) + 28))
    d.rect(x, y, w, 52, fill, dashed=True)
    d.text(x + w / 2, y + 23, name, 18, anchor="middle", weight=700)
    d.text(x + w / 2, y + 43, ref, 14, anchor="middle", color=MUTED)
    return Box(x, y, w, 52)


# ---------------------------------------------------------------------------
# U04 · Sınıf · Kanıt çekirdeği
# ---------------------------------------------------------------------------

def classes():
    d = Diagram("04", "Class", "Evidence core: from owner to finding",
                "An account has zero or more attempts; each attempt owns one original audio and zero or "
                "more analysis versions by composition. An analysis version owns evidence windows, windows "
                "own measurements, and a measurement has at most one finding. Constraints state the "
                "half-open interval, the same owner along the chain, the coupling of lease and processing "
                "state, and the unit's dependence on the metric code.",
                1180, width=900)

    acc = klass(d, 20, 100, "Account",
                ["- id: UUID", "- email: String {unique}", "- passwordHash: String",
                 "- passwordChangedAt: Instant", "- createdAt: Instant"], w=250)
    ses = klass(d, 380, 100, "Session",
                ["- tokenSha256: Sha256 {id}", "- createdAt: Instant", "- lastSeenAt: Instant",
                 "- expiresAt: Instant", "- revokedAt: Instant [0..1]"],
                ["+ isActive(now: Instant): Boolean"],
                ["expiresAt ≤ createdAt + 30 d", "idle limit: lastSeenAt + 7 d"], w=270)
    gap = enum(d, 720, 100, "GapReason", ["silent", "instrumental", "vocal_uncertain", "unaligned"], w=160)
    d.text(gap.cx, gap.b + 22, "in track segments · 04b", 14, anchor="middle", color=MUTED)
    goal = klass(d, 720, 320, "Goal", ["- code: GoalCode {id}", "- labelTr: String"], w=160)

    att = klass(d, 20, 320, "Attempt",
                ["- id: UUID", "- ownerId: UUID", "- savedAt: Instant", "- deletedAt: Instant [0..1]"],
                ["+ save(key: UUID, digest: Sha256)", "+ delete()"], w=250)
    aud = klass(d, 20, 580, "AttemptAudio",
                ["- ownerId: UUID", "- objectKey: String {unique}", "- mediaType: MediaType",
                 "- sha256: Sha256", "- durationMs: int {> 0}"], w=250)
    ana = klass(d, 350, 380, "Analysis",
                ["- id: UUID", "- ownerId: UUID", "- version: int {> 0}", "- passageCode: String [0..1]",
                 "- startMs: int", "- endMs: int", "- attemptDurationMs: int", "- semitones: int = 0",
                 "- methodVersion: String", "- state: WorkState = pending", "- leaseToken: UUID [0..1]",
                 "- leaseUntil: Instant [0..1]", "- errorCode: String [0..1]"],
                ["+ claim(worker: String, until: Instant): UUID", "+ publish(leaseToken: UUID)"],
                ["0 ≤ startMs < endMs ≤ attemptDurationMs", "state = processing ⇔ leaseToken ≠ null",
                 "state = failed ⇔ errorCode ≠ null", "(attempt, version) unique"], w=320)

    win = klass(d, 20, 860, "EvidenceWindow",
                ["- id: UUID", "- ownerId: UUID", "- startMs: int", "- endMs: int",
                 "- referenceStartMs: int [0..1]", "- referenceEndMs: int [0..1]"],
                ["+ contains(ms: int): Boolean"],
                ["analysis.startMs ≤ startMs", "endMs ≤ analysis.endMs"], w=240)
    mea = klass(d, 360, 860, "Measurement",
                ["- id: UUID", "- ownerId: UUID", "- code: MetricCode", "- value: Decimal",
                 "- unit: Unit", "- uncertaintyP95: Decimal [0..1]"],
                ["+ validateUnit(): Boolean"],
                ["unit = unitOf(code)", "ownerId = window.ownerId"], w=250)
    fin = klass(d, 690, 860, "Finding",
                ["- id: UUID", "- ownerId: UUID", "- createdAt: Instant"],
                ["+ render(): Text"], ["measurement unique"], w=190)

    enum(d, 720, 475, "WorkState", ["pending", "processing", "ready", "insufficient", "failed"], w=160)
    enum(d, 720, 655, "MetricCode", ["pitch_hz", "pitch_deviation", "transition_delay",
                                    "pause_duration", "speech_rate"], w=160)

    # İlişkiler
    assoc(d, [acc.right(50), ses.left(50)], start_mult="1", end_mult="0..*", end_role="sessions")
    assoc(d, [acc.bottom(125), att.top(125)], start_mult="1", start_role="owner",
          end_mult="0..*", end_role="attempts")
    assoc(d, [att.right(25), goal.left(25)], start_mult="0..*", end_mult="0..1", end_role="goal")
    assoc(d, [ana.right(65), (goal.x + 90, ana.y + 65), goal.bottom(90)], start_mult="0..*", end_mult="0..1",
          end_role="goal")
    comp(d, [att.bottom(125), aud.top(125)], start_mult="1", end_mult="1", end_role="audio")
    comp(d, [att.right(120), ana.left(60)], start_mult="1", end_mult="0..*", end_role="versions")
    comp(d, [ana.bottom(60), (ana.x + 60, 832), (130, 832), (130, win.y)],
         start_mult="1", end_mult="0..*", end_role="windows")
    assoc(d, [win.right(60), mea.left(60)], start_mult="1", end_mult="0..*", end_role="measurements")
    assoc(d, [mea.right(60), fin.left(60)], start_mult="1", end_mult="0..1", end_role="finding")

    note(d, 20, 1100,
         "Intervals [startMs, endMs) are half-open: contains(ms) ⇔ startMs ≤ ms < endMs.",
         "Analysis.attemptDurationMs = attempt.audio.durationMs; every ownerId in the chain is the same account.",
         "unitOf: pitch_hz → Hz · pitch_deviation → cent · transition_delay, pause_duration → ms · "
         "speech_rate → syllables/s", w=860)
    d.write()


# ---------------------------------------------------------------------------
# U04b · Sınıf · Referans ve eşleme
# ---------------------------------------------------------------------------

def reference_classes():
    d = Diagram("04b", "Class", "Reference and alignment",
                "A catalogue reference has no owner; an uploaded reference has exactly one owner. Each source "
                "has one or more versions, and each version carries track segments on its own clock. An "
                "analysis version opens at most one reference branch; the branch links the attempt clock to "
                "the reference clock with two independent anchors and computes the local transition lag. "
                "Value objects define the half-open millisecond interval, the semitone shift, the cent "
                "difference and the pitch frame.",
                1180, width=900)

    acc = stub(d, 20, 200, "Account", "Figure 04", w=180)
    att = stub(d, 20, 340, "Attempt", "Figure 04", w=180)
    ana = stub(d, 20, 470, "Analysis", "Figure 04", w=180)
    kind = enum(d, 320, 100, "ReferenceKind", ["catalog", "uploaded"], w=170)

    src = klass(d, 630, 100, "ReferenceSource",
                ["- id: UUID", "- kind: ReferenceKind", "- displayLabel: String",
                 "- deletedAt: Instant [0..1]"], [],
                ["kind = catalog ⇒ owner = null", "kind = uploaded ⇒ owner ≠ null"], w=250)
    ver = klass(d, 630, 350, "ReferenceVersion",
                ["- id: UUID", "- version: int {> 0}", "- state: WorkState", "- objectKey: String {unique}",
                 "- mediaType: MediaType", "- durationMs: int [0..1]", "- methodVersion: String",
                 "- leaseToken: UUID [0..1]", "- leaseUntil: Instant [0..1]", "- errorCode: String [0..1]"],
                ["+ claim(worker, until): UUID", "+ publish(leaseToken: UUID)"],
                ["state ∈ {ready, insufficient} ⇒", "    durationMs ≠ null", "(source, version) unique"],
                w=250)
    rts = klass(d, 630, 768, "ReferenceTrackSegment",
                ["- range: MsInterval", "- reason: GapReason [0..1]", "- frames: PitchFrame [0..*]"], [],
                ["range.endMs ≤ version.durationMs", "reason = null ⇔ frames ≠ ∅", "reason ≠ unaligned"],
                w=250)

    ari = klass(d, 290, 440, "AnalysisReferenceInput",
                ["- attemptAnchorMs: int", "- referenceAnchorMs: int", "- state: WorkState",
                 "- leaseToken: UUID [0..1]", "- leaseUntil: Instant [0..1]", "- errorCode: String [0..1]"],
                ["+ toReferenceMs(tAttempt: int): int", "+ localDelay(tAttempt: int, tRef: int): int"],
                ["0 ≤ attemptAnchorMs < attempt duration", "0 ≤ referenceAnchorMs < version.durationMs"],
                w=310)
    ats = klass(d, 20, 600, "AnalysisTrackSegment",
                ["- range: MsInterval", "- reason: GapReason [0..1]", "- frames: PitchFrame [0..*]"], [],
                ["range ⊆ analysis interval", "reason = null ⇔ frames ≠ ∅", "reason ≠ unaligned"], w=230)
    win = stub(d, 340, 760, "EvidenceWindow", "Figure 04", w=210)

    assoc(d, [acc.right(26), src.left(126)], start_mult="0..1", start_role="owner",
          end_mult="0..*", end_role="uploads")
    comp(d, [src.bottom(125), ver.top(125)], start_mult="1", end_mult="1..*", end_role="versions")
    comp(d, [ver.bottom(125), rts.top(125)], start_mult="1", end_mult="0..*", end_role="track")
    assoc(d, [att.right(26), ver.left(16)], start_mult="0..*", end_mult="0..1",
          end_role="selectedReference")
    comp(d, [ana.right(26), (ari.x, ana.y + 26)], start_mult="1", end_mult="0..1", end_role="reference")
    assoc(d, [ari.top(240), (ari.x + 240, 410), ver.left(60)], start_mult="0..*",
          end_mult="1", end_role="version")
    comp(d, [ana.bottom(90), ats.top(90)], start_mult="1", end_mult="0..*", end_role="track")
    assoc(d, [win.top(105), ari.bottom(155)], start_mult="0..*", end_mult="0..1",
          end_role="referenceBranch")

    note(d, 20, 838,
         "Alignment: t_ref = referenceAnchorMs + (t_attempt − attemptAnchorMs)",
         "Local lag: (t_attempt − attemptAnchorMs) − (t_ref − referenceAnchorMs)",
         "Example: (24220 − 23900) − (40000 − 39900) = +220 ms", w=560)

    y = 965
    vals = [
        ("MsInterval", ["- startMs: int", "- endMs: int"],
         ["+ contains(ms: int): Boolean", "+ overlaps(o: MsInterval): Boolean"], ["0 ≤ startMs < endMs"]),
        ("Semitones", ["- value: int"], ["+ transpose(hz: Hz): Hz"], ["hz′ = hz · 2^(value/12)"]),
        ("Cents", ["- value: float"], ["+ from(measured: Hz, target: Hz)"],
         ["value = 1200 · log2(measured/target)"]),
        ("PitchFrame", ["- timeMs: int", "- hz: Hz"], [], ["hz > 0", "unit = Hz"]),
    ]
    x = 20
    for name, a, o, c in vals:
        w, _ = class_size(name, a, o, c, "«dataType»", pad=18)
        klass(d, x, y, name, a, o, c, w=w, stereotype="«dataType»", fill=WHITE)
        x += w + 12
    d.write()


# ---------------------------------------------------------------------------
# U04c · Sınıf · Geçmiş, işlem anahtarı ve silme
# ---------------------------------------------------------------------------

def history_classes():
    d = Diagram("04c", "Class", "History, idempotency key and deletion",
                "A history summary holds an owner's direction within one group of goal, passage, key, metric "
                "and method, and rests on the findings of at least three distinct attempts. An idempotency "
                "key record binds a repeat of the same request to the first result and different content to a "
                "conflict. A deletion tombstone remains after the source row is deleted and tracks the purge "
                "of active copies within 24 hours and of backups within 30 days.",
                700, width=1240)

    acc = stub(d, 20, 96, "Account", "Figure 04", w=190)
    hs = klass(d, 20, 214, "HistorySummary",
               ["- id: UUID", "- goalCode: GoalCode", "- passageCode: String", "- semitones: int",
                "- metric: MetricCode", "- methodVersion: String", "- uncertaintyProfileVersion: String",
                "- direction: SummaryDirection", "- calculatedAt: Instant"],
               ["+ recompute(): SummaryDirection"],
               ["group key unique per owner", "count(distinct evidence.attemptId) ≥ 3"], w=300)
    enum(d, 20, 548, "SummaryDirection", ["toward", "away", "stable", "mixed"], w=190)

    se = klass(d, 400, 230, "SummaryEvidence", ["- targetDistance: Decimal {≥ 0}"], [],
               ["(summary, attempt) unique"], w=230)
    fin = stub(d, 390, 430, "Finding", "Figure 04", w=100)
    att = stub(d, 500, 430, "Attempt", "Figure 04", w=100)
    ref = stub(d, 400, 590, "ReferenceVersion", "Figure 04b", w=200)

    ir = klass(d, 690, 100, "IdempotencyRecord",
               ["- operation: RequestOperation", "- scopeId: UUID", "- key: UUID",
                "- requestSha256: Sha256 [0..1]", "- resultId: UUID", "- retiredAt: Instant [0..1]"],
               ["+ match(digest: Sha256): Outcome"],
               ["PK (owner, operation, scopeId, key)", "operation ≠ start_analysis ⇒ scopeId = owner.id",
                "retiredAt = null ⇔ requestSha256 ≠ null"], w=340)
    dt = klass(d, 690, 410, "DeletionTombstone",
               ["- resourceKind: DeletionKind", "- resourceId: UUID", "- requestedAt: Instant",
                "- activeDueAt: Instant", "- backupDueAt: Instant", "- activeErasedAt: Instant [0..1]",
                "- backupErasedAt: Instant [0..1]"],
               ["+ markErased(tier: Tier, at: Instant)"],
               ["PK (resourceKind, resourceId)", "activeDueAt ≤ requestedAt + 24 h",
                "activeDueAt < backupDueAt ≤ requestedAt + 30 d"], w=340)
    enum(d, 1060, 100, "RequestOperation", ["save_attempt", "upload_reference", "start_analysis"], w=160)
    enum(d, 1060, 250, "Outcome", ["created", "replay", "conflict", "gone"], w=160)
    enum(d, 1060, 410, "DeletionKind", ["attempt", "reference"], w=160)
    note(d, 1060, 540, "created → 201/202", "replay → 200", "conflict → 409", "gone → 404", w=160)

    assoc(d, [acc.bottom(80), hs.top(80)], start_mult="1", start_role="owner",
          end_mult="0..*", end_role="summaries")
    assoc(d, [acc.right(22), (ir.x, acc.y + 22)], start_mult="1", start_role="owner",
          end_mult="0..*", end_role="keys")
    assoc(d, [acc.bottom(150), (acc.x + 150, 180), (650, 180), (650, dt.y + 30), (dt.x, dt.y + 30)],
          start_mult="1", end_mult="0..*", end_role="tombstones")
    comp(d, [hs.right(40), (se.x, hs.y + 40)], start_mult="1", end_mult="3..*", end_role="evidence")
    assoc(d, [se.bottom(50), fin.top(50)], start_mult="0..*", end_mult="1", end_role="basis")
    assoc(d, [se.bottom(160), att.top(50)], start_mult="0..*", end_mult="1")
    assoc(d, [hs.right(250), (360, hs.y + 250), (360, ref.y + 26), ref.left()], start_mult="0..*",
          end_mult="0..1", end_role="reference")
    d.write()


# ---------------------------------------------------------------------------
# U05 · Nesne
# ---------------------------------------------------------------------------

def obj(d, x, y, name, slots=(), *, w=None, fill=BLUE, size=S):
    """Nesne (örnek) kutusu: altı çizili "ad : Sınıf" ve "yuva = değer" satırları."""
    step = line_step(size)
    w = w or int(round(max([text_width(name, 16, 700) + 28] + [text_width(v, size) + 22 for v in slots])))
    h = 34 + (step * len(slots) + 10 if slots else 0)
    d.rect(x, y, w, h, fill)
    d.text(x + w / 2, y + 23, name, 16, anchor="middle", weight=700, underline=True)
    if slots:
        d.line([(x, y + 34), (x + w, y + 34)])
        for i, v in enumerate(slots):
            d.text(x + 11, y + 34 + step * (i + 1) - 1, v, size)
    return Box(x, y, w, h)


def objects():
    d = Diagram("05", "Object", "Three attempts, two analysis versions of one audio",
                "Account K1 has three separate attempts, D1, D2 and D3; analysis versions A1 and A2 are bound "
                "to the single audio S1 of D1. A2 runs with −2 semitones and R1; W1 aligns the attempt "
                "interval [24000, 24800) ms with the reference interval [40000, 40800) ms, M1 measures a "
                "+220 ms transition lag, and B1 rests on this measurement. In the trend count, D1 is "
                "counted once despite its two versions.",
                700, width=1240)

    k1 = obj(d, 520, 92, "K1 : Account", ["createdAt = 2026-11-02"], w=210)
    d1 = obj(d, 20, 196, "D1 : Attempt", ["savedAt = 2026-11-20 18:04", "goalCode = note_transition"], w=240)
    d2 = obj(d, 700, 196, "D2 : Attempt", ["savedAt = 2026-11-22 19:10", "goalCode = note_transition"], w=240)
    d3 = obj(d, 980, 196, "D3 : Attempt", ["savedAt = 2026-11-25 17:45", "goalCode = note_transition"], w=240)
    s1 = obj(d, 20, 352, "S1 : AttemptAudio",
             ["durationMs = 31840", "mediaType = audio/wav", "sha256 = 9f2c…e71a"], w=240)
    a1 = obj(d, 330, 196, "A1 : Analysis", ["version = 1", "state = ready", "semitones = 0"], w=230)
    a2 = obj(d, 330, 340, "A2 : Analysis",
             ["version = 2", "state = ready", "semitones = −2", "startMs = 20000", "endMs = 30000"], w=230)
    ri = obj(d, 665, 352, ": AnalysisReferenceInput",
             ["attemptAnchorMs = 23900", "referenceAnchorMs = 39900", "state = ready"], w=245, fill=AMBER)
    r1 = obj(d, 980, 352, "R1 : ReferenceVersion", ["version = 1", "state = ready", "durationMs = 50110"],
             w=240, fill=AMBER)
    w1 = obj(d, 330, 540, "W1 : EvidenceWindow",
             ["startMs = 24000", "endMs = 24800", "referenceStartMs = 40000", "referenceEndMs = 40800"],
             w=230, fill=TEAL)
    m1 = obj(d, 665, 540, "M1 : Measurement",
             ["code = transition_delay", "value = 220", "unit = ms", "uncertaintyP95 = 35"], w=245, fill=TEAL)
    b1 = obj(d, 980, 560, "B1 : Finding", ["createdAt = 2026-11-20 18:06"], w=240, fill=TEAL)

    def link(points, label, at=None, anchor="middle"):
        d.link(points)
        if at:
            d.label(at[0], at[1], label, S, anchor=anchor)

    link([(k1.x, k1.y + 32), (d1.cx, k1.y + 32), d1.top()], "attempts", (240, k1.y + 24))
    link([k1.bottom(150), (k1.x + 150, 170), (d2.cx, 170), d2.top()], "attempts", (870, 162))
    link([k1.bottom(190), (k1.x + 190, 150), (d3.cx, 150), d3.top()], "attempts", (1060, 142))
    link([d1.bottom(), s1.top()], "audio", (d1.cx + 8, 338), "start")
    link([d1.right(25), a1.left(25)], "versions", (295, a1.y + 17))
    link([(d1.r, d1.y + 60), (295, d1.y + 60), (295, a2.y + 25), a2.left(25)], "versions", (300, 305), "start")
    link([a2.bottom(), w1.top()], "windows", (a2.cx + 8, 520), "start")
    link([a2.right(25), (ri.x, a2.y + 25)], "reference", (612, a2.y + 17))
    link([ri.right(25), (r1.x, ri.y + 25)], "version", (935, ri.y + 17))
    link([w1.right(40), (m1.x, w1.y + 40)], "measurements", (612, w1.y + 32))
    link([m1.right(40), (b1.x, m1.y + 40)], "finding", (935, m1.y + 32))
    link([ri.bottom(60), (ri.x + 60, 515), (w1.r - 30, 515), (w1.r - 30, w1.y)], "referenceBranch",
         (675, 507), "start")

    note(d, 20, 470, "The trend counts distinct attempts:", "count(distinct attemptId) = 3",
         "{D1, D2, D3}; A1 and A2 belong to", "the same audio S1, so D1 counts once.", w=None)
    note(d, 20, 600, "Local lag: (24220 − 23900) −", "(40000 − 39900) = +220 ms", w=None)
    d.write()


# ---------------------------------------------------------------------------
# U06 · Paket
# ---------------------------------------------------------------------------

def pkg(d, x, y, w, h, name, *, fill=BLUE, outer=False, size=None, extra=()):
    """Paket. ``outer`` ise ad sekmede, değilse küçük sekme ve gövdede ortalı ad."""
    if outer:
        size = size or 17
        tab = int(round(text_width(name, size, 700) + 24))
        d.polygon([(x, y + 26), (x, y), (x + tab, y), (x + tab, y + 26), (x + w, y + 26), (x + w, y + h),
                   (x, y + h)], fill)
        d.line([(x, y + 26), (x + tab, y + 26)])
        d.text(x + 12, y + 19, name, size, weight=700)
        return Box(x, y + 26, w, h - 26)
    size = size or 16
    d.polygon([(x, y + 12), (x, y), (x + 44, y), (x + 44, y + 12), (x + w, y + 12), (x + w, y + h),
               (x, y + h)], fill)
    lines = [name] + list(extra)
    cy = y + 12 + (h - 12) / 2
    top = cy + size * 0.36 - 9 * (len(lines) - 1)
    d.text(x + w / 2, round(top, 1), name, size, anchor="middle", weight=700)
    for i, v in enumerate(extra):
        d.text(x + w / 2, round(top + 19 * (i + 1), 1), v, S, anchor="middle", color=MUTED)
    return Box(x, y + 12, w, h - 12)


def packages():
    d = Diagram("06", "Package", "Code packages and the dependency rule",
                "The browser package web, the server package api, the separate process worker and the common "
                "package shared are distinct. The port interfaces live in shared.ports (packages/domain-py): "
                "AttemptRepository, ReferenceRepository, JobQueue, ObjectStore, ExplanationProvider, Clock and "
                "IdGenerator. Within api, http imports application, application imports domain and "
                "shared.ports, and adapters imports shared.ports; worker also imports shared.ports and does "
                "not depend on the api package. domain depends only on the pure shared.model. «import» makes "
                "names visible in the importing package, while «access» only uses them there.", 700, width=1240)

    pkg(d, 20, 96, 290, 294, "web", outer=True)
    routes = pkg(d, 40, 140, 250, 58, "routes", extra=["Record · Review · History"])
    audio = pkg(d, 40, 236, 115, 54, "audio")
    a11y = pkg(d, 175, 236, 115, 54, "a11y")
    client = pkg(d, 40, 316, 250, 58, "api-client", extra=["openapi-fetch"])

    pkg(d, 340, 96, 500, 300, "api", outer=True)
    http = pkg(d, 370, 140, 160, 58, "http", extra=["FastAPI routers"])
    adapters = pkg(d, 650, 140, 170, 58, "adapters", extra=["Postgres · S3 · Anthropic"])
    app = pkg(d, 370, 236, 160, 58, "application", extra=["use-case services"])
    domain = pkg(d, 560, 316, 160, 58, "domain", fill=TEAL)

    pkg(d, 880, 96, 340, 300, "worker", outer=True)
    pipe = pkg(d, 900, 140, 140, 58, "pipeline")
    meas = pkg(d, 1065, 140, 140, 58, "measurement")
    pub = pkg(d, 900, 260, 140, 58, "publisher")
    align = pkg(d, 1065, 260, 140, 58, "alignment")

    pkg(d, 340, 426, 880, 264, "shared", outer=True, fill=FAINT)
    contracts = pkg(d, 360, 480, 180, 64, "contracts", fill=TEAL, extra=["generated from openapi.yaml"])
    model = pkg(d, 560, 480, 180, 64, "model", fill=TEAL, extra=["MsInterval · MetricCode …"])
    ports = pkg(d, 760, 480, 440, 104, "ports", fill=TEAL,
                extra=["AttemptRepository · ReferenceRepository", "JobQueue · ObjectStore · Clock",
                       "ExplanationProvider · IdGenerator"])

    pkg(d, 20, 416, 290, 130, "infra", outer=True, fill=FAINT)
    d.lines(36, 466, ["compose.yaml: edge, internal,", "egress, ops · Caddyfile · backup/",
                      "migrations/ (Alembic)", "«access» api.adapters"], size=S, step=22)

    def dep(points, kw, at, anchor="middle"):
        d.dependency(points, None)
        d.label(at[0], at[1], kw, S, anchor=anchor)

    # web
    dep([routes.bottom(40), audio.top(40)], "«import»", (88, 222))
    dep([routes.bottom(190), a11y.top(55)], "«import»", (236, 222))
    dep([(routes.x + 125, routes.b), (routes.x + 125, client.y)], "«import»", (165, 308))
    dep([client.right(29), (325, client.y + 29), (325, 512), (contracts.x, 512)], "«import»", (325, 408))

    # api
    dep([http.bottom(80), app.top(80)], "«import»", (458, 222), "start")
    dep([http.left(20), (355, http.y + 20), (355, 410), (450, 410), (450, contracts.y)], "«import»",
        (456, 466), "start")
    dep([app.bottom(60), (app.x + 60, domain.cy), domain.left()], "«import»", (436, 322), "start")
    dep([app.right(29), (780, app.y + 29), (780, ports.y)], "«import»", (655, 269))
    dep([adapters.bottom(150), (800, ports.y)], "«import»", (794, 236), "end")
    dep([domain.bottom(80), (domain.x + 80, model.y)], "«import»", (646, 414), "start")

    # worker: yalnız shared'e bağlıdır
    dep([pipe.right(23), meas.left(23)], "«import»", (1052, 168))
    dep([pipe.bottom(50), pub.top(50)], "«import»", (958, 238), "start")
    dep([pipe.bottom(110), (pipe.x + 110, 232), (align.x + 60, 232), align.top(60)], "«import»",
        (1072, 226))
    dep([pub.bottom(70), (pub.x + 70, ports.y)], "«import»", (976, 446), "start")
    d.link([meas.right(17), (1212, meas.y + 17), (1212, 660)], dashed=True)
    d.link([align.right(29), (1212, align.y + 29)], dashed=True)
    dep([(1212, 660), (650, 660), (650, model.b)], "«import»", (930, 652))

    note(d, 20, 560, "{ Dependencies point inwards: domain", "and shared depend on no framework,",
         "repository or network package; adapters", "implements shared.ports. }",
         "«import» is transitive and public,", "«access» is private to the accessing package.", w=290)
    d.write()


# ---------------------------------------------------------------------------
# U07 · Bileşen
# ---------------------------------------------------------------------------

def cbox(d, x, y, w, name, sub=None, *, h=56, fill=BLUE):
    """Küçük bileşen kutusu: sağ üstte bileşen simgesi, ortada ad, altta soluk alt satır."""
    d.rect(x, y, w, h, fill)
    ix, iy = x + w - 22, y + 6
    d.rect(ix, iy, 13, 14, WHITE, width=1.1)
    d.rect(ix - 3, iy + 3, 6, 3, WHITE, width=1)
    d.rect(ix - 3, iy + 8, 6, 3, WHITE, width=1)
    if sub:
        d.text(x + w / 2, y + 33, name, 15, anchor="middle", weight=700)
        d.text(x + w / 2, y + 50, sub, S, anchor="middle", color=MUTED)
    else:
        d.text(x + w / 2, y + h / 2 + 12, name, 15, anchor="middle", weight=700)
    return Box(x, y, w, h)


def subsystem(d, x, y, w, h, name, *, fill=FAINT, stereotype="«subsystem»"):
    d.rect(x, y, w, h, fill)
    ix, iy = x + w - 26, y + 8
    d.rect(ix, iy, 15, 17, WHITE, width=1.2)
    d.rect(ix - 3, iy + 3, 7, 4, WHITE, width=1)
    d.rect(ix - 3, iy + 10, 7, 4, WHITE, width=1)
    d.text(x + 12, y + 20, stereotype, S, color=MUTED)
    d.text(x + 12 + text_width(stereotype, S) + 6, y + 20, name, 16, weight=700)
    return Box(x, y, w, h)


def socket_ball(d, port_xy, side_req, ball_xy, side_prov, label=None, *, label_side="right"):
    """Gerekli yuva ve sağlanan top aynı merkezde buluşur (assembly bağlayıcısı).

    ``port_xy`` gereken tarafın sınır noktası, ``ball_xy`` sağlayan tarafın sınır noktası. İki nokta
    aynı yatay ya da dikey çizgide olmalıdır.
    """
    (px, py), (bx, by) = port_xy, ball_xy
    dist = abs(bx - px) + abs(by - py)
    lr = int(round((dist - 20) / 2))
    lp = dist - 20 - lr
    d.required_interface(px, py, None, side_req, length=lr, r=12)
    cx, cy = d.provided_interface(bx, by, None, side_prov, length=lp, r=8)
    if label:
        if side_req in ("top", "bottom"):
            if label_side == "right":
                d.label(cx + 18, cy + 5, label, S, anchor="start")
            else:
                d.label(cx - 18, cy + 5, label, S, anchor="end")
        else:
            d.label(cx, cy - 18, label, S)
    return cx, cy


def components():
    d = Diagram("07", "Component", "Components and named interfaces",
                "The browser application obtains the REST /api/v1 operations through IAttemptAPI and the "
                "byte-range audio stream through IClipStream from the API subsystem. The API subsystem consists "
                "of AuthController and the components AttemptService, ReferenceService, AnalysisService, "
                "ClipService, ComparisonService, SummaryService, DeletionService and ExplanationService. The "
                "API services and the analysis worker obtain IAttemptRepository, IJobQueue and IObjectStore "
                "from the PostgreSQL and Garage adapters. AnthropicAdapter and LocalTemplate realise "
                "IExplanationProvider; if the external service is off or no validated response arrives within "
                "4 s, LocalTemplate is used.",
                700, width=1240)

    br = subsystem(d, 20, 96, 290, 470, "Browser application")
    trace = cbox(d, 34, 140, 128, "TraceRenderer", "uPlot")
    pitch = cbox(d, 34, 236, 128, "PitchWorker", "pitchy")
    cap = cbox(d, 34, 332, 128, "CaptureWorklet", "AudioWorklet")
    clip = cbox(d, 176, 140, 120, "ClipPlayer", "Range")
    api = cbox(d, 176, 236, 120, "ApiClient", "openapi-fetch")
    upq = cbox(d, 176, 332, 120, "UploadQueue", "Idem.-Key")
    wav = cbox(d, 176, 428, 120, "WavEncoder", "PCM mono")
    for pts in ([cap.top(), pitch.bottom()], [pitch.top(), trace.bottom()], [wav.top(), upq.bottom()],
                [upq.top(), api.bottom()], [cap.bottom(), (cap.cx, wav.cy), wav.left()]):
        d.link(pts, end="ok", dashed=True)

    sv = subsystem(d, 420, 96, 800, 250, "API (FastAPI, /api/v1)")
    clips = cbox(d, 450, 140, 120, "ClipService", "clip and range")
    ref = cbox(d, 582, 140, 145, "ReferenceService")
    cmp_ = cbox(d, 737, 140, 160, "ComparisonService")
    dele = cbox(d, 907, 140, 133, "DeletionService")
    expl = cbox(d, 1050, 140, 160, "ExplanationService", "allow-list")
    auth = cbox(d, 450, 240, 160, "AuthController", "Session")
    ana = cbox(d, 630, 240, 160, "AnalysisService")
    att = cbox(d, 810, 240, 160, "AttemptService")
    summ = cbox(d, 990, 240, 160, "SummaryService")
    d.dependency([clips.top(70), (clips.x + 70, 128), (expl.x + 80, 128), expl.top(80)], None)
    d.label(820, 128, "«use»", S)

    # Tarayıcı → API: sınır portları ve assembly
    for y, name, inner in ((168, "IClipStream", clip), (264, "IAttemptAPI", api)):
        d.port(br.r, y)
        d.link([inner.right(28), (br.r - 6, y)], end="ok")
        d.port(sv.x, y)
        socket_ball(d, (br.r + 6, y), "right", (sv.x - 6, y), "left", name)
    d.link([(sv.x + 6, 168), clips.left(28)], end="ok")
    d.link([(sv.x + 6, 264), (432, 264), (432, 224), (1070, 224)])
    for c in (auth, ana, att, summ):
        d.link([(c.cx, 224), c.top()], end="ok")
    for c in (ref, cmp_, dele):
        d.link([(c.cx, 224), c.bottom()], end="ok")
    d.label(1110, 218, "«delegate»", S)

    # API → uyarlayıcılar (alt sınır)
    pg = cbox(d, 450, 430, 300, "PostgresAdapter", "PostgreSQL 18 · FOR UPDATE SKIP LOCKED", h=60, fill=TEAL)
    ga = cbox(d, 790, 430, 130, "GarageStore", "S3 · :3900", h=60, fill=TEAL)
    an = cbox(d, 934, 430, 158, "AnthropicAdapter", "Anthropic SDK · 4 s", h=60, fill=AMBER)
    lt = cbox(d, 1110, 430, 110, "LocalTemplate", "local", h=60, fill=TEAL)

    ports = [(auth.cx, "IAttemptRepository", "left", auth.b), (ana.cx, "IJobQueue", "right", ana.b),
             (att.cx, "IObjectStore", "right", att.b)]
    for x, name, side, top in ports:
        d.port(x, sv.b)
        d.link([(x, top), (x, sv.b - 6)], end="ok")
        socket_ball(d, (x, sv.b + 6), "bottom", (x, pg.y), "top", name, label_side=side)
    d.port(1170, sv.b)
    d.link([expl.bottom(120), (1170, sv.b - 6)], end="ok")
    cx, cy = socket_ball(d, (1170, sv.b + 6), "bottom", (1170, lt.y), "top")
    d.provided_interface(an.cx, an.y, None, "top", length=an.y - cy - 8, r=8)
    d.link([(an.cx + 8, cy), (cx - 12, cy)])
    d.label(1100, cy - 16, "IExplanationProvider", S)

    # İşçi
    wk = subsystem(d, 420, 556, 560, 134, "Analysis worker (vocalscope-worker)")
    pubw = cbox(d, 440, 616, 170, "EvidencePublisher", "single-transaction publish")
    coord = cbox(d, 630, 616, 160, "JobCoordinator", "60 s lease")
    pipe = cbox(d, 810, 616, 155, "AudioPipeline", "pYIN · RMVPE · VAD")
    d.link([coord.right(28), pipe.left(28)], end="ok", dashed=True)
    d.link([coord.left(28), pubw.right(28)], end="ok", dashed=True)
    for x, inner in ((auth.cx, pubw), (ana.cx, coord), (att.cx, pipe)):
        d.port(x, wk.y)
        socket_ball(d, (x, wk.y - 6), "top", (x, pg.b if x < 760 else ga.b), "bottom")
        d.link([(x, wk.y + 6), (x, inner.y)], end="ok")

    note(d, 20, 586, "AnthropicAdapter and LocalTemplate", "provide IExplanationProvider. If the",
         "external service is off or no reply is", "validated within 4 s, LocalTemplate answers.", w=None)
    note(d, 1000, 586, "Square: boundary port.", "Ball: provided, socket:", "required interface.",
         "Dashed arrow: «use».", w=None)
    d.write()


# ---------------------------------------------------------------------------
# U08 · Birleşik yapı
# ---------------------------------------------------------------------------

def part(d, x, y, w, h, name, sub=None, *, fill=BLUE, dashed=False):
    d.rect(x, y, w, h, fill, dashed=dashed)
    if sub:
        d.text(x + w / 2, y + h / 2 - 3, name, 15, anchor="middle", weight=700)
        d.text(x + w / 2, y + h / 2 + 16, sub, S, anchor="middle", color=MUTED)
    else:
        d.text(x + w / 2, y + h / 2 + 5, name, 15, anchor="middle", weight=700)
    return Box(x, y, w, h)


def flow(d, points, item, at, *, anchor="middle", dashed=False):
    """Bağlayıcı ve üstünde bilgi akışı: dolu üçgen en uzun parçanın ortasında, akış yönünde."""
    d.link(points, dashed=dashed)
    best = max(zip(points, points[1:]), key=lambda pq: abs(pq[1][0] - pq[0][0]) + abs(pq[1][1] - pq[0][1]))
    (x1, y1), (x2, y2) = best
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if abs(x2 - x1) >= abs(y2 - y1):
        sx = 1 if x2 > x1 else -1
        tri = [(mx + 6 * sx, my), (mx - 5 * sx, my - 6), (mx - 5 * sx, my + 6)]
    else:
        sy = 1 if y2 > y1 else -1
        tri = [(mx, my + 6 * sy), (mx - 6, my - 5 * sy), (mx + 6, my - 5 * sy)]
    d.polygon([(round(a, 1), round(b, 1)) for a, b in tri], INK, stroke=INK)
    if item:
        d.label(at[0], at[1], item, S, anchor=anchor)


def composite_structure():
    d = Diagram("08", "Composite structure", "Analysis worker parts and flowing data",
                "AnalysisWorker works through three typed boundary ports: jobPort delegates the job to "
                "coordinator, storePort the audio to decoder, and dbPort the result to publisher. PCM, "
                "PitchFrame, GapSegment, Alignment and Measurement items flow between the parts. The melody "
                "part runs only in the reference-preparation job: publisher writes the melody it extracts "
                "from the mix with RMVPE. In an analysis job, aligner reads the prepared reference melody "
                "(ReferenceTrackSegment, PitchFrame[*]) through dbPort. The htdemucs separator is only an "
                "evaluation candidate with multiplicity 0..1.",
                700, width=1240)

    d.rect(40, 96, 1180, 590, FAINT)
    d.text(56, 122, "AnalysisWorker", 18, weight=700)

    coord = part(d, 190, 130, 230, 64, "coordinator: JobCoordinator", "[1] · 60 s lease, heartbeat")
    dec = part(d, 190, 340, 230, 64, "decoder: FfmpegDecoder", "[1] · ffmpeg → PCM mono")
    pitch = part(d, 470, 200, 230, 64, "pitch: PitchEstimator", "[1] · librosa pYIN")
    sep = part(d, 470, 430, 230, 64, "separator: SourceSeparator", "[0..1] · htdemucs, candidate",
               fill=WHITE, dashed=True)
    speech = part(d, 470, 590, 230, 64, "speech: SpeechMeter", "[1] · Silero VAD + syllable")
    ali = part(d, 760, 300, 210, 64, "aligner: PassageAligner", "[1] · two anchors")
    mel = part(d, 760, 440, 210, 64, "melody: MelodyExtractor", "[0..1] · RMVPE")
    d.text(mel.cx, mel.b + 18, "{only in reference preparation}", S, anchor="middle", color=MUTED)
    pub = Box(1068, 200, 140, 360)
    d.rect(pub.x, pub.y, pub.w, pub.h, TEAL)
    d.centered_lines(pub.cx, 246, ["publisher:", "EvidencePublisher", "[1]"], size=15, step=20)
    d.lines(pub.x + 12, 400, ["rechecks lease", "and source,", "publishes evidence", "in one", "transaction"],
            size=S, step=20)

    # Sınır portları ve devir bağlayıcıları
    for y, name, typ, target in ((162, "jobPort", "IJobQueue [1]", coord), (372, "storePort", "IObjectStore [1]", dec)):
        d.port(40, y)
        d.link([(46, y), (target.x, y)], end="ok")
        d.text(54, y + 26, name, S, weight=700)
        d.text(54, y + 45, ": " + typ, S)
    d.port(1160, 96)
    d.link([(1160, 102), (1160, pub.y)], end="ok")
    d.text(1150, 122, "dbPort : IAttemptRepository, IReferenceRepository [1]", S, anchor="end")
    d.label(118, 154, "«delegate»", S)

    # Assembly bağlayıcıları ve akan öğeler
    flow(d, [coord.bottom(115), dec.top(115)], "AnalysisJob", (313, 276), anchor="start")
    flow(d, [coord.right(30), (1090, 160), (1090, pub.y)], "leaseToken", (760, 152))
    flow(d, [dec.right(16), (445, 356), (445, pitch.y + 32), pitch.left(32)], "PCM", (450, 300),
         anchor="start")
    flow(d, [dec.bottom(210), (400, 622), speech.left(32)], "PCM", (408, 520), anchor="start")
    flow(d, [dec.right(48), (750, 388), (750, mel.y + 16), mel.left(16)], "PCM (mix)", (600, 380))
    flow(d, [(455, 388), (455, sep.y + 32), sep.left(32)], None, None, dashed=True)
    flow(d, [sep.right(48), mel.left(38)], "vocal PCM", (730, 470), dashed=True)
    flow(d, [pitch.right(48), (865, 248), ali.top()], "PitchFrame[*]", (800, 240))
    # Analiz işinde hazırlanmış referans melodisi dbPort'tan okunur; melody yalnız hazırlık işinde yazar.
    d.junction(1160, 140, r=4)
    flow(d, [(1160, 140), (935, 140), (935, ali.y)], "PitchFrame[*] · ref", (943, 196), anchor="start")
    flow(d, [mel.right(32), pub.left(272)], "PitchFrame[*]", (1019, 464))
    flow(d, [pitch.right(16), (pub.x, 216)], "GapSegment[*]", (790, 208))
    flow(d, [ali.right(32), pub.left(132)], None, None)
    d.label(1019, 324, "Alignment,", S)
    d.label(1019, 351, "Measurement[*]", S)
    flow(d, [speech.right(32), (1130, 622), pub.bottom(70)], "Measurement[*]", (900, 614))

    note(d, 56, 590, "separator [0..1] is absent on the default path:", "RMVPE extracts vocal pitch from the mix;",
         "the separator is only an experimental candidate.", w=None)
    d.text(780, 676, "▶ flowing item · dashed line: optional part", S, color=MUTED)
    d.write()


# ---------------------------------------------------------------------------
# U09 · Dağıtım
# ---------------------------------------------------------------------------

def node(d, x, y, w, h, stereotype, name, *, fill=BLUE, depth=12, dashed=False, size=15):
    """Üç boyutlu düğüm; başlık tek satır: soluk «stereotip» ve kalın ad. İç üst y'yi döndürür."""
    k = depth
    d.polygon([(x, y), (x + k, y - k), (x + w + k, y - k), (x + w, y)], fill)
    d.polygon([(x + w, y), (x + w + k, y - k), (x + w + k, y + h - k), (x + w, y + h)], fill)
    d.rect(x, y, w, h, fill, dashed=dashed)
    d.text(x + 10, y + 20, stereotype, S, color=MUTED)
    d.text(x + 16 + text_width(stereotype, S), y + 20, name, size, weight=700)
    return y + 30


def art(d, x, y, w, label, *, h=28):
    """Küçük «artifact» kutusu: sağda belge simgesi, solda 14 px etiket."""
    d.rect(x, y, w, h, WHITE)
    ix, iy = x + w - 18, y + 6
    d.polygon([(ix, iy), (ix + 7, iy), (ix + 11, iy + 4), (ix + 11, iy + 16), (ix, iy + 16)], WHITE)
    d.line([(ix + 7, iy), (ix + 7, iy + 4), (ix + 11, iy + 4)], width=1)
    d.text(x + 8, y + h / 2 + 5, label, S)


def deployment():
    d = Diagram("09", "Deployment", "Single VPS, Docker Compose and remote nodes",
                "Desktop and mobile browsers resolve the domain name in DNS and connect only to Caddy over "
                "HTTPS. On a Hetzner Cloud CPX42 server, Docker Compose on Ubuntu 26.04 LTS runs the caddy, api, "
                "worker, postgres, garage and backup containers on the edge, internal and egress networks. "
                "Images are pulled by @sha256 digest, not by tag. Outbound traffic leaves only through the "
                "egress network, which is not internal: backup, grafana in the ops profile (also on edge) and "
                "api; api uses this network only for HTTPS to the Anthropic API and sends allow-listed numbers. "
                "Backups go to the Storage Box over SFTP; the oldest backup is at most 28 days, the limit 30 "
                "days. The ledger volume is attached to the api and backup containers.",
                700, width=1240)

    # Sol: istemciler ve DNS
    node(d, 20, 112, 205, 118, "«device»", "Desktop browser", fill=WHITE)
    d.lines(30, 162, ["Chrome, Edge, Safari", "record · live trace · review", "AudioWorklet · Web Worker"], size=S, step=19)
    node(d, 20, 296, 205, 98, "«device»", "Mobile browser", fill=WHITE)
    d.lines(30, 336, ["Android Chrome,", "iOS Safari", "history · clip"], size=S, step=19)
    node(d, 20, 450, 205, 84, "«device»", "DNS", fill=WHITE)
    d.lines(30, 500, ["vocalscope domain name", "A/AAAA → VPS IP"], size=S, step=19)

    # VPS
    node(d, 260, 108, 710, 578, "«device»", "VPS · Hetzner Cloud CPX42 (8 shared vCPU, 16 GB)",
         fill=FAINT, depth=14)
    node(d, 272, 146, 686, 532, "«executionEnvironment»", "Ubuntu 26.04 LTS", fill=WHITE, depth=8)
    node(d, 284, 182, 662, 488, "«executionEnvironment»", "Docker Engine 29 + Compose v5", fill=TEAL,
         depth=8)

    def box(x, y, w, h, name, info, arts=(), dashed=False, fill=BLUE):
        node(d, x, y, w, h, "«container»", name, fill=fill, depth=7, dashed=dashed)
        for i, v in enumerate(info):
            d.text(x + 10, y + 40 + 19 * i, v, S)
        ay = y + 48 + 19 * (len(info) - 1)
        for i, a in enumerate(arts):
            art(d, x + 8, ay + 34 * i, w - 16, a)
        return Box(x, y, w, h)

    caddy = box(296, 222, 180, 146, "caddy", ["Caddy 2.11 · :443, :80", "TLS, rate limit"], ["vocalscope-web"])
    api = box(515, 222, 200, 146, "api", ["FastAPI · Python 3.14", "Uvicorn :8000 · volume: ledger"],
              ["vocalscope-api", "alembic migrations"])
    wrk = box(754, 222, 180, 146, "worker", ["Python 3.14", "lease 60 s, heartbeat"], ["vocalscope-worker"])
    pg = box(296, 446, 180, 76, "postgres", ["PostgreSQL 18 · :5432", "volume: pg_data"])
    ga = box(525, 446, 180, 76, "garage", ["Garage 2.6 · S3 :3900", "3 private buckets"])
    bk = box(754, 446, 180, 92, "backup", ["pgBackRest + restic", "daily + WAL", "volume: ledger"])
    ops = box(296, 566, 638, 70, "ops profile", ["prometheus · grafana · loki 3.x · alloy  (compose --profile ops)",
                                                 "grafana: on edge and egress networks"],
              dashed=True, fill=WHITE)

    # Ağlar
    d.comm_path([caddy.bottom(), (caddy.cx, 384), (560, 384), (560, api.b)], None)
    d.label(473, 401, "edge · HTTP :8000", S)
    bus = 418
    d.line([(pg.cx, bus), (wrk.cx + 60, bus)], width=2.4)
    d.label(690, bus - 8, "internal", S, anchor="start", weight=700)
    for x, top, lab in ((api.x + 140, api.b, None), (wrk.cx + 60, wrk.b, None), (pg.cx, pg.y, "TCP/5432"),
                        (ga.cx, ga.y, "S3/HTTP :3900"), (bk.cx, bk.y, None)):
        lo, hi = sorted((top, bus))
        d.line([(x, lo), (x, hi)])
        if lab:
            d.label(x + 6, 435, lab, S, anchor="start")
    d.line([(740, ops.y), (740, bus)], dashed=True)
    d.label(746, 556, "scrape · log", S, anchor="start")

    # İstemci yolları
    d.line([(225, 176), (242, 176), (242, 280), (caddy.x, 280)])
    d.line([(225, 345), (242, 345), (242, 280)])
    d.label(236, 262, "HTTPS · TLS 1.3 · :443", S, anchor="end")
    d.dependency([(110, 394), (110, 437)], None)
    d.label(118, 422, "name resolution", S, anchor="start")

    # Uzak düğümler
    node(d, 1040, 112, 180, 150, "«device»", "Anthropic", fill=AMBER)
    d.lines(1050, 162, ["Messages API", "HTTPS · JSON schema", "allow-listed numbers only", "4 s time limit"],
            size=S, step=19)
    node(d, 1040, 330, 180, 220, "«device»", "Storage Box", fill=AMBER)
    d.text(1050, 380, "oldest backup ≤ 28 days", S)
    d.text(1050, 399, "(limit 30 days)", S)
    for i, a in enumerate(["restic repository", "pgBackRest archive", "deletion ledger"]):
        art(d, 1048, 413 + 34 * i, 164, a)
    d.text(1050, 535, "ledger: append-only", S, color=MUTED)
    d.line([(api.r - 20, api.y), (api.r - 20, 204), (1040, 204)])
    d.label(830, 198, "egress · HTTPS · TLS 1.3", S)
    d.line([(bk.r, bk.cy), (1040, bk.cy)])
    d.label(1012, bk.cy - 8, "egress", S)
    d.label(1012, bk.cy + 18, "SFTP", S)

    note(d, 20, 566, "Image: ghcr.io/…/vocalscope-*", "pulled by @sha256:… digest.",
         "Only caddy opens 80/443;", "postgres, garage: internal.",
         "egress: api, backup, grafana.", w=None)
    d.write()


# ---------------------------------------------------------------------------
# U10 · Profil
# ---------------------------------------------------------------------------

def stype(d, x, y, w, name, tags=(), cons=(), *, keyword="«stereotype»", fill=WHITE):
    """Stereotip ya da üstsınıf kutusu: başlık, etiket tanımları ve kısıt bölmesi."""
    step = line_step(S)
    h = 56 + (step * len(tags) + 8 if tags else 0) + (step * len(cons) + 8 if cons else 0)
    d.rect(x, y, w, h, fill)
    d.text(x + w / 2, y + 21, keyword, 15, anchor="middle", color=MUTED)
    d.text(x + w / 2, y + 45, name, 17, anchor="middle", weight=700)
    top = y + 56
    for group in (tags, _cons(cons)):
        if not group:
            continue
        d.line([(x, top), (x + w, top)], width=1.2 if group is not tags else 1.7)
        for i, v in enumerate(group):
            d.text(x + 10, top + step * (i + 1) - 1, v, S)
        top += step * len(group) + 8
    return Box(x, y, w, h)


def extension(d, points):
    """Uzantı (extension): sürekli çizgi, dolu üçgen üstsınıf ucunda."""
    d.line(points, arrow="dolu", width=1.8)


def profile():
    d = Diagram("10", "Profile", "The VocalScope profile and its application",
                "The VocalScope profile extends the UML Class metaclass with the stereotypes PrivateAudio, "
                "Evidence and Versioned, and the UML Property metaclass with the stereotype Sensitive. The "
                "Data Model package applies the profile: AttemptAudio is marked private audio, "
                "ReferenceVersion private and versioned audio, Analysis versioned, and Finding evidence. Tag "
                "values carry the 24-hour active and 30-day backup retention, the owner scope, and the "
                "requirement that evidence has an interval and a version.", 700, width=1240)

    prof = pkg(d, 20, 96, 720, 590, "«profile» VocalScope", outer=True, fill=FAINT)
    pkg(d, 800, 96, 420, 590, "Data Model", outer=True, fill="#f4faf8")
    d.dependency([(800, 300), (740, 300)], None)
    d.label(770, 292, "«apply»", S)

    cls = stype(d, 290, 140, 200, "UML::Class", keyword="«metaclass»", fill=BLUE)
    prop = stype(d, 400, 560, 180, "UML::Property", keyword="«metaclass»", fill=BLUE)

    pa = stype(d, 36, 270, 240, "PrivateAudio",
               ["retentionActive: Duration = 24 h", "retentionBackup: Duration = 30 d", "accessScope: Scope = owner"],
               ["playback ⇒ owner ∧ session", "deletion ⇒ tombstone"])
    ev = stype(d, 290, 270, 230, "Evidence", ["requiresWindow: Boolean = true", "requiresVersion: Boolean = true"],
               ["publish ⇒ window, version,", "  measurement ≠ null"])
    ve = stype(d, 534, 270, 192, "Versioned", ["versionField: String"], ["rows are immutable", "request ⇒ new version"])
    se = stype(d, 36, 540, 240, "Sensitive", ["maskInEvidence: Boolean = true"],
               ["not sent out or reported"])
    enum(d, 600, 440, "Scope", ["owner"], w=120)

    extension(d, [pa.top(), (pa.cx, 236), (330, 236), (330, cls.b)])
    extension(d, [ev.top(), (ev.cx, cls.b)])
    extension(d, [ve.top(), (ve.cx, 236), (450, 236), (450, cls.b)])
    extension(d, [se.right(30), (prop.x, se.y + 30)])

    aa = klass(d, 814, 140, "AttemptAudio", ["- durationMs: int", "- sha256: Sha256"], [],
               ["retentionActive = 24 h", "retentionBackup = 30 d", "accessScope = owner"],
               stereotype="«PrivateAudio»", w=200, fill=TEAL)
    rv = klass(d, 814, 400, "ReferenceVersion", ["- version: int", "- durationMs: int [0..1]"], [],
               ["retentionActive = 24 h", "retentionBackup = 30 d", "accessScope = owner",
                "versionField = \"version\""], stereotype="«PrivateAudio, Versioned»", w=200, fill=TEAL)
    an = klass(d, 1022, 140, "Analysis", ["- version: int", "- state: WorkState"], [],
               ["versionField = \"version\""], stereotype="«Versioned»", w=186, fill=TEAL)
    fi = klass(d, 1022, 340, "Finding", ["- id: UUID"], [], ["requiresWindow = true", "requiresVersion = true"],
               stereotype="«Evidence»", w=186, fill=TEAL)
    ac = klass(d, 1022, 528, "Account", ["«Sensitive» - email: String"], [], [], w=186, fill=TEAL)
    d.write()


FIGURES = {
    "04": classes,
    "04b": reference_classes,
    "04c": history_classes,
    "05": objects,
    "06": packages,
    "07": components,
    "08": composite_structure,
    "09": deployment,
    "10": profile,
}
