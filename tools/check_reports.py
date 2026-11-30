#!/usr/bin/env python3
"""Ders raporlarını (Aşama 3 ve 4) biçim, numaralama, iz ve bağlantı yönünden denetler.

Kullanım:
    python tools/check_reports.py [--only 03|04] [--strict] [--root YOL]

Her denetim PASS/WARN/FAIL satırları üretir. Herhangi bir FAIL çıkış kodunu 1 yapar;
--strict verilirse WARN da başarısızlık sayılır. Yalnız okur, hiçbir dosya yazmaz.
Bağımlılıklar: standart kitaplık, pypdf (PDF denetimi) ve PyYAML (OpenAPI sayımı).
"""
from __future__ import annotations

import argparse
import collections
import math
import re
import sys
import unicodedata
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"
BASE_PLATES = [f"U{i:02d}" for i in range(1, 16)] + ["E01", "E02"]
PLATE_HEADING = re.compile(r"^### ([UE]\d\d[b-z]?) · (.+)$")
CAPTION = re.compile(r"^(Şekil|Tablo) (\d+)\. (.+)$")
IMAGE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)\)$")
VERSION = re.compile(r"^\*\*Aşama (\d+) · Sürüm (\d+\.\d+) · ([^*]+?)\*\*")
REQ_ID = re.compile(r"\*\*((?:FR|OLC|VER|SRV|NFR|KST)-\d\d) ·")
CODE_IN_CELL = re.compile(r"(?<![A-Za-z0-9])([UE]\d\d[b-z]?)(?![A-Za-z0-9])")
HTTP_METHODS = {"get", "put", "post", "delete", "patch", "head", "options"}
PT_PER_MM = 72 / 25.4
LANDSCAPE_AREA = (265.0, 150.0)
PORTRAIT_AREA = (172.0, 225.0)
BODY_FIGURE_AREA = (172.0, 200.0)
WARN_PT, FAIL_PT = 7.0, 5.5


# --------------------------------------------------------------------------- sonuçlar
@dataclass
class Result:
    level: str  # PASS, WARN, FAIL, INFO
    msg: str


def ok(msg):
    return Result("PASS", msg)


def warn(msg):
    return Result("WARN", msg)


def fail(msg):
    return Result("FAIL", msg)


def info(msg):
    return Result("INFO", msg)


# --------------------------------------------------------------------------- markdown
@dataclass
class Para:
    text: str
    line: int


@dataclass
class Doc:
    key: str
    md: Path
    pdf: Path
    kind: str  # "03" veya "04"
    text: str = ""
    paras: list = field(default_factory=list)

    @property
    def exists(self):
        return self.md.exists()


def split_paragraphs(text):
    paras, buf, start, fence = [], [], 0, False
    for no, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if line.strip():
            if not buf:
                start = no
            buf.append(line.rstrip())
        elif buf:
            paras.append(Para("\n".join(buf), start))
            buf = []
    if buf:
        paras.append(Para("\n".join(buf), start))
    return paras


def load(doc):
    doc.text = doc.md.read_text(encoding="utf-8")
    doc.paras = split_paragraphs(doc.text)
    return doc


def is_table(p):
    return p.text.lstrip().startswith("|")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def plain(s):
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*_`]", "", s)
    return s


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("­", "")
    return re.sub(r"\s+", "", s)


def captions(doc):
    out = {"Şekil": [], "Tablo": []}
    for i, p in enumerate(doc.paras):
        m = CAPTION.match(p.text)
        if m and "\n" not in p.text:
            out[m.group(1)].append((int(m.group(2)), i, m.group(3)))
    return out


_CONT_STOP = r"(?![\d.,]*\s*(?:ms|saniye|s\b|yol|işlem|tablo|satır|%))"


def cited_numbers(text, kind):
    """`Şekil 3`, `Şekil 3 ve Şekil 4`, `Şekil 3–5`, `Tablo 2'de`, `Tablo 2,` biçimleri."""
    pat = re.compile(
        rf"{kind}(?:ler(?:i|de|inde)?)?\s+(\d+)"
        rf"((?:(?:\s*(?:,|ve|ile|ila)\s*(?:{kind}\s+)?|\s*[–—-]\s*){_CONT_STOP}\d+(?!\d))*)"
    )
    nums = []
    for m in pat.finditer(text):
        first = int(m.group(1))
        nums.append(first)
        prev = first
        for sep, n in re.findall(rf"(\s*(?:,|ve|ile|ila)\s*(?:{kind}\s+)?|\s*[–—-]\s*)(\d+)", m.group(2)):
            n = int(n)
            if re.search(r"[–—-]|ila", sep) and n > prev:
                nums.extend(range(prev + 1, n + 1))
            else:
                nums.append(n)
            prev = n
    return nums


