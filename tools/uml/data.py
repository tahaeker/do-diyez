"""Veri şekilleri: fiziksel varlık–ilişki (E01, E03, E03b) ve veri akışı (E02).

Varlık–ilişki şekilleri tablo, sütun, tür, anahtar ve çokluk bilgisini çizim anında
``docs/tasarim/sozlesmeler/veri-modeli.sql`` dosyasından okur. Böylece şekil şemadan
kopamaz: bir şekilde adı geçen sütun şemada yoksa ya da şemaya eklenen bir yabancı
anahtar o levhada çizilmemişse üretim hata verir.

Kısa örnek::

    S = schema()
    S["measurements"].fks[0].cols   # ['window_id', 'owner_id', 'attempt_id', 'analysis_id']
    relations(S)                    # [Rel(child, number, parent, child_card, parent_card), ...]
"""

import re
from functools import lru_cache
from pathlib import Path

from .core import Diagram, BLUE, TEAL, WHITE, LINE, MUTED, text_width

SQL_PATH = Path(__file__).resolve().parents[2] / "docs" / "tasarim" / "sozlesmeler" / "veri-modeli.sql"

# ---------------------------------------------------------------------------
# SQL ayrıştırıcı (yalnız standart kitaplık)
# ---------------------------------------------------------------------------


class Column:
    def __init__(self, name, type_, nn):
        self.name, self.type, self.nn = name, type_, nn
        self.pk = False


class ForeignKey:
    def __init__(self, cols, ref, ref_cols, deferred=False):
        self.cols, self.ref, self.ref_cols, self.deferred = cols, ref, ref_cols, deferred
        self.number = None  # tabloda birden çok FK varsa SQL sırasıyla 1, 2, …


class Table:
    def __init__(self, name):
        self.name = name
        self.columns = []
        self.pk = []
        self.fks = []
        self.uniques = []
        self.checks = []

    def col(self, name):
        for c in self.columns:
            if c.name == name:
                return c
        raise KeyError(f"{self.name}.{name} veri-modeli.sql içinde yok")


def _split_top(body):
    """Virgülle ayrılmış öğeleri parantez ve tırnak derinliğine bakarak böler."""
    out, cur, depth, quote = [], [], 0, False
    for ch in body:
        if ch == "'":
            quote = not quote
        if not quote:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                out.append("".join(cur).strip())
                cur = []
                continue
        cur.append(ch)
    if "".join(cur).strip():
        out.append("".join(cur).strip())
    return out


def _names(s):
    return [c.strip() for c in s.split(",")]


def parse_schema(text):
    """``CREATE TABLE`` ve ``ALTER TABLE … ADD CONSTRAINT … FOREIGN KEY`` bloklarını okur."""
    sql = re.sub(r"--[^\n]*", "", text)
    tables = {}
    for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\);", sql, re.S):
        t = Table(m.group(1))
        for item in _split_top(m.group(2)):
            flat = " ".join(item.split())
            up = flat.upper()
            if up.startswith("PRIMARY KEY"):
                t.pk = _names(re.search(r"\((.*?)\)", flat).group(1))
            elif up.startswith("FOREIGN KEY"):
                fm = re.match(r"FOREIGN KEY \((.*?)\) REFERENCES (\w+)\s*\((.*?)\)", flat, re.I)
                t.fks.append(ForeignKey(_names(fm.group(1)), fm.group(2), _names(fm.group(3))))
            elif up.startswith("UNIQUE"):
                t.uniques.append(_names(re.match(r"UNIQUE(?: NULLS NOT DISTINCT)? \((.*?)\)", flat, re.I).group(1)))
            elif up.startswith("CHECK"):
                t.checks.append(flat)
            else:
                cm = re.match(r"(\w+)\s+(\w+)(.*)", flat)
                name, type_, rest = cm.groups()
                col = Column(name, type_, bool(re.search(r"\bNOT NULL\b", rest, re.I)))
                if re.search(r"\bPRIMARY KEY\b", rest, re.I):
                    t.pk = [name]
                if re.search(r"\bUNIQUE\b", rest, re.I):
                    t.uniques.append([name])
                rm = re.search(r"\bREFERENCES (\w+)\s*\((\w+)\)", rest, re.I)
                if rm:
                    t.fks.append(ForeignKey([name], rm.group(1), [rm.group(2)]))
                ck = re.search(r"\bCHECK\s*(\(.*\))", rest, re.I)
                if ck:
                    t.checks.append("CHECK " + ck.group(1))
                t.columns.append(col)
        tables[t.name] = t
    for m in re.finditer(r"ALTER TABLE (\w+) ADD CONSTRAINT \w+\s+FOREIGN KEY \((.*?)\) "
                         r"REFERENCES (\w+)\s*\((.*?)\)([^;]*);", sql, re.S):
        tables[m.group(1)].fks.append(ForeignKey(_names(m.group(2)), m.group(3), _names(m.group(4)),
                                                 deferred="DEFERRABLE" in m.group(5).upper()))
    for t in tables.values():
        for c in t.columns:
            c.pk = c.name in t.pk
            c.nn = c.nn or c.pk
        if len(t.fks) > 1:
            for i, fk in enumerate(t.fks, 1):
                fk.number = i
        for fk in t.fks:
            for c in fk.cols:
                t.col(c)
            for c in fk.ref_cols:
                tables[fk.ref].col(c)
    return tables


@lru_cache(maxsize=1)
def schema():
    """Şemayı bir kez ayrıştırıp ``{tablo_adı: Table}`` döndürür."""
    return parse_schema(SQL_PATH.read_text(encoding="utf-8"))