# --------------------------------------------------------------------------- 1. diziler ve atıflar
def check_sequences(doc):
    res = []
    caps = captions(doc)
    cap_idx = {i for lst in caps.values() for _, i, _ in lst}
    for kind in ("Şekil", "Tablo"):
        lst = caps[kind]
        nums = [n for n, _, _ in lst]
        if not nums:
            res.append(info(f"{kind} başlığı yok"))
        elif nums == list(range(1, len(nums) + 1)):
            res.append(ok(f"{kind} başlıkları 1..{len(nums)} ardışık"))
        else:
            dup = sorted(n for n, c in collections.Counter(nums).items() if c > 1)
            missing = sorted(set(range(1, max(nums or [0]) + 1)) - set(nums))
            shown = nums if len(nums) <= 12 else f"{nums[:3]}…{nums[-3:]} ({len(nums)} başlık)"
            res.append(fail(f"{kind} başlıkları ardışık değil: sıra {shown}"
                            + (f"; eksik {missing}" if missing else "") + (f"; yinelenen {dup}" if dup else "")))
        cites = collections.defaultdict(list)
        for i, p in enumerate(doc.paras):
            if i in cap_idx:
                continue
            for n in cited_numbers(p.text, kind):
                cites[n].append(i)
        existing = {n: i for n, i, _ in lst}
        bad = sorted(set(cites) - set(existing))
        for n in bad:
            lines = sorted({doc.paras[i].line for i in cites[n]})
            res.append(fail(f"{kind} {n} metinde anılıyor ama böyle bir başlık yok (satır {lines})"))
        uncited, far = [], []
        for n, ci, _ in lst:
            if n not in cites:
                uncited.append(n)
            elif not any(i <= ci + 3 for i in cites[n]):
                far.append(n)
        for n in uncited:
            res.append(fail(f"{kind} {n} metinde anılmıyor (başlık satırı {doc.paras[existing[n]].line})"))
        for n in far:
            res.append(warn(f"{kind} {n} yalnız başlıktan 3 paragraftan daha sonra anılıyor"))
        if lst and not uncited:
            res.append(ok(f"{len(lst)} {kind.lower()} numarasının tümü metinde anılıyor"))
    # biçim: şekil başlığından önce görsel, tablo başlığından sonra tablo
    for n, i, _ in caps["Şekil"]:
        if i == 0 or not IMAGE.match(doc.paras[i - 1].text):
            res.append(fail(f"Şekil {n} başlığından hemen önce görsel yok (satır {doc.paras[i].line})"))
    for n, i, _ in caps["Tablo"]:
        if i + 1 >= len(doc.paras) or not is_table(doc.paras[i + 1]):
            res.append(fail(f"Tablo {n} başlığından hemen sonra tablo yok (satır {doc.paras[i].line})"))
    for i, p in enumerate(doc.paras):
        if IMAGE.match(p.text) and (i + 1 >= len(doc.paras) or not CAPTION.match(doc.paras[i + 1].text)
                                    or not doc.paras[i + 1].text.startswith("Şekil")):
            res.append(fail(f"Görselin ardında 'Şekil N.' başlığı yok (satır {p.line})"))
        if is_table(p) and (i == 0 or not doc.paras[i - 1].text.startswith("Tablo ")
                            or not CAPTION.match(doc.paras[i - 1].text)):
            res.append(fail(f"Başlıksız tablo (satır {p.line})"))
    if not any(r.level == "FAIL" for r in res):
        res.append(ok("Her görsel bir şekil başlığıyla, her tablo bir tablo başlığıyla eşleşiyor"))
    return res


# --------------------------------------------------------------------------- 2. levhalar (03)
def uml_stem(code):
    return code[1:] if code.startswith("U") else code


def parse_plates(doc):
    plates, i = [], 0
    while i < len(doc.paras):
        m = PLATE_HEADING.match(doc.paras[i].text)
        if m:
            j = i + 1
            while j < len(doc.paras) and not doc.paras[j].text.startswith("#"):
                j += 1
            plates.append({"code": m.group(1), "title": m.group(2), "line": doc.paras[i].line,
                           "body": doc.paras[i + 1:j]})
            i = j
        else:
            i += 1
    return plates


def check_plates(doc, root):
    res = []
    plates = parse_plates(doc)
    codes = [p["code"] for p in plates]
    stray = [p.line for p in doc.paras if p.text.startswith("### ") and not PLATE_HEADING.match(p.text)]
    for line in stray:
        res.append(warn(f"Levha biçimine uymayan ### başlığı (satır {line})"))
    dup = sorted(c for c, n in collections.Counter(codes).items() if n > 1)
    if dup:
        res.append(fail(f"Yinelenen levha kodları: {', '.join(dup)}"))
    missing = [c for c in BASE_PLATES if c not in codes]
    if missing:
        res.append(fail(f"Temel 17 levhadan eksik: {', '.join(missing)}"))
    else:
        res.append(ok(f"{len(plates)} levha; temel 17 levha mevcut, kodlar tekil" if not dup else "Temel 17 levha mevcut"))
    for k, c in enumerate(codes):
        if len(c) == 4:
            prev = codes[k - 1] if k else ""
            want = {c[:3]} if c[3] == "b" else {c[:3] + chr(ord(c[3]) - 1)}
            if prev not in want:
                res.append(fail(f"{c} ailesinin hemen ardında değil (önceki: {prev or '—'}, beklenen: {'/'.join(sorted(want))})"))
    docs_dir = doc.md.parent
    struct_ok = 0
    for p in plates:
        b = [x.text for x in p["body"]]
        code, stem = p["code"], uml_stem(p["code"])
        errs = []
        if len(b) not in (5, 7):
            errs.append(f"{len(b)} paragraf (5 veya 7 olmalı)")
        else:
            if not re.fullmatch(r"\*\*[^*].*\*\*", b[0]):
                errs.append("1. paragraf kalın soru değil")
            for k in (1, 2):
                if b[k].startswith(("!", "|", "**", "#")) or CAPTION.match(b[k]):
                    errs.append(f"{k + 1}. paragraf okuma/alternatif metni değil")
            pairs = [(3, 4, "uml")] + ([(5, 6, "sunum")] if len(b) == 7 else [])
            for im, cap, folder in pairs:
                mi, mc = IMAGE.match(b[im]), CAPTION.match(b[cap])
                if not mi:
                    errs.append(f"{im + 1}. paragraf görsel değil")
                    continue
                if not mc or mc.group(1) != "Şekil":
                    errs.append(f"{cap + 1}. paragraf 'Şekil N.' başlığı değil")
                target = mi.group(2)
                want = f"tasarim/{folder}/{stem}.svg"
                if folder == "uml" and target != want:
                    errs.append(f"teknik görsel {target} (beklenen {want})")
                if folder == "sunum" and not target.startswith("tasarim/sunum/"):
                    errs.append(f"okur görseli {target} tasarim/sunum/ altında değil")
                elif folder == "sunum" and target != want:
                    res.append(warn(f"{code}: okur görseli adı {target} (beklenen {want})"))
                if not (docs_dir / urllib.parse.unquote(target)).exists():
                    errs.append(f"görsel dosyası yok: {target}")
                if mc and plain(mi.group(1)).strip() != plain(mc.group(3)).strip():
                    res.append(warn(f"{code}: Şekil {mc.group(2)} alt metni başlıktan farklı"))
            if len(b) == 7:
                n1, n2 = CAPTION.match(b[4]), CAPTION.match(b[6])
                if n1 and n2 and int(n2.group(2)) != int(n1.group(2)) + 1:
                    errs.append("okur görselinin şekil numarası tekniğin bir fazlası değil")
        if errs:
            res.append(fail(f"{code} (satır {p['line']}): " + "; ".join(errs)))
        else:
            struct_ok += 1
    if struct_ok:
        n7 = sum(1 for p in plates if len(p["body"]) == 7)
        res.append((ok if struct_ok == len(plates) else info)(f"{struct_ok}/{len(plates)} levhanın yapısı doğru ({n7} çift görselli, {len(plates) - n7} yalnız teknik)"))
    uml_dir = docs_dir / "tasarim" / "uml"
    on_disk = {f.stem for f in uml_dir.glob("*.svg")}
    in_doc = {uml_stem(c) for c in codes}
    extra, lack = sorted(on_disk - in_doc), sorted(in_doc - on_disk)
    if extra:
        res.append(fail(f"tasarim/uml/ içinde levhası olmayan SVG: {', '.join(extra)}"))
    if lack:
        res.append(fail(f"Levhası olup tasarim/uml/ içinde bulunmayan SVG: {', '.join(lack)}"))
    if not extra and not lack:
        res.append(ok(f"tasarim/uml/*.svg kümesi ({len(on_disk)}) levha kümesiyle aynı"))
    sunum_dir = docs_dir / "tasarim" / "sunum"
    used = {Path(urllib.parse.unquote(m.group(2))).name for p in doc.paras
            for m in [IMAGE.match(p.text)] if m and "tasarim/sunum/" in m.group(2)}
    orphan = sorted(f.name for f in sunum_dir.glob("*.svg") if f.name not in used)
    if orphan:
        res.append(warn(f"tasarim/sunum/ içinde raporda kullanılmayan SVG: {', '.join(orphan)}"))
    return res