def require_check(table, pattern):
    """Şekildeki CHECK notunun şemada gerçekten bulunduğunu denetler."""
    flat = [" ".join(c.split()) for c in table.checks]
    if not any(re.search(pattern, c) for c in flat):
        raise ValueError(f"{table.name}: CHECK bulunamadı: {pattern}")


class Rel:
    """Çizilecek bir ilişki. ``child`` FK taşıyan tablodur."""

    def __init__(self, child, fk, child_card, parent_card):
        self.child, self.fk, self.parent = child, fk, fk.ref
        self.child_card, self.parent_card = child_card, parent_card

    @property
    def key(self):
        return (self.child, self.fk.number or 1)

    @property
    def tag(self):
        return f"FK{self.fk.number}" if self.fk.number else None


def relations(S):
    """FK'lardan kaz ayağı çoklukları türetir.

    Ebeveyn ucu: FK sütunlarının hepsi NOT NULL ise 1, değilse 0..1. Çocuk ucu: FK
    sütunları çocuğun bir anahtarını kapsıyorsa 0..1, değilse 0..*. İki tablo
    birbirine NOT NULL FK ile bağlıysa (attempts ↔ attempt_audio) tek 1—1 çizgisi döner.
    """
    out, seen = [], set()
    for t in S.values():
        for fk in t.fks:
            parent = S[fk.ref]
            nn = all(t.col(c).nn for c in fk.cols)
            single = any(set(k) <= set(fk.cols) for k in [t.pk] + t.uniques)
            mutual = [f2 for f2 in parent.fks if f2.ref == t.name and all(parent.col(c).nn for c in f2.cols)]
            pair = frozenset((t.name, parent.name))
            if mutual and nn and single:
                if pair in seen:
                    continue
                seen.add(pair)
                fk_main = fk if not fk.deferred else mutual[0]
                child = t.name if not fk.deferred else parent.name
                out.append(Rel(child, fk_main, "1", "1"))
                continue
            out.append(Rel(t.name, fk, "0..1" if single else "0..*", "1" if nn else "0..1"))
    return out


# ---------------------------------------------------------------------------
# Tablo çizimi
# ---------------------------------------------------------------------------

FONT = 14          # sütun satırı yazı boyu
HEAD = 15          # tablo adı
ZONES = {
    # bölge: (arka plan, başlık dolgusu, etiket rengi)
    "Identity": ("#f4f6f9", "#dde4ee", "#3c516b"),
    "Catalog": ("#f7f5fc", "#e4def3", "#4f4277"),
    "Reference": ("#fffaf0", "#fbe5bd", "#7a5414"),
    "Attempts": ("#f1f7fd", "#d3e6f8", "#1f5288"),
    "Evidence": ("#f0f9f5", "#cdebe0", "#1d5e4b"),
    "History": ("#f5f9ee", "#dfecc9", "#4a5d22"),
    "Operations": ("#fcf4f3", "#f3d8d3", "#8a3b2f"),
}
TABLE_ZONE = {
    "accounts": "Identity", "sessions": "Identity", "goals": "Catalog",
    "reference_sources": "Reference", "reference_versions": "Reference", "reference_track_segments": "Reference",
    "attempts": "Attempts", "attempt_audio": "Attempts", "analyses": "Attempts",
    "analysis_reference_inputs": "Attempts", "analysis_track_segments": "Attempts",
    "evidence_windows": "Evidence", "measurements": "Evidence", "findings": "Evidence",
    "history_summaries": "History", "summary_evidence": "History",
    "idempotency_records": "Operations", "deletion_tombstones": "Operations",
}
PATH = "#e0662f"        # KAB-24 sorgu yolu
PATH_ROW = "#fde6da"


def col_flags(t, c):
    """``(anahtar, NN)`` metni. UK yalnız birincil anahtarı kapsamayan benzersizliklerde yazılır.

    Tabloda birden çok FK varsa numara SQL sırasıdır (FK1,4 = 1. ve 4. FK'nın sütunu).
    """
    keys = []
    if c.pk:
        keys.append("PK")
    nums = [fk.number for fk in t.fks if c.name in fk.cols]
    if nums:
        keys.append("FK" + ",".join(str(n) for n in nums if n) if any(nums) else "FK")
    ukeys = [u for u in t.uniques if not set(t.pk) <= set(u)]
    hits = [i for i, u in enumerate(ukeys, 1) if c.name in u]
    if hits:
        keys.append("UK" + (",".join(map(str, hits)) if len(ukeys) > 1 else ""))
    return " ".join(keys), ("NN" if c.nn else "")


class Tab:
    """Çizilmiş tablonun geometrisi."""

    def __init__(self, name, x, y, w, cols, step, header):
        self.name, self.x, self.y, self.w = name, x, y, w
        self.cols, self.step, self.header = cols, step, header
        self.h = header + 4 + step * len(cols)

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    def ry(self, col):
        """Sütun satırının dikey ortası."""
        return self.y + self.header + 2 + self.step * self.cols.index(col) + self.step / 2


def _key_w(t, cols):
    return max(30, round(max(text_width(col_flags(t, t.col(c))[0], FONT, 700) for c in cols) + 12))


NN_W = round(text_width("NN", FONT, 700) + 12)


def natural_width(S, name, cols=None, *, stub=False):
    t = S[name]
    cols = cols or [c.name for c in t.columns]
    body = max(text_width(c, FONT, 700 if t.col(c).pk else 400) + 12 + text_width(t.col(c).type, FONT)
               for c in cols)
    head = text_width(name + (" · E03" if stub else ""), HEAD, 700) + 24
    return int(max(head, _key_w(t, cols) + 8 + body + 8 + NN_W))


def draw_table(d, S, name, x, y, w, cols=None, *, step=16, header=26, stub=None, path=False, head_fill=None):
    """Fiziksel tabloyu çizer: anahtar | ad … tür | NN. ``Tab`` döndürür.

    ``stub`` başka levhadaki tablonun yalnız hedef sütunlarını kesik çerçeveyle gösterir
    (değer: başlığa eklenecek levha kodu). ``path`` çerçeveyi KAB-24 rengiyle kalınlaştırır.
    """
    t = S[name]
    cols = list(cols or [c.name for c in t.columns])
    for c in cols:
        t.col(c)
    tab = Tab(name, x, y, w, cols, step, header)
    zone = ZONES[TABLE_ZONE[name]]
    key_w = _key_w(t, cols)
    d.rect(x, y, w, tab.h, WHITE, stroke=LINE if not path else PATH, width=1.7 if not path else 2.6,
           dashed=bool(stub))
    d.rect(x, y, w, header, head_fill or zone[1], stroke=LINE if not path else PATH,
           width=1.2 if not path else 2.6, dashed=bool(stub))
    label = f"{name} · {stub}" if stub else name
    d.text(round(x + w / 2, 1), y + header / 2 + 5.5, label, HEAD, anchor="middle", weight=700)
    top = y + header + 2
    d.line([(x + key_w, top), (x + key_w, tab.bottom - 2)], color="#b7c4d3", width=1)
    d.line([(x + w - NN_W, top), (x + w - NN_W, tab.bottom - 2)], color="#b7c4d3", width=1)
    for i, cname in enumerate(cols):
        c = t.col(cname)
        key, nn = col_flags(t, c)
        base = round(top + step * i + step / 2 + FONT * 0.36, 1)
        if key:
            d.text(x + 6, base, key, FONT, weight=700, color=MUTED)
        d.text(x + key_w + 8, base, cname, FONT, weight=700 if c.pk else 400, underline=c.pk)
        d.text(x + w - NN_W - 8, base, c.type, FONT, anchor="end", color=MUTED)
        if nn:
            d.text(round(x + w - NN_W / 2, 1), base, nn, FONT, anchor="middle", weight=700, color=MUTED)
    return tab


def zone_box(d, x, y, w, h, zone, label=None, *, right=False):
    bg, _, ink = ZONES[zone]
    d.rect(x, y, w, h, bg, radius=12, stroke=ink, width=1.1)
    if right:
        d.text(x + w - 12, y + 19, label or zone, 15, anchor="end", weight=700, color=ink)
    else:
        d.text(x + 12, y + 19, label or zone, 15, weight=700, color=ink)


def link(d, rel, points, *, path=False, tag=True, tag_at=None):
    """Kaz ayağı çizgisi; ``points[0]`` FK taşıyan tablonun kenarıdır."""
    if path:
        coords = " ".join(f"{x},{y}" for x, y in points)
        d.items.append(f'<polyline points="{coords}" fill="none" stroke="{PATH}" stroke-width="8" '
                       f'stroke-opacity="0.38" stroke-linecap="round" stroke-linejoin="round"/>')
    d.er_link(points, rel.child_card, rel.parent_card)
    if tag and rel.tag:
        if tag_at is None:
            (x0, y0), (x1, y1) = points[0], points[1]
            sx = 1 if x1 > x0 else -1
            tag_at = (x0 + sx * 30, y0 - 6)
            anchor = "start" if sx > 0 else "end"
        else:
            anchor = tag_at[2] if len(tag_at) > 2 else "middle"
        d.label(tag_at[0], tag_at[1], rel.tag, 14, anchor=anchor, color=MUTED, weight=700)


class Router:
    """Levhadaki ilişkileri anahtarla bulur, çizilmeyen ilişki kalırsa hata verir."""

    def __init__(self, S, tables, owned=None):
        owned = set(tables) if owned is None else set(owned)
        self.rels = {r.key: r for r in relations(S) if r.child in owned and r.parent in tables}
        self.done = set()

    def __call__(self, child, number=1):
        key = (child, number)
        self.done.add(key)
        return self.rels[key]

    def check(self, code):
        missing = set(self.rels) - self.done
        if missing:
            raise ValueError(f"{code}: çizilmemiş ilişki: {sorted(missing)}")


def hv(p, q, x=None):
    """Yatay–dikey–yatay kırık çizgi: p'den x'e, dikey, q'ya."""
    x = x if x is not None else (p[0] + q[0]) / 2
    return [p, (x, p[1]), (x, q[1]), q]


# ---------------------------------------------------------------------------
# E01 · Kanıt zinciri
# ---------------------------------------------------------------------------

E01_COLS = {
    "accounts": ["id", "email"],
    "attempts": ["id", "owner_id", "selected_reference_version_id", "deleted_at"],
    "attempt_audio": ["attempt_id", "owner_id", "object_key", "duration_ms"],
    "analyses": ["id", "owner_id", "attempt_id", "attempt_duration_ms", "version",
                 "start_ms", "end_ms", "semitones", "state"],
    "analysis_reference_inputs": ["analysis_id", "owner_id", "attempt_id", "attempt_duration_ms",
                                  "reference_version_id", "reference_duration_ms", "attempt_anchor_ms",
                                  "reference_anchor_ms", "state"],
    "reference_versions": ["id", "version", "duration_ms", "reference_id"],
    "evidence_windows": None,
    "measurements": None,
    "findings": None,
}