# --------------------------------------------------------------------------- iz tablosu (03)
def check_trace(doc, root):
    res = []
    rows = [cells(l) for l in doc.text.splitlines() if l.startswith("| IHT-")]
    src = root / "docs" / "02-dogrulama-ve-is-plani.md"
    base = [cells(l) for l in src.read_text(encoding="utf-8").splitlines() if l.startswith("| IHT-")] if src.exists() else []
    if not base:
        res.append(fail("02-dogrulama-ve-is-plani.md içinde IHT- matrisi bulunamadı"))
    if len(rows) != 28:
        res.append(fail(f"İz tablosunda {len(rows)} satır var (28 olmalı)"))
    else:
        res.append(ok("İz tablosunda 28 satır"))
    bad_shape = [r[1] if len(r) > 1 else "?" for r in rows if len(r) != 5]
    if bad_shape:
        res.append(fail(f"5 sütunlu olmayan iz satırları: {', '.join(bad_shape)}"))
    mine = [[r[0], r[1], r[3], r[4]] for r in rows if len(r) == 5]
    theirs = [r[:4] for r in base]
    if mine == theirs:
        res.append(ok("İz sütunları 0,1,3,4, 02 matrisiyle (ihtiyaç, gereksinim, kabul, iş) birebir aynı"))
    elif base:
        bymine = {r[1]: r for r in mine}
        bytheirs = {r[1]: r for r in theirs}
        for req in sorted(set(bymine) | set(bytheirs)):
            a, b = bymine.get(req), bytheirs.get(req)
            if a != b:
                res.append(fail(f"İz satırı {req}: 03 {a} ≠ 02 {b}"))
        if [r[1] for r in mine] != [r[1] for r in theirs] and set(bymine) == set(bytheirs):
            res.append(fail("İz satırlarının sırası 02 matrisinden farklı"))
    plates = {p["code"] for p in parse_plates(doc)}
    mentioned = collections.Counter()
    for r in rows:
        if len(r) > 2:
            for c in CODE_IN_CELL.findall(r[2]):
                mentioned[c] += 1
    unknown = sorted(set(mentioned) - plates)
    if unknown:
        res.append(fail(f"İz tablosunda levhası olmayan kodlar: {', '.join(unknown)}"))
    unused = sorted(plates - set(mentioned))
    if unused:
        res.append(fail(f"İz tablosunda hiç geçmeyen levhalar: {', '.join(unused)}"))
    if not unknown and not unused and plates:
        res.append(ok(f"{len(plates)} levhanın her biri iz tablosunda ≥1 satırda; bilinmeyen kod yok"))
    return res


def requirement_ids(root):
    p = root / "docs" / "02-sistem-gereksinimleri.md"
    return list(dict.fromkeys(REQ_ID.findall(p.read_text(encoding="utf-8")))) if p.exists() else []


def check_trace04(doc, root):
    ids = requirement_ids(root)
    if len(ids) != 28:
        return [fail(f"02-sistem-gereksinimleri.md içinden {len(ids)} gereksinim kimliği çıkarıldı (28 bekleniyor)")]
    table_text = "\n".join(p.text for p in doc.paras if is_table(p))
    lack = [i for i in ids if not re.search(rf"(?<![A-Z0-9-]){re.escape(i)}(?!\d)", table_text)]
    if lack:
        return [fail(f"04 tablolarında geçmeyen gereksinimler ({len(lack)}): {', '.join(lack)}")]
    return [ok("28 gereksinim kimliğinin tümü 04 tablolarında geçiyor")]


# --------------------------------------------------------------------------- 3. SVG kalitesi
def _css_rules(svg_root):
    rules = []  # (selectors, size_str)
    for st in svg_root.iter(SVG_NS + "style"):
        css = re.sub(r"/\*.*?\*/", "", st.text or "", flags=re.S)
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", css):
            m = re.search(r"font-size\s*:\s*([^;]+)", body)
            if m:
                rules.append(([s.strip() for s in sel.split(",")], m.group(1).strip()))
            m2 = re.search(r"(?<![-\w])font\s*:\s*[^;]*?(\d+(?:\.\d+)?(?:px|pt)?)(?:/[\d.]+\w*)?\s+[\"'\w]", body)
            if not m and m2:
                rules.append(([s.strip() for s in sel.split(",")], m2.group(1)))
    return rules


def _to_px(value, parent_px):
    value = value.strip()
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*(px|pt|em|%|rem)?", value)
    if not m:
        return None
    n, unit = float(m.group(1)), m.group(2) or "px"
    return {"px": n, "pt": n * 4 / 3, "em": n * parent_px, "rem": n * 16, "%": n / 100 * parent_px}[unit]


def _matches(sel, tag, classes):
    sel = sel.split()[-1]  # yalnız en sağdaki basit seçici
    m = re.fullmatch(r"([a-zA-Z]*)((?:\.[\w-]+)*)", sel)
    if not m:
        return False
    t, cls = m.group(1), [c for c in m.group(2).split(".") if c]
    return (not t or t == tag) and all(c in classes for c in cls) and (t or cls)


def svg_min_font(svg_root):
    rules = _css_rules(svg_root)
    parents = {c: p for p in svg_root.iter() for c in p}
    cache = {}

    def size(el):
        if el in cache:
            return cache[el]
        parent = parents.get(el)
        ppx = size(parent) if parent is not None else 16.0
        tag = el.tag.replace(SVG_NS, "")
        classes = (el.get("class") or "").split()
        val, best = None, -1
        m = re.search(r"font-size\s*:\s*([^;]+)", el.get("style") or "")
        if m:
            val = m.group(1)
        else:
            for sels, sz in rules:
                for s in sels:
                    if _matches(s, tag, classes):
                        spec = s.count(".") * 10 + (1 if re.match(r"[a-zA-Z]", s.split()[-1]) else 0)
                        if spec >= best:
                            val, best = sz, spec
            if val is None:
                val = el.get("font-size")
        px = _to_px(val, ppx) if val else None
        cache[el] = px if px is not None else ppx
        return cache[el]

    sizes = [size(el) for el in svg_root.iter()
             if el.tag in (SVG_NS + "text", SVG_NS + "tspan", SVG_NS + "textPath") and (el.text or "").strip()]
    return min(sizes) if sizes else None


def svg_fonts(svg_root):
    fams = set()
    for el in svg_root.iter():
        if el.get("font-family"):
            fams.update(f.strip(" '\"") for f in el.get("font-family").split(","))
    for st in svg_root.iter(SVG_NS + "style"):
        for m in re.findall(r"font-family\s*:\s*([^;}]+)", st.text or ""):
            fams.update(f.strip(" '\"") for f in m.split(","))
    return {f for f in fams if f}


def referenced_svgs(doc):
    out = []
    for p in doc.paras:
        m = IMAGE.match(p.text)
        if m and m.group(2).lower().endswith(".svg"):
            out.append(m.group(2))
    return out


def check_svgs(doc):
    res, mins, fams = [], [], set()
    good = 0
    for rel in referenced_svgs(doc):
        path = doc.md.parent / urllib.parse.unquote(rel)
        short = rel.replace("tasarim/", "").replace("mimari/sekiller/", "").removesuffix(".svg")
        if not path.exists():
            res.append(fail(f"{rel}: dosya yok"))
            continue
        try:
            root_el = ET.parse(path).getroot()
        except ET.ParseError as e:
            res.append(fail(f"{rel}: XML ayrıştırılamadı ({e})"))
            continue
        fams |= svg_fonts(root_el)
        errs = []
        for tag in ("title", "desc"):
            el = root_el.find(SVG_NS + tag)
            if el is None or not "".join(el.itertext()).strip():
                errs.append(f"<{tag}> yok veya boş")
        if root_el.get("role") != "img":
            errs.append('role="img" yok')
        vb = root_el.get("viewBox")
        vbn = [float(x) for x in re.split(r"[\s,]+", vb.strip())] if vb else []
        if len(vbn) != 4 or vbn[2] <= 0 or vbn[3] <= 0:
            errs.append("viewBox yok veya geçersiz")
        if errs:
            res.append(fail(f"{rel}: " + "; ".join(errs)))
        else:
            good += 1
        fpx = svg_min_font(root_el)
        if fpx is None or len(vbn) != 4:
            res.append(warn(f"{rel}: en küçük yazı boyutu hesaplanamadı"))
            continue
        w, h = vbn[2], vbn[3]
        if doc.kind == "03":
            aw, ah = LANDSCAPE_AREA if w / h >= 1.35 else PORTRAIT_AREA
        else:
            aw, ah = BODY_FIGURE_AREA
        pt = fpx * min(aw / w, ah / h) * PT_PER_MM
        mins.append((short, pt, fpx))
        if pt < FAIL_PT:
            res.append(fail(f"{rel}: en küçük yazı {fpx:g}px → basılı {pt:.1f} pt (< {FAIL_PT})"))
        elif pt < WARN_PT:
            res.append(warn(f"{rel}: en küçük yazı {fpx:g}px → basılı {pt:.1f} pt (< {WARN_PT})"))
    total = len(referenced_svgs(doc))
    if total:
        res.append((ok if good == total else info)(f"{good}/{total} SVG: XML, <title>, <desc>, role=\"img\", viewBox tamam"))
    if mins:
        lo = min(mins, key=lambda x: x[1])
        res.append((ok if lo[1] >= WARN_PT else info)(f"{sum(1 for m in mins if m[1] >= WARN_PT)}/{len(mins)} SVG'de basılı en küçük yazı ≥ {WARN_PT} pt; "
                      f"en küçüğü {lo[0]} {lo[1]:.1f} pt"))
        line = []
        for short, pt, _ in mins:
            line.append(f"{short} {pt:.1f}")
        for k in range(0, len(line), 9):
            res.append(info("basılı en küçük pt: " + " · ".join(line[k:k + 9])))
    doc.svg_families = fams
    return res


# --------------------------------------------------------------------------- 4. bağlantılar
MD_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HTML_ATTR = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)