def physical_er():
    S = schema()
    W, H = 1240, 700
    d = Diagram("E01", "Entity–relationship", "Evidence chain",
                "The evidence chain from a finding to an account in the PostgreSQL schema; tables, columns, types "
                "and keys are generated from veri-modeli.sql. findings, measurements and evidence_windows are "
                "linked by composite foreign keys that carry the owner, attempt and analysis IDs together, "
                "analyses pins the duration of the original audio through attempt_audio, and attempts and "
                "attempt_audio are one-to-one through a deferred reverse FK. The orange path is the KAB-24 query "
                "join of finding, measurement, window, analysis, audio, attempt and account; at most one "
                "reference input per analysis links to a reference_versions version.",
                H, width=W)
    cols = {k: v or [c.name for c in S[k].columns] for k, v in E01_COLS.items()}
    width = lambda names: max(natural_width(S, n, cols[n]) for n in names)
    c1 = ["accounts", "attempts", "attempt_audio"]
    c2 = ["analyses", "analysis_reference_inputs", "reference_versions"]
    c3 = ["evidence_windows", "measurements", "findings"]
    w1, w2, w3 = width(c1), width(c2), width(c3)
    x1 = 72
    x2 = x1 + w1 + 100
    x3 = x2 + w2 + 80
    assert x3 + w3 + 44 <= W, (x3, w3)
    on_path = {"findings", "measurements", "evidence_windows", "analyses", "attempt_audio", "attempts", "accounts"}
    t = {}

    def stack(names, x, w, y, gaps):
        for name, gap in zip(names, gaps):
            t[name] = draw_table(d, S, name, x, y, w, cols[name], path=name in on_path)
            y = t[name].bottom + gap

    y0 = 88
    stack(c1, x1, w1, y0, [48, 30, 0])
    stack(c2, x2, w2, y0, [48, 24, 0])
    stack(c3, x3, w3, y0, [22, 22, 0])
    R = Router(S, set(E01_COLS))
    A, AU, AN = t["accounts"], t["attempts"], t["attempt_audio"]
    N, RI, RV = t["analyses"], t["analysis_reference_inputs"], t["reference_versions"]
    EV, M, F = t["evidence_windows"], t["measurements"], t["findings"]

    # Kanıt sütunu: measurements → evidence_windows sağ şeritte, findings → measurements solda
    link(d, R("measurements"), hv((M.right, M.ry("window_id")), (EV.right, EV.ry("id")), EV.right + 28), path=True)
    link(d, R("findings"), hv((F.x, F.ry("measurement_id")), (M.x, M.ry("id")), M.x - 28), path=True)
    # evidence_windows → analyses (FK1) ve → analysis_reference_inputs (FK2)
    xm = N.right + 26
    link(d, R("evidence_windows", 1), hv((EV.x, EV.ry("analysis_id")), (N.right, N.ry("id")), xm), path=True,
         tag_at=(EV.x - 8, EV.ry("analysis_id") - 7, "end"))
    link(d, R("evidence_windows", 2), hv((EV.x, EV.ry("reference_version_id")),
                                         (RI.right, RI.ry("analysis_id")), xm),
         tag_at=(EV.x - 8, EV.ry("reference_version_id") - 7, "end"))
    # analysis_reference_inputs: FK1 dikey analyses'a, FK2 sağ şeritte reference_versions'a
    xv = N.x + 110
    link(d, R("analysis_reference_inputs", 1), [(xv, RI.y), (xv, N.bottom)],
         tag_at=(xv + 8, RI.y - 14, "start"))
    link(d, R("analysis_reference_inputs", 2), hv((RI.right, RI.ry("reference_version_id")),
                                                  (RV.right, RV.ry("id")), xm),
         tag_at=(RI.right + 30, RI.ry("reference_version_id") + 17, "start"))
    # analyses → attempt_audio (FK2) ve attempts → reference_versions (FK3): şerit 1–2
    link(d, R("analyses", 2), hv((N.x, N.ry("attempt_id")), (AN.right, AN.ry("attempt_id")), AN.right + 54),
         path=True, tag_at=(N.x - 8, N.ry("attempt_id") - 7, "end"))
    link(d, R("attempts", 3), hv((AU.right, AU.ry("selected_reference_version_id")), (RV.x, RV.ry("id")),
                                 AU.right + 32), tag_at=(AU.right + 4, AU.ry("selected_reference_version_id") - 7, "start"))
    # attempts → accounts (FK1, dikey) ve attempt_audio ↔ attempts (1—1, sol şerit)
    link(d, R("attempts", 1), [(A.x + 80, AU.y), (A.x + 80, A.bottom)], path=True,
         tag_at=(A.x + 88, AU.y - 14, "start"))
    link(d, R("attempt_audio"), hv((AN.x, AN.ry("attempt_id")), (AU.x, AU.ry("id")), AU.x - 30), path=True)
    # Bu levhada çizilmeyen hedefler: reference_sources ve goals (E03)
    sx = RV.x + 40
    d.er_link([(sx, RV.bottom), (sx, RV.bottom + 34)], "0..*", "1")
    d.text(sx + 12, RV.bottom + 30, "reference_id → reference_sources (E03)", 14, color=MUTED)
    R.check("E01")

    # Lejant
    lx = 520
    d.text(lx, 36, "PK primary · FKn columns with the same number form one composite FK · UK unique · NN not null",
           14, color=MUTED)
    d.items.append(f'<line x1="{lx + 4}" y1="56" x2="{lx + 40}" y2="56" stroke="{PATH}" stroke-width="8" '
                   f'stroke-opacity="0.38" stroke-linecap="round"/>')
    d.text(lx + 50, 61, "KAB-24 query path: finding → measurement → window → analysis → audio → attempt → account", 14)

    checks = [
        ("analyses", r"start_ms >= 0 AND end_ms > start_ms AND end_ms <= attempt_duration_ms",
         ["analyses: 0 ≤ start_ms < end_ms ≤ attempt_duration_ms"]),
        ("evidence_windows", r"start_ms >= analysis_start_ms AND end_ms > start_ms AND end_ms <= analysis_end_ms",
         ["evidence_windows:", "   analysis_start_ms ≤ start_ms < end_ms ≤ analysis_end_ms"]),
        ("evidence_windows", r"num_nonnulls\(reference_version_id, reference_duration_ms, reference_start_ms, "
                             r"reference_end_ms\) IN \(0, 4\)",
         ["   the four reference_* fields are all null or all set"]),
        ("evidence_windows", r"reference_start_ms >= 0 AND reference_end_ms > reference_start_ms "
                             r"AND reference_end_ms <= reference_duration_ms",
         ["   0 ≤ reference_start_ms < reference_end_ms", "   reference_end_ms ≤ reference_duration_ms"]),
        ("analysis_reference_inputs", r"attempt_anchor_ms >= 0 AND attempt_anchor_ms < attempt_duration_ms",
         ["analysis_reference_inputs:", "   0 ≤ attempt_anchor_ms < attempt_duration_ms"]),
        ("analysis_reference_inputs", r"reference_anchor_ms >= 0 AND reference_anchor_ms < reference_duration_ms",
         ["   0 ≤ reference_anchor_ms < reference_duration_ms"]),
        ("measurements", r"code = 'transition_delay' AND unit = 'ms'",
         ["measurements: code and unit match (transition_delay → ms)"]),
    ]
    nx, ny = 16, AN.bottom + 24
    nw = AU.right + 26 - nx
    lines = []
    for tname, pattern, textlines in checks:
        require_check(S[tname], pattern)
        lines += textlines
    d.note_on(nx, ny, nw, "CHECK constraints (veri-modeli.sql)", *lines, size=14)
    d.write()