def _strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def _html_ids(path, cache={}):
    if path not in cache:
        cache[path] = set(re.findall(r"""\bid\s*=\s*["']([^"']+)["']""", path.read_text(encoding="utf-8", errors="replace")))
    return cache[path]


def check_links(root, md_files, html_files):
    res, checked, broken = [], 0, 0
    sources = [(f, "md") for f in md_files] + [(f, "html") for f in html_files]
    for f, kind in sources:
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if kind == "md":
            text = _strip_code(text)
            targets = MD_LINK.findall(text) + HTML_ATTR.findall(text)
        else:
            targets = HTML_ATTR.findall(text)
        for t in targets:
            t = t.strip()
            if not t or t.startswith("#") or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", t, re.I):
                if t.startswith("#") and kind == "html" and len(t) > 1:
                    checked += 1
                    if urllib.parse.unquote(t[1:]) not in _html_ids(f):
                        broken += 1
                        res.append(fail(f"{f.relative_to(root).as_posix()}: sayfa içi #{t[1:]} kimliği yok"))
                continue
            path_part, _, anchor = t.partition("#")
            path_part = path_part.split("?")[0]
            target = (f.parent / urllib.parse.unquote(path_part)).resolve()
            checked += 1
            rel_src = f.relative_to(root).as_posix()
            if not target.exists():
                broken += 1
                res.append(fail(f"{rel_src}: kırık bağlantı → {t}"))
            elif anchor and target.suffix.lower() in (".html", ".htm"):
                if urllib.parse.unquote(anchor) not in _html_ids(target):
                    broken += 1
                    res.append(fail(f"{rel_src}: {path_part} içinde id=\"{anchor}\" yok"))
    res.insert(0, (ok if not broken else info)(f"{checked - broken}/{checked} göreli bağlantı çözülüyor ({len([s for s in sources if s[0].exists()])} dosya)"))
    return res


# --------------------------------------------------------------------------- 5. sayılar
def contract_counts(root):
    out = {}
    api = root / "docs" / "tasarim" / "sozlesmeler" / "openapi.yaml"
    if api.exists():
        try:
            import yaml
            d = yaml.safe_load(api.read_text(encoding="utf-8")) or {}
            paths = d.get("paths") or {}
            out["yol"] = len(paths)
            out["işlem"] = sum(1 for p in paths.values() if isinstance(p, dict) for m in p if m.lower() in HTTP_METHODS)
            out["şema"] = len((d.get("components") or {}).get("schemas") or {})
        except Exception as e:  # noqa: BLE001
            out["hata"] = f"openapi.yaml okunamadı: {e}"
    sql = root / "docs" / "tasarim" / "sozlesmeler" / "veri-modeli.sql"
    if sql.exists():
        out["tablo"] = len(re.findall(r"\bCREATE\s+TABLE\b", sql.read_text(encoding="utf-8"), re.I))
    return out


def check_counts(doc, root):
    res = []
    actual = contract_counts(root)
    if "hata" in actual:
        res.append(fail(actual["hata"]))
    res.append(info("sözleşmeler: " + ", ".join(f"{v} {k}" for k, v in actual.items() if k != "hata")))
    pats = {"yol": r"(\d+)\s+yol\b", "işlem": r"(\d+)\s+işlem\b",
            "tablo": r"(\d+)\s+(?:ilişkisel\s+)?tablo\b", "şema": r"(\d+)\s+(?:örnek\s+)?şema\b"}
    found = 0
    for p in doc.paras:
        if is_table(p):
            continue
        for sent in re.split(r"(?<=[.!?])\s+", p.text):
            if not re.search(r"OpenAPI|sözleşme|şema|SQL|PostgreSQL", sent, re.I):
                continue
            for k, pat in pats.items():
                for m in re.finditer(pat, sent):
                    n = int(m.group(1))
                    found += 1
                    if k not in actual:
                        continue
                    if k == "şema" and "örnek" in m.group(0):
                        res.append(info(f"satır {p.line}: '{m.group(0)}' (components.schemas={actual[k]}; örnek sayısı ayrıca doğrulanmadı)"))
                    elif n != actual[k]:
                        res.append(warn(f"satır {p.line}: metin '{m.group(0)}' diyor, gerçek {actual[k]} {k}"))
                    else:
                        res.append(ok(f"satır {p.line}: '{m.group(0)}' = {actual[k]}"))
    if not found:
        res.append(info("metinde sözleşme sayısı bildiren cümle bulunamadı"))
    return res


# --------------------------------------------------------------------------- 6. PDF
def _mult(m, n):
    return [m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3], m[2] * n[0] + m[3] * n[2],
            m[2] * n[1] + m[3] * n[3], m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5]]


def _font_key(base):
    name = base.lstrip("/").split("+")[-1]
    name = re.sub(r"(PS)?(MT)?$", "", re.sub(r"[-,](Bold|Italic|Oblique|Regular|Semibold|Light).*$", "", name))
    return re.sub(r"(PS)?MT$|PS$", "", name).lower().replace(" ", "")


def check_pdf(doc):
    res = []
    if not doc.pdf.exists():
        return [warn(f"{doc.pdf.name} yok")]
    if doc.pdf.stat().st_mtime < doc.md.stat().st_mtime:
        res.append(warn(f"PDF güncel değil ({doc.pdf.name} kaynak md'den eski)"))
    try:
        import pypdf
    except ImportError:
        return res + [warn("pypdf kurulu değil; PDF denetimi atlandı")]
    reader = pypdf.PdfReader(str(doc.pdf))
    n = len(reader.pages)
    font_pages = collections.defaultdict(set)
    runs = collections.Counter()  # (font, size) → karakter
    min_fig = {}
    times_lines = []  # (page, y) 12pt Times
    texts = []
    for pi, page in enumerate(reader.pages):
        fr = (page.get("/Resources") or {}).get("/Font") or {}
        for v in fr.values():
            base = v.get_object().get("/BaseFont")
            if base:
                font_pages[str(base).lstrip("/").split("+")[-1]].add(pi + 1)
        ys = []

        def visit(text, cm, tm, fd, fs, pi=pi, ys=ys):
            if not text.strip() or not fd:
                return
            m = _mult(tm, cm)
            size = round(abs(fs) * math.sqrt(abs(m[0] * m[3] - m[1] * m[2])), 1)
            base = str(fd.get("/BaseFont", "?")).lstrip("/").split("+")[-1]
            runs[(base, size)] += len(text.strip())
            if "times" not in base.lower():
                if base not in min_fig or size < min_fig[base][0]:
                    min_fig[base] = (size, pi + 1)
            elif abs(size - 12) < 0.2:
                ys.append(round(m[5], 1))

        texts.append(page.extract_text(visitor_text=visit) or "")
        prev = None
        for y in ys:
            if prev is not None and 0 < prev - y < 40:
                times_lines.append(round(prev - y, 1))
            prev = y
    res.append(info(f"{n} sayfa"))
    # yazı tipleri
    times = {f for f in font_pages if "times" in f.lower()}
    mono = {f for f in font_pages if re.search(r"mono|courier|consol", f, re.I)}
    other = sorted(set(font_pages) - times - mono)
    if times:
        res.append(ok("Gövde yazı tipi Times: " + ", ".join(f"{f} ({len(font_pages[f])} s.)" for f in sorted(times))))
    else:
        res.append(fail("PDF'te Times New Roman yazı tipi yok"))
    body = collections.Counter()
    for (f, s), c in runs.items():
        body[(("Times" if "times" in f.lower() else f), s)] += c
    if body:
        (bf, bs), _ = body.most_common(1)[0]
        if bf == "Times" and abs(bs - 12) < 0.2:
            res.append(ok("En çok kullanılan gövde yazısı Times 12 pt"))
        else:
            res.append(fail(f"En çok kullanılan gövde yazısı {bf} {bs} pt (Times 12 pt bekleniyor)"))
    if times_lines:
        mode, cnt = collections.Counter(times_lines).most_common(1)[0]
        if abs(mode - 18) <= 0.3:
            res.append(ok(f"12 pt satır aralığı {mode} pt (1,5 satır)"))
        else:
            res.append(warn(f"12 pt metinde en sık satır aralığı {mode} pt (1,5 satır = 18 pt)"))
    fams = {re.sub(r"\s", "", f).lower() for f in getattr(doc, "svg_families", set())}
    for f in other:
        size, page = min_fig.get(f, (None, None))
        detail = f"{len(font_pages[f])} sayfa" + (f", en küçük {size} pt (s. {page})" if size else "")
        if _font_key(f) in fams or any(_font_key(f).startswith(x) for x in fams):
            lvl = info if size is None or size >= WARN_PT else (warn if size >= FAIL_PT else fail)
            res.append(lvl(f"şekil yazı tipi {f}: {detail}"))
        else:
            res.append(warn(f"Times dışı yazı tipi (SVG'lerde tanımlı değil) {f}: {detail}"))
    # anahat
    def count(outline):
        return sum(count(o) if isinstance(o, list) else 1 for o in outline)
    try:
        oc = count(reader.outline)
    except Exception:  # noqa: BLE001
        oc = 0
    h2 = sum(1 for p in doc.paras if p.text.startswith("## "))
    if oc >= h2 and oc:
        res.append(ok(f"PDF anahattında {oc} öğe (≥ {h2} ## başlık)"))
    else:
        res.append(fail(f"PDF anahattında {oc} öğe var, {h2} ## başlıktan az"))
    # başlıklar
    full = norm("".join(texts))
    miss = collections.defaultdict(list)
    caps = captions(doc)
    for kind, lst in caps.items():
        for num, _, cap in lst:
            if norm(f"{kind} {num}. {plain(cap)}") not in full:
                miss[kind].append(num)
    for kind, lst in caps.items():
        if miss[kind]:
            res.append(fail(f"PDF metninde bulunmayan {kind} başlıkları: {miss[kind]}"))
        elif lst:
            res.append(ok(f"{len(lst)} {kind.lower()} başlığının tümü PDF metninde"))
    vm = next((VERSION.match(p.text) for p in doc.paras if VERSION.match(p.text)), None)
    if vm and norm(f"Sürüm {vm.group(2)}") not in full:
        res.append(fail(f"PDF'te 'Sürüm {vm.group(2)}' yazmıyor (md ile farklı sürüm)"))
    return res