# ---------------------------------------------------------------------------
# E02 · Dış açıklama sınırı (Gane–Sarson veri akışı, düzey 1)
# ---------------------------------------------------------------------------

def _store(d, x, y, w, sid, label, sub=None, *, h=52):
    """İki satırlı veri deposu: sağı açık kutu, solda kimlik bölmesi."""
    d.rect(x, y, w, h, WHITE, stroke="none")
    d.line([(x + w, y), (x, y), (x, y + h), (x + w, y + h)], width=2)
    d.line([(x + 44, y), (x + 44, y + h)], width=1.4)
    d.text(x + 22, y + h / 2 + 5, sid, 15, anchor="middle", weight=700)
    if sub:
        d.text(x + 54, y + 22, label, 15, weight=700)
        d.text(x + 54, y + 42, sub, 14, color=MUTED)
    else:
        d.text(x + 54, y + h / 2 + 5, label, 15, weight=700)


def external_dfd():
    W, H = 1240, 700
    d = Diagram("E02", "Data flow", "External explanation boundary",
                "Gane–Sarson level 1 data flow: the server selects the measurement and clip from PostgreSQL, "
                "builds a new payload with the allow-list catalogue, and sends the external explanation "
                "service only the goalCode and transitionDelay{value, unit} fields, for example "
                "{\"goalCode\":\"note_transition\",\"transitionDelay\":{\"value\":220,\"unit\":\"ms\"}}. "
                "The data stores are named DS1–DS4. The suggested text comes back as JSON and is checked "
                "against the measurement that was sent; an inconsistent value or direction is discarded, and a "
                "4-second timeout or a disabled service falls back to the local template. Private audio is "
                "served from Garage only as an authorised clip from the same origin; the audit log keeps "
                "anonymous counters, not content.", H, width=W)
    d.text(470, 36, "Gane–Sarson: rounded box process · open-ended box data store · shadowed box external entity",
           14, color=MUTED)
    d.text(470, 58, "Dashed red frame: VocalScope trust boundary. The only flow to the external service is the allowed payload.",
           14, color=MUTED)
    d.trust_boundary(212, 86, 806, 606, "VocalScope trust boundary (server and private stores)")
    pw, ph = 190, 92
    P = {"1.0": (250, 214), "2.0": (540, 214), "3.0": (800, 214), "5.0": (540, 364), "6.0": (250, 512),
         "4.0": (800, 512)}
    labels = {"1.0": ["Select clip and", "measurement"], "2.0": ["Build payload", "with allow-list"],
              "3.0": ["External call", "(time limit 4 s)"], "4.0": ["Verify", "the response"],
              "5.0": ["Local", "template"], "6.0": ["Present explanation", "and clip link"]}
    for k, (x, y) in P.items():
        d.dfd_process(x, y, pw, ph, k, labels[k], fill=TEAL if k in ("5.0", "6.0") else BLUE)
    _store(d, 250, 120, 250, "DS1", "PostgreSQL", "measurements, findings")
    _store(d, 540, 120, 250, "DS3", "Allow-list catalogue", "goal code, measure name, unit")
    _store(d, 250, 636, 230, "DS2", "Garage", "private audio")
    _store(d, 760, 636, 230, "DS4", "Audit log", "anonymous counters")
    d.dfd_external(22, 330, 168, 80, "Recording owner", "(browser)")
    d.dfd_external(1058, 214, 160, 92, "External", "explanation", "service")

    def L(x, y, text, anchor="middle", size=15):
        d.label(x, y, text, size, anchor=anchor)

    # Kayıt sahibi ↔ süreçler
    d.data_flow([(150, 330), (150, 252), (250, 252)])
    L(142, 228, "explanation request", "end", 14)
    L(142, 245, "(findingId)", "end", 14)
    d.data_flow([(250, 576), (62, 576), (62, 415)])
    L(70, 470, "explanation text,", "start", 14)
    L(70, 487, "clip link", "start", 14)
    L(70, 504, "(/api/v1 path)", "start", 14)
    # Depolardan okuma
    d.data_flow([(345, 172), (345, 214)])
    L(353, 199, "authorised measurement", "start", 14)
    d.data_flow([(665, 172), (665, 214)])
    L(673, 199, "allowed fields", "start", 14)
    # Ana hat
    d.data_flow([(440, 252), (540, 252)])
    L(490, 244, "selected measurement", size=14)
    d.data_flow([(730, 252), (800, 252)])
    L(765, 244, "allowed payload", size=14)
    # Sınırı geçen akışlar
    d.data_flow([(990, 240), (1058, 240)])
    L(1138, 166, "goalCode,", size=15)
    L(1138, 186, "transitionDelay{value, unit}", size=15)
    L(1138, 204, "(outbound only)", size=14)
    d.data_flow([(1058, 284), (990, 284)])
    L(1138, 330, "suggested text", size=15)
    L(1138, 349, "(JSON)", size=15)
    # Süre aşımı, doğrulama, ret
    d.data_flow([(830, 306), (830, 396), (730, 396)])
    L(838, 334, "timeout (4 s)", "start", 14)
    L(838, 351, "or error", "start", 14)
    d.data_flow([(960, 306), (960, 512)])
    L(952, 420, "suggested text,", "end", 14)
    L(952, 437, "measurement sent", "end", 14)
    d.data_flow([(800, 534), (764, 534), (764, 428), (730, 428)])
    L(772, 484, "inconsistent value/direction → discard", "start", 14)
    d.data_flow([(635, 306), (635, 364)])
    L(643, 340, "service disabled", "start", 14)
    # Yerel yol
    d.data_flow([(410, 306), (410, 382), (540, 382)])
    L(475, 374, "valid local measurement", size=14)
    d.data_flow([(540, 436), (380, 436), (380, 512)])
    L(460, 456, "local explanation", size=14)
    d.data_flow([(290, 306), (290, 512)])
    L(298, 404, "clip", "start", 14)
    L(298, 421, "window", "start", 14)
    d.data_flow([(800, 572), (440, 572)])
    L(620, 564, "verified text", size=14)
    # Ses ve sayaçlar
    d.data_flow([(345, 636), (345, 604)])
    L(355, 626, "authorised clip (same origin)", "start", 14)
    d.data_flow([(895, 604), (895, 636)])
    L(903, 626, "accept/reject counter", "start", 14)
    d.data_flow([(700, 456), (700, 662), (760, 662)])
    L(708, 604, "fallback counter", "start", 14)
    # Yasak alanlar
    d.note_on(1026, 392, 196, "Never crosses:", "raw audio, transcript,", "free goal text,", "file name, time",
              "interval, IDs,", "links", size=14, fill="#fff0ee")
    d.note_on(1026, 540, 196, "Example payload (exact form):", '{"goalCode":', '"note_transition",',
              '"transitionDelay":', '{"value":220,', '"unit":"ms"}}', size=14)
    d.write()