# --------------------------------------------------------------------------- 7. sürüm satırı
def check_version(doc, required):
    for p in doc.paras[:6]:
        m = VERSION.match(p.text)
        if m:
            return [ok(f"Sürüm satırı: Aşama {m.group(1)} · Sürüm {m.group(2)} · {m.group(3).strip()}")]
    return [(fail if required else warn)("'**Aşama N · Sürüm X.Y · tarih**' satırı bulunamadı")]


# --------------------------------------------------------------------------- çalıştırma
def run(root, only, strict):
    docs = root / "docs"
    reports = [Doc("03", docs / "03-sistem-tasarimi.md", docs / "03-sistem-tasarimi.pdf", "03"),
               Doc("04", docs / "04-yazilim-mimarisi-ve-araclar.md", docs / "04-yazilim-mimarisi-ve-araclar.pdf", "04")]
    if only:
        reports = [d for d in reports if d.key == only]
    sections = []
    for d in reports:
        title = {"03": "Sistem Tasarım Raporu", "04": "Yazılım Mimarisi ve Araçlar Raporu"}[d.key]
        if not d.exists:
            sections.append((f"{d.key} · {title}", [("Belge", [warn(f"{d.md.relative_to(root).as_posix()} henüz yok; denetimler atlandı")])]))
            continue
        load(d)
        checks = [("Sürüm satırı", check_version(d, d.key == "03")),
                  ("Şekil ve tablo dizileri", check_sequences(d))]
        if d.key == "03":
            checks += [("Levhalar", check_plates(d, root)), ("İz tablosu", check_trace(d, root))]
        else:
            checks += [("Gereksinim izi", check_trace04(d, root))]
        checks += [("SVG kalitesi", check_svgs(d)), ("Sözleşme sayıları", check_counts(d, root)),
                   ("PDF", check_pdf(d))]
        sections.append((f"{d.key} · {title}", checks))
    md_files = [docs / "03-sistem-tasarimi.md", docs / "04-yazilim-mimarisi-ve-araclar.md", root / "README.md",
                docs / "AGENTS.md", docs / "tasarim" / "uml" / "README.md",
                docs / "tasarim" / "sozlesmeler" / "veri-sozlugu.md"]
    if only == "03":
        md_files.remove(docs / "04-yazilim-mimarisi-ve-araclar.md")
    elif only == "04":
        md_files.remove(docs / "03-sistem-tasarimi.md")
    html_files = sorted((docs / "calisma-alani").glob("*.html"))
    sections.append(("Ortak", [("Bağlantılar", check_links(root, md_files, html_files))]))

    totals = collections.Counter()
    out = []
    for name, checks in sections:
        out.append(f"\n== {name} ==")
        for cname, results in checks:
            c = collections.Counter(r.level for r in results)
            totals.update({k: v for k, v in c.items() if k != "INFO"})
            status = "FAIL" if c["FAIL"] else "WARN" if c["WARN"] else "PASS"
            counts = " ".join(f"{k}×{c[k]}" for k in ("PASS", "WARN", "FAIL") if c[k])
            out.append(f"[{status}] {cname} ({counts or '—'})")
            for r in results:
                if r.level == "PASS":
                    out.append(f"    ✓ {r.msg}")
                elif r.level == "INFO":
                    out.append(f"    · {r.msg}")
                else:
                    out.append(f"    {r.level}: {r.msg}")
    failed = totals["FAIL"] > 0 or (strict and totals["WARN"] > 0)
    out.append(f"\nÖzet: {totals['PASS']} PASS, {totals['WARN']} WARN, {totals['FAIL']} FAIL"
               f"{' (--strict)' if strict else ''} → {'BAŞARISIZ' if failed else 'GEÇTİ'}")
    return "\n".join(out).lstrip("\n"), (1 if failed else 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aşama 3/4 ders raporlarını denetler (yalnız okur).")
    ap.add_argument("--only", choices=["03", "04"], help="yalnız bu raporu denetle")
    ap.add_argument("--strict", action="store_true", help="WARN da çıkış kodunu 1 yapar")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="depo kökü")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    text, code = run(a.root.resolve(), a.only, a.strict)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