# ---------------------------------------------------------------------------
# E03 ve E03b · 18 tablonun tamamı (iki levha)
# ---------------------------------------------------------------------------

LEGEND = "PK primary · FKn same-number columns = one composite FK (SQL order) · UK unique · NN not null"


def zone_poly(d, points, zone, label=None, at=None):
    bg, _, ink = ZONES[zone]
    d.polygon(points, bg, stroke=ink)
    x, y = at or (points[0][0] + 12, points[0][1] + 19)
    d.text(x, y, label or zone, 15, weight=700, color=ink)


def all_tables_1():
    S = schema()
    W, H = 900, 1176
    d = Diagram("E03", "Entity–relationship", "18 tables (1/2): identity, reference, attempt",
                "Of the 18 tables of the PostgreSQL schema, the 11 tables in the identity, catalog, reference and "
                "attempt-analysis zones, with all columns, SQL types and PK, FK, UK, NN marks; the content is "
                "generated from veri-modeli.sql. accounts owns sessions, attempts and uploaded references; "
                "attempts and attempt_audio are one-to-one, analyses pins the audio duration with a composite FK, "
                "the analysis trace and at most one reference input link to the analysis, and the reference "
                "track segments link to a reference_versions version. The evidence, history and operations "
                "tables are on plate E03b.", H, width=W)
    T = {}
    full = lambda n: [c.name for c in S[n].columns]
    nw = lambda n: natural_width(S, n)
    wl = max(nw(n) for n in ("attempts", "attempt_audio", "analyses", "analysis_track_segments"))
    wr = max(nw(n) for n in ("reference_sources", "reference_versions", "reference_track_segments",
                             "analysis_reference_inputs"))
    xl, xr = 66, W - 60 - wr
    # Üst bant: Katalog ve Kimlik
    zone_box(d, 10, 88, 250, 160, "Catalog")
    zone_box(d, 268, 88, W - 10 - 268, 160, "Identity")
    T["goals"] = draw_table(d, S, "goals", 20, 112, 230)
    ga = nw("accounts")
    T["accounts"] = draw_table(d, S, "accounts", 282, 112, ga)
    T["sessions"] = draw_table(d, S, "sessions", W - 16 - nw("sessions"), 112, nw("sessions"))
    # Deneme ve analiz (L biçimli) ve Referans bölgeleri
    yz = 266
    ref_bottom = 838
    zone_poly(d, [(10, yz), (xr - 20, yz), (xr - 20, ref_bottom + 12), (W - 10, ref_bottom + 12),
                  (W - 10, H - 46), (10, H - 46)], "Attempts")
    zone_box(d, xr - 12, yz, W - 10 - (xr - 12), ref_bottom - yz, "Reference", right=True)
    y = yz + 26
    for n in ("attempts", "attempt_audio", "analyses", "analysis_track_segments"):
        T[n] = draw_table(d, S, n, xl, y, wl)
        y = T[n].bottom + 22
    y = yz + 26
    for n in ("reference_sources", "reference_versions", "reference_track_segments"):
        T[n] = draw_table(d, S, n, xr, y, wr)
        y = T[n].bottom + 22
    assert y - 22 <= ref_bottom - 6, y
    T["analysis_reference_inputs"] = draw_table(d, S, "analysis_reference_inputs", xr, ref_bottom + 36, wr)
    assert T["analysis_reference_inputs"].bottom <= H - 54
    assert T["analysis_track_segments"].bottom <= H - 54
    R = Router(S, set(T))
    G, A, SE = T["goals"], T["accounts"], T["sessions"]
    AU, AA, N, ATS = T["attempts"], T["attempt_audio"], T["analyses"], T["analysis_track_segments"]
    RS, RV, RTS, RI = (T["reference_sources"], T["reference_versions"], T["reference_track_segments"],
                       T["analysis_reference_inputs"])
    # Üst bant bağları
    link(d, R("sessions"), hv((SE.x, SE.ry("owner_id")), (A.right, A.ry("id"))))
    xa = (max(AU.x, A.x) + min(AU.right, A.right)) / 2
    link(d, R("attempts", 1), [(xa, AU.y), (xa, A.bottom)], tag_at=(xa + 8, AU.y - 10, "start"))
    xs = (max(RS.x, A.x) + min(RS.right, A.right)) / 2
    link(d, R("reference_sources"), [(xs, RS.y), (xs, A.bottom)])
    xg = (max(AU.x, G.x) + min(AU.right, G.right)) / 2
    link(d, R("attempts", 2), [(xg, AU.y), (xg, G.bottom)], tag_at=(xg + 8, AU.y - 10, "start"))
    link(d, R("analyses", 1), [(N.x, N.ry("goal_code")), (28, N.ry("goal_code")), (28, 236), (G.x + 40, 236),
                               (G.x + 40, G.bottom)], tag_at=(N.x - 6, N.ry("goal_code") - 7, "end"))
    # Sol şerit: deneme ↔ ses (1—1), analiz → ses, analiz izi → analiz
    link(d, R("attempt_audio"), hv((AA.x, AA.ry("attempt_id")), (AU.x, AU.ry("id")), 46))
    link(d, R("analyses", 2), hv((N.x, N.ry("attempt_id")), (AA.x, AA.ry("duration_ms")), 46),
         tag_at=(N.x - 6, N.ry("attempt_id") - 7, "end"))
    link(d, R("analysis_track_segments"), hv((ATS.x, ATS.ry("analysis_id")), (N.x, N.ry("start_ms")), 46))
    # Orta şerit
    link(d, R("attempts", 3), hv((AU.right, AU.ry("selected_reference_version_id")), (RV.x, RV.ry("id")),
                                 AU.right + 32), tag_at=(AU.right + 4, AU.ry("selected_reference_version_id") - 7, "start"))
    link(d, R("analysis_reference_inputs", 1), hv((RI.x, RI.ry("analysis_id")), (N.right, N.ry("id")),
                                                  AU.right + 62), tag_at=(RI.x - 6, RI.ry("analysis_id") - 7, "end"))
    link(d, R("reference_track_segments"), hv((RTS.x, RTS.ry("reference_version_id")),
                                              (RV.x, RV.ry("duration_ms")), RV.x - 28))
    # Sağ şerit
    xe = RV.right + 24
    link(d, R("reference_versions"), hv((RV.right, RV.ry("reference_id")), (RS.right, RS.ry("id")), xe))
    link(d, R("analysis_reference_inputs", 2), hv((RI.right, RI.ry("reference_version_id")),
                                                  (RV.right, RV.ry("duration_ms")), xe),
         tag_at=(RI.right + 4, RI.ry("reference_version_id") + 18, "start"))
    R.check("E03")
    d.text(14, H - 24, LEGEND, 14, color=MUTED)
    d.text(14, H - 6, "E03b: the evidence, history and operations tables link to accounts, goals, reference_versions, "
                      "analyses and analysis_reference_inputs.", 14, color=MUTED)
    d.write()


def all_tables_2():
    S = schema()
    W, H = 1240, 700
    d = Diagram("E03b", "Entity–relationship", "18 tables (2/2): evidence, history, operations",
                "The remaining 7 tables of the PostgreSQL schema, in the evidence, history and operations zones, "
                "with all columns, SQL types and PK, FK, UK, NN marks; the content is generated from "
                "veri-modeli.sql. evidence_windows links to the analysis and the optional reference input, "
                "measurements to the window, and findings to the measurement by composite FKs; summary_evidence "
                "joins the summary and the finding within the same owner's same attempt. Tables with dashed "
                "frames show only the primary key of targets on plate E03.",
                H, width=W)
    d.text(560, 36, LEGEND, 14, color=MUTED)
    d.text(760, 58, "Dashed: E03 target table. resource_id, scope_id, result_id are not FKs.", 14,
           color=MUTED)
    T = {}
    nw = lambda n, stub=False: natural_width(S, n, [S[n].pk[0]] if stub else None, stub=stub)
    w1 = max(nw("idempotency_records"), nw("deletion_tombstones"), nw("accounts", True), nw("goals", True),
             nw("reference_versions", True))
    w2 = max(nw("history_summaries"), nw("summary_evidence"), nw("analyses", True),
             nw("analysis_reference_inputs", True))
    w3 = max(nw(n) for n in ("evidence_windows", "measurements", "findings"))
    x3 = W - 44 - w3
    x2 = x3 - 84 - w2
    x1 = 84
    assert x1 + w1 + 100 <= x2, (x1, w1, x2)

    def stub(name, x, y, w):
        return draw_table(d, S, name, x, y, w, [S[name].pk[0]], stub="E03")

    T["accounts"] = stub("accounts", x1, 96, w1)
    zone_box(d, x1 - 12, 166, w1 + 24, 384, "Operations")
    T["idempotency_records"] = draw_table(d, S, "idempotency_records", x1, 196, w1)
    T["deletion_tombstones"] = draw_table(d, S, "deletion_tombstones", x1, T["idempotency_records"].bottom + 16, w1)
    assert T["deletion_tombstones"].bottom <= 550 - 8
    T["goals"] = stub("goals", x1, 562, w1)
    T["reference_versions"] = stub("reference_versions", x1, T["goals"].bottom + 16, w1)
    T["analyses"] = stub("analyses", x2, 96, w2)
    T["analysis_reference_inputs"] = stub("analysis_reference_inputs", x2, 158, w2)
    zone_box(d, x2 - 12, 220, w2 + 24, 372, "History")
    T["history_summaries"] = draw_table(d, S, "history_summaries", x2, 246, w2)
    T["summary_evidence"] = draw_table(d, S, "summary_evidence", x2, T["history_summaries"].bottom + 16, w2)
    assert T["summary_evidence"].bottom <= 592 - 8
    zone_box(d, x3 - 12, 86, w3 + 24, 606, "Evidence")
    T["evidence_windows"] = draw_table(d, S, "evidence_windows", x3, 112, w3)
    T["measurements"] = draw_table(d, S, "measurements", x3, T["evidence_windows"].bottom + 16, w3)
    T["findings"] = draw_table(d, S, "findings", x3, T["measurements"].bottom + 16, w3)
    assert T["findings"].bottom <= 692 - 6, T["findings"].bottom
    R = Router(S, set(T), [n for n in T if TABLE_ZONE[n] in ("Evidence", "History", "Operations")])
    A, G, RV = T["accounts"], T["goals"], T["reference_versions"]
    IR, DT = T["idempotency_records"], T["deletion_tombstones"]
    N, RI, HS, SE = T["analyses"], T["analysis_reference_inputs"], T["history_summaries"], T["summary_evidence"]
    EV, M, F = T["evidence_windows"], T["measurements"], T["findings"]
    # İşletim → accounts
    xi = A.x + 60
    link(d, R("idempotency_records"), [(xi, IR.y), (xi, A.bottom)])
    link(d, R("deletion_tombstones"), hv((DT.x, DT.ry("owner_id")), (A.x, A.ry("id")), A.x - 40))
    # Geçmiş → hedefler (şerit 1–2)
    link(d, R("history_summaries", 1), hv((HS.x, HS.ry("owner_id")), (A.right, A.ry("id")), HS.x - 30),
         tag_at=(HS.x - 6, HS.ry("owner_id") - 7, "end"))
    link(d, R("history_summaries", 2), hv((HS.x, HS.ry("goal_code")), (G.right, G.ry("code")), A.right + 34),
         tag_at=(A.right + 40, G.ry("code") - 7, "start"))
    link(d, R("history_summaries", 3), hv((HS.x, HS.ry("reference_version_id")), (RV.right, RV.ry("id")),
                                          A.right + 60), tag_at=(A.right + 66, RV.ry("id") - 7, "start"))
    # summary_evidence → history_summaries (FK1), → findings (FK2)
    xa = HS.right + 28
    link(d, R("summary_evidence", 1), hv((SE.right, SE.ry("summary_id")), (HS.right, HS.ry("id")), xa),
         tag_at=(xa + 6, SE.ry("summary_id") - 7, "start"))
    link(d, R("summary_evidence", 2), hv((SE.right, SE.ry("finding_id")), (F.x, F.ry("id")), xa + 14),
         tag_at=(SE.right + 6, SE.ry("finding_id") + 18, "start"))
    # Kanıt zinciri
    link(d, R("evidence_windows", 1), hv((EV.x, EV.ry("analysis_id")), (N.right, N.ry("id")), EV.x - 26),
         tag_at=(EV.x - 6, EV.ry("analysis_id") - 8, "end"))
    link(d, R("evidence_windows", 2), hv((EV.x, EV.ry("reference_version_id")), (RI.right, RI.ry("analysis_id")),
                                         EV.x - 42), tag_at=(EV.x - 6, EV.ry("reference_version_id") - 8, "end"))
    link(d, R("findings"), hv((F.x, F.ry("measurement_id")), (M.x, M.ry("id")), M.x - 26))
    link(d, R("measurements"), hv((M.right, M.ry("window_id")), (EV.right, EV.ry("id")), EV.right + 26))
    R.check("E03b")
    d.write()

FIGURES = {
    "E01": physical_er,
    "E02": external_dfd,
    "E03": all_tables_1,
    "E03b": all_tables_2,
}
