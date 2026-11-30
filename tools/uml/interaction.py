"""Etkileşim şekilleri.

- 11 sıra: kaydetme yanıtı kaybolunca (tekrar anahtarı ve tek işlem)
- 11b sıra: işçi kirası ve yayın
- 11c sıra: silme ile geç sonucun yarışı
- 12 sıra: bir bulgunun iki kaynaktan dinlenmesi
- 12b sıra: dış açıklama ve yerel yedek
- 13 iletişim, 14 etkileşime genel bakış, 15 zamanlama

Dikey levhalar 900 × 1180, yatay levhalar 1240 × 700 boyutundadır. En küçük yazı 14 px'tir
(dikeyde ≈ 7,6 pt, yatayda ≈ 8,5 pt basılır).
"""

from .core import (Diagram, BLUE, TEAL, AMBER, WHITE, INK, LINE, MUTED, BOUNDARY,
                   fit_width, text_width, _num)

S = 14          # ileti etiketi boyu
STEP = 17       # etiket satır aralığı
GRAY = "#7b8ca1"


# ---------------------------------------------------------------------------
# Yerel yardımcılar
# ---------------------------------------------------------------------------

def heads(d, specs, top, bottom):
    """İki satırlı yaşam çizgisi başları: (anahtar, x, üst satır, ad). Sözlük {anahtar: x} döndürür."""
    out = {}
    for key, x, sub, name in specs:
        w = fit_width([name], 16, 700, 12, min_w=fit_width([sub], 14, 400, 12))
        d.rect(_num(x - w / 2), top, w, 48, BLUE)
        d.text(x, top + 19, sub, 14, anchor="middle", color=MUTED)
        d.text(x, top + 39, name, 16, anchor="middle", weight=700)
        d.line([(x, top + 48), (x, bottom)], dashed=True, color=GRAY, width=1.3)
        out[key] = x
    return out


class Seq:
    """Yukarıdan aşağı ilerleyen sıra diyagramı imleci."""

    def __init__(self, d, xs, y, gap=10):
        self.d, self.x, self.y, self.gap = d, xs, y, gap
        self.act = {}
        self.frags = []

    def _ends(self, a, b):
        x1, x2 = self.x[a], self.x[b]
        sign = 1 if x2 > x1 else -1
        if a in self.act:
            x1 += 5 * sign
        if b in self.act:
            x2 -= 5 * sign
        return x1, x2

    def m(self, a, b, *lines, kind="sync", anchor="middle", at=None, gap=None, to_x=None,
          activate=False, deactivate=False):
        """İleti: etiket satırları okun üstünde. ``anchor``: middle | src | dst."""
        n = len(lines)
        self.y += (self.gap if gap is None else gap) + STEP * (n - 1) + 13
        y = self.y
        if activate:
            self.start(b, y)
        x1, x2 = self._ends(a, b)
        if to_x is not None:
            x2 = to_x
        self.d.message(x1, x2, y, None, kind=kind)
        right = x2 > x1
        if at is not None:
            lx, anc = at, ("start" if anchor == "src" and right else "end" if anchor == "src" else
                           "end" if anchor == "dst" and right else "start" if anchor == "dst" else "middle")
        elif anchor == "src":
            lx, anc = (x1 + 10, "start") if right else (x1 - 10, "end")
        elif anchor == "dst":
            lx, anc = (x2 - 14, "end") if right else (x2 + 14, "start")
        else:
            lx, anc = (x1 + x2) / 2, "middle"
        for i, v in enumerate(lines):
            self.d.label(_num(lx), y - 8 - STEP * (n - 1 - i), v, S, anchor=anc)
        if deactivate:
            self.stop(a)
        return y

    def s(self, a, *lines, h=16):
        """Kendine ileti; etiket döngünün sağında."""
        n = len(lines)
        self.y += self.gap + 2
        y = self.y
        x = self.x[a] + (5 if a in self.act else 0)
        self.d.line([(x, y), (x + 26, y), (x + 26, y + h), (x, y + h)], arrow="dolu")
        base = y + h / 2 + 5 - STEP * (n - 1) / 2
        for i, v in enumerate(lines):
            self.d.label(x + 34, _num(base + STEP * i), v, S, anchor="start")
        self.y = y + max(h, STEP * n - 6)
        return y

    def start(self, a, y=None):
        self.act[a] = (self.y if y is None else y, len(self.d.items))

    def stop(self, a, extra=8):
        """Etkinlik çubuğunu başladığı sıraya yerleştirir; sonraki çizgi ve yazılar üstte kalır."""
        y0, idx = self.act.pop(a)
        x = self.x[a]
        self.d.rect(x - 5, y0, 10, self.y + extra - y0, WHITE, width=1.3)
        item = self.d.items.pop()
        self.d.items.insert(idx, item)
        for k, (yy, ii) in list(self.act.items()):
            if ii >= idx:
                self.act[k] = (yy, ii + 1)

    def skip(self, dy):
        self.y += dy

    def open(self, kind, guard, x0, x1):
        h = {"kind": kind, "x0": x0, "x1": x1, "top": self.y + 12, "ops": [(guard, None)]}
        self.y = h["top"] + 26
        return h

    def alt(self, h, guard):
        self.y += 12
        h["ops"].append((guard, self.y))
        self.y += 22

    def close(self, h, pad=12):
        self.y += pad
        self.d.fragment(h["x0"], h["top"], h["x1"] - h["x0"], self.y - h["top"], h["kind"], h["ops"])


def bracket(d, x, y1, y2, side="left"):
    """İşlem sınırı köşeli ayracı."""
    k = 8 if side == "left" else -8
    d.line([(x + k, y1), (x, y1), (x, y2), (x + k, y2)], color=BOUNDARY, width=2)


def note(d, x, y, lines, target=None, fill=AMBER, w=None):
    return d.note_on(x, y, w, *lines, target=target, size=S, fill=fill)


# ---------------------------------------------------------------------------
# U11 · Kaydetme yanıtı kaybolunca
# ---------------------------------------------------------------------------

def save_sequence():
    d = Diagram("11", "Sıra", "Kaydetme yanıtı kaybolunca",
                "UploadQueue denemeyi Idempotency-Key K ile gönderir. API sesi tmp-uploads alanına alır, "
                "Özet1'i hesaplar, doğrular ve tekrar kaydı, deneme ve ses satırını tek veritabanı işleminde "
                "kesinleştirir. 201 yanıtı kaybolunca aynı K ve aynı sesle tekrar 200 ve aynı D1'i alır; farklı "
                "özet 409, silinmiş sonuç 404 alır, eşzamanlı ikinci istek kilitte bekleyip aynı D1'e bağlanır.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Denemeyi sakla", 176)
    X = heads(d, [("B", 92, "Tarayıcı", ": UploadQueue"), ("A", 330, "API", ": AttemptService"),
                  ("P", 590, "Veritabanı", ": PostgreSQL"), ("G", 800, "Nesne deposu", ": Garage")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "POST /api/v1/attempts", "Idempotency-Key: K · ses (WAV)", activate=True)
    q.m("A", "P", "sessions: token_sha256 → owner O", anchor="src")
    b = q.open("break", "[oturum yok ∨ süresi bitmiş]", 40, 560)
    q.m("A", "B", "401 unauthenticated", kind="reply")
    q.close(b, 8)
    q.m("A", "G", "PUT tmp-uploads/{u} (gövde akışı)", anchor="src")
    q.s("A", "sha256(ses + anlamlı alanlar) = Özet1", "ffmpeg ile çöz · biçim ve süre doğrula")
    b = q.open("break", "[boyut aşımı ∨ biçim ∨ çözme hatası]", 40, 560)
    q.m("A", "B", "413 / 415 / 422 · kalıcı yazım yok", kind="reply")
    q.close(b, 8)
    q.m("A", "P", "BEGIN", anchor="src")
    y_begin = q.y
    q.m("A", "P", "INSERT idempotency_records (O, save_attempt, O, K, Özet1, D1)",
        "ON CONFLICT DO NOTHING", anchor="src")
    q.m("P", "A", "1 satır · K satırı bu işlemde kilitli", kind="reply", anchor="dst")
    q.m("A", "P", "INSERT attempts (D1, O) · attempt_audio (anahtar, sha256, süre)", anchor="src")
    q.m("A", "G", "COPY tmp-uploads/{u} → attempt-audio/{D1}", anchor="src")
    q.m("A", "P", "COMMIT · ertelenmiş FK attempt_has_original denetlenir", anchor="src")
    y_commit = q.y
    bracket(d, 312, y_begin - 6, y_commit + 6)
    note(d, 108, y_begin + 4, ["Tek veritabanı işlemi:", "kayıt, deneme ve ses satırı",
                               "birlikte görünür. COMMIT", "olmazsa geçici ve bağsız",
                               "nesneyi süreli temizlik", "kilit altında siler."],
         target=(312, (y_begin + y_commit) / 2), w=196)
    q.m("A", "B", "201 {id: D1}", "yanıt kaybolur", kind="lost", to_x=190, at=262, gap=16)
    q.stop("A")
    q.skip(12)
    q.m("B", "A", "POST /api/v1/attempts (yeniden dene)", "aynı K · aynı ses", activate=True)
    q.s("A", "gövdeyi özetle: sha256 = Özet")
    q.skip(4)
    q.m("A", "P", "SELECT … FROM idempotency_records",
        "WHERE (O, save_attempt, O, K) FOR UPDATE", anchor="src")
    q.m("P", "A", "result_id D1 · request_sha256 Özet1 · retired_at", kind="reply", anchor="dst")
    a = q.open("alt", "[Özet = Özet1]", 40, 560)
    q.m("A", "B", "200 OK · aynı D1, yeni deneme yok", kind="reply")
    q.alt(a, "[Özet ≠ Özet1]")
    q.m("A", "B", "409 idempotency_conflict", kind="reply")
    q.alt(a, "[retired_at dolu · D1 silinmiş]")
    q.m("A", "B", "404 not_found · kaynak yaratılmaz", kind="reply")
    q.close(a, 8)
    q.stop("A", 4)
    p = q.open("par", "[istek 1 · anahtar K]", 40, 860)
    q.start("A", q.y + 6)
    q.m("A", "P", "INSERT idempotency_records … ON CONFLICT → satırı alır, işlemi sürdürür", anchor="src")
    q.alt(p, "[istek 2 · aynı K, aynı Özet1, eşzamanlı]")
    q.m("A", "P", "INSERT … ON CONFLICT → benzersiz anahtar: istek 1 bitene dek bekler", anchor="src")
    q.m("P", "A", "istek 1 COMMIT → 0 satır · SELECT → D1, Özet1", kind="reply", anchor="dst")
    q.m("A", "B", "200 OK · aynı D1", kind="reply")
    q.stop("A", 4)
    q.close(p, 8)
    d.write()


# ---------------------------------------------------------------------------
# U11b · İşçi kirası ve yayın
# ---------------------------------------------------------------------------

def worker_lease_sequence():
    d = Diagram("11b", "Sıra", "İşçi kirası ve yayın",
                "İşçi 1 bekleyen A2 işini FOR UPDATE SKIP LOCKED ile seçer, lease_token T1 ve 60 s kirayla "
                "alır ve işlerken kirayı yeniler. Durursa kira dolar ve İşçi 2 aynı satırı T2 ile kiralar. "
                "İşçi 1'in geç yayını T1 koşulunda 0 satır bulup atılır; İşçi 2 kirayı ve denemenin silinmediğini "
                "doğrulayıp kanıtı ve ready durumunu tek işlemde yayımlar.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Analiz işini kirala ve yayımla", 262)
    X = heads(d, [("G", 86, "Nesne deposu", ": Garage"), ("W1", 240, "vocalscope-worker", "İşçi 1"),
                  ("P", 480, "Veritabanı", ": PostgreSQL"), ("W2", 715, "vocalscope-worker", "İşçi 2")],
              128, 1150)
    q = Seq(d, X, 176)
    lp = q.open("loop", "[her 2 s · iş bulunana dek]", 160, 860)
    q.m("W1", "P", "BEGIN · SELECT id FROM analyses WHERE state = 'pending'",
        "OR (state = 'processing' AND lease_until < now())",
        "ORDER BY queued_at FOR UPDATE SKIP LOCKED LIMIT 1", anchor="src")
    q.m("P", "W1", "A2 satırı (kilitli satırı başka işçi atlar) ya da boş", kind="reply", anchor="dst")
    q.close(lp, 8)
    q.m("W1", "P", "UPDATE analyses SET state = 'processing', lease_token = T1,",
        "lease_until = now() + 60 s · COMMIT", anchor="src")
    q.start("W1")
    q.m("W1", "G", "GET attempt-audio/{D1}", anchor="src")
    q.m("G", "W1", "özgün ses", kind="reply")
    lp = q.open("loop", "[işlerken · kira dolmadan]", 160, 860)
    q.s("W1", "ffmpeg ile çöz → pYIN perde → ölçümler")
    q.m("W1", "P", "UPDATE analyses SET lease_until = now() + 60 s",
        "WHERE id = A2 AND lease_token = T1", anchor="src")
    y_hb = q.m("P", "W1", "1 satır", kind="reply", anchor="dst")
    q.close(lp, 8)
    q.stop("W1", 0)
    q.skip(10)
    note(d, 270, q.y, ["İşçi 1 durur (bellek, ağ kesintisi): kira yenilenmez."], target=(246, q.y + 6))
    q.skip(38)
    y_exp = q.y
    d.duration_constraint(205, y_hb + 2, y_exp, "{60 s}", side="left")
    d.label(60, y_exp + 22, "lease_until < now()", S, anchor="start", color=MUTED)
    q.skip(8)
    q.m("W2", "P", "SELECT … FOR UPDATE SKIP LOCKED LIMIT 1",
        "→ A2 (processing, kirası dolmuş)", anchor="src")
    q.m("W2", "P", "UPDATE analyses SET lease_token = T2,",
        "lease_until = now() + 60 s · COMMIT", anchor="src")
    q.start("W2")
    q.m("W2", "G", "GET attempt-audio/{D1}", anchor="src")
    q.m("G", "W2", "özgün ses", kind="reply")
    q.s("W2", "çöz → ölç", "(kira T2 yenilenir)")
    o = q.open("opt", "[İşçi 1 geç döner]", 160, 690)
    q.m("W1", "P", "BEGIN · UPDATE analyses SET state = 'ready' …",
        "WHERE id = A2 AND lease_token = T1", anchor="src")
    q.m("P", "W1", "0 satır (belirteç artık T2)", kind="reply", anchor="dst")
    q.s("W1", "ROLLBACK · geç sonuç atılır, hiçbir satır yazılmaz")
    q.close(o, 8)
    q.m("W2", "P", "BEGIN · kilitle accounts(O)",
        "→ attempts(D1) → analyses(A2)", anchor="src")
    y_b = q.y
    q.m("W2", "P", "doğrula: lease_token = T2 ∧ lease_until > now()",
        "∧ deleted_at IS NULL ∧ tombstone yok", anchor="src")
    q.m("W2", "P", "INSERT analysis_track_segments, evidence_windows,",
        "measurements, findings", anchor="src")
    q.m("W2", "P", "UPDATE state = 'ready', finished_at = now(),",
        "lease_token = NULL, lease_until = NULL · COMMIT", anchor="src")
    y_c = q.y
    q.m("P", "W2", "kanıt ve durum birlikte görünür", kind="reply", anchor="dst")
    q.stop("W2", 6)
    bracket(d, 740, y_b - 6, y_c + 6, side="right")
    d.label(750, _num((y_b + y_c) / 2 + 5), "tek işlem", S, anchor="start", color=BOUNDARY)
    q.skip(14)
    note(d, 40, q.y, ["Kira zaman aşımı üst sınırı tükenirse son durum failed, error_code",
                      "processing_timed_out olur. Yarım kanıt hiçbir okumada görünmez."])
    d.write()


# ---------------------------------------------------------------------------
# U11c · Silme ile geç sonucun yarışı
# ---------------------------------------------------------------------------

def delete_race_sequence():
    d = Diagram("11c", "Sıra", "Silme ile geç sonucun yarışı",
                "Sahip D1'i silerken işçi A2'nin sonucunu yayımlamaya çalışır. İki işlem kilitleri aynı sırayla "
                "(sahip, deneme, analiz) alır, bu yüzden biri bekler: silme önce kesinleşirse işçi silinmiş "
                "denemeyi görüp geri alır, yayın önce kesinleşirse silme yeni sonucu da erişimden kaldırır. "
                "Silmeden sonra kesit 404 alır, sahibin tekrar silmesi 204, başka hesabın silmesi 404 alır.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Denemeyi sil", 150)
    X = heads(d, [("B", 86, "Tarayıcı · sahip O", ": ApiClient"), ("Q", 222, "Tarayıcı", "başka hesap P"),
                  ("A", 370, "API", ": AttemptService"), ("P", 575, "Veritabanı", ": PostgreSQL"),
                  ("W", 760, "İşçi", "kira T2")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "DELETE /api/v1/attempts/D1", "X-Confirm-Delete: true", activate=True)
    q.s("A", "oturum → O · Origin doğrula")
    q.start("W", q.y + 14)
    p = q.open("par", "[silme]", 40, 860)
    q.m("A", "P", "BEGIN · kilitle accounts(O) → attempts(D1)", "→ analyses(A2)", anchor="src")
    q.alt(p, "[yayın]")
    q.m("W", "P", "BEGIN · aynı sıra: accounts(O)", "→ attempts(D1) → analyses(A2)", anchor="src")
    q.close(p, 8)
    a = q.open("alt", "[silme kilidi önce alır]", 40, 860)
    q.m("A", "P", "INSERT deletion_tombstones (attempt, D1, ≤ 24 sa, ≤ 30 g)", anchor="src")
    q.m("A", "P", "UPDATE attempts SET deleted_at · özet başlıklarını kaldır", anchor="src")
    q.m("A", "P", "UPDATE idempotency_records SET retired_at,", "request_sha256 = NULL · COMMIT", anchor="src")
    q.m("W", "P", "kilit açıldı · doğrula: deleted_at IS NULL?", anchor="src")
    q.m("P", "W", "hayır · tombstone (attempt, D1) var", kind="reply", anchor="dst")
    q.s("W", "ROLLBACK", "sonuç atılır")
    q.alt(a, "[yayın kilidi önce alır]")
    q.m("W", "P", "kira T2 ∧ silinmemiş → INSERT kanıt satırları",
        "state = 'ready' · COMMIT", anchor="src")
    q.m("A", "P", "kilit açıldı → aynı silme adımları · COMMIT", anchor="src")
    q.s("A", "yeni yayımlanan sonuç da erişimden", "kalkar (fiziksel temizlik ≤ 24 sa)")
    q.close(a, 8)
    q.stop("W", -8)
    q.s("A", "açık oynatma akışlarını durdur")
    q.m("A", "B", "204 No Content", kind="reply", deactivate=True)
    q.skip(8)
    q.m("B", "A", "GET /api/v1/attempts/D1/clip", "?analysisId=A2&findingId=B1", activate=True)
    q.m("A", "P", "zincir sorgusu: deleted_at IS NULL ∧ tombstone yok", anchor="src")
    q.m("P", "A", "0 satır", kind="reply", anchor="dst")
    q.m("A", "B", "404 not_found · bilinmeyenle aynı gövde", kind="reply", deactivate=True)
    q.skip(6)
    q.m("B", "A", "DELETE /api/v1/attempts/D1 (tekrar)", activate=True)
    q.m("A", "P", "deletion_tombstones (attempt, D1) · owner_id = O ?", anchor="src")
    q.m("P", "A", "karar var, sahip O", kind="reply", anchor="dst")
    q.m("A", "B", "204 No Content (aynı sonuç)", kind="reply", deactivate=True)
    q.skip(6)
    q.m("Q", "A", "DELETE …/attempts/D1", activate=True)
    q.m("A", "P", "kayıt sahibi O ≠ oturum sahibi P", anchor="src")
    q.m("A", "Q", "404 not_found (aynı gövde)", kind="reply", deactivate=True)
    q.skip(16)
    note(d, 40, q.y, ["Kilit sırası her kısa yazmada aynıdır: sahip → deneme → analiz. Bu yüzden iki işlem",
                      "birbirini kilitlemez, yalnız sıraya girer. Geç sonuç silinmiş kaynağa yayımlanamaz."])
    d.write()


# ---------------------------------------------------------------------------
# U12 · Bir bulgunun iki kaynaktan dinlenmesi
# ---------------------------------------------------------------------------

def listen_sequence():
    d = Diagram("12", "Sıra", "Bir bulgunun iki kaynaktan dinlenmesi",
                "ClipPlayer B1 bulgusunun kanıtını analysisId ve findingId ile ister. API oturumu ve "
                "bulgu → ölçüm → aralık → A2 → D1 zincirini sahip ve silme koşuluyla tek sorguda doğrular, "
                "D1 [24000, 24800) ve R1 [40000, 40800) kesitlerini API yollarıyla döndürür. Her ses isteğinde "
                "yetki yeniden denetlenir, Garage'dan bayt aralığı okunur ve 206 no-store yanıtıyla iki kaynak "
                "ayrı çalınır.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Bulguyu aç ve iki kaynağı dinle", 290)
    X = heads(d, [("B", 86, "Tarayıcı", ": ClipPlayer"), ("A", 350, "API", ": ClipService"),
                  ("P", 600, "Veritabanı", ": PostgreSQL"), ("G", 805, "Nesne deposu", ": Garage")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "GET /api/v1/attempts/D1/clip", "?analysisId=A2&findingId=B1", activate=True)
    q.m("A", "P", "sessions: token_sha256 → owner O", anchor="src")
    b = q.open("break", "[oturum yok ∨ süresi bitmiş]", 40, 575)
    q.m("A", "B", "401 unauthenticated", kind="reply")
    q.close(b, 8)
    q.m("A", "P", "zincir sorgusu (owner O): findings B1 → measurements M1",
        "→ evidence_windows → analyses A2 → attempt_audio → attempts D1",
        "deleted_at IS NULL ∧ tombstone yok · referans dalı R1 ready", anchor="src")
    q.m("P", "A", "D1 [24000, 24800) · R1 [40000, 40800) · transition_delay 220 ms", kind="reply",
        anchor="dst")
    a = q.open("alt", "[satır yok: başka sahip ∨ silinmiş ∨ yok]", 40, 575)
    q.m("A", "B", "404 not_found (aynı gövde)", kind="reply")
    q.alt(a, "[seçim aralığı süreye sığmaz]")
    q.m("A", "B", "422 invalid_range", kind="reply")
    q.alt(a, "[zincir geçerli]")
    q.skip(2)
    r_top = q.y + 4
    d.rect(258, r_top, 300, 38, WHITE)
    d.frame(258, r_top, 300, 38, "ref", 52)
    d.text(430, r_top + 25, "U12b · Açıklamayı kur", 15, anchor="middle", weight=700)
    q.skip(42)
    q.m("A", "B", "200 · attempt [24000, 24800)", "reference [40000, 40800) · aligned",
        "+220 ms · audioUrl API yolu · no-store", kind="reply")
    q.close(a, 8)
    q.stop("A", 0)
    q.m("B", "A", "GET …/clip/audio?analysisId=A2", "&findingId=B1&source=attempt", "Range: bytes=0-…",
        activate=True)
    q.m("A", "P", "yeniden denetle: oturum, sahip O, deleted_at, tombstone", anchor="src")
    q.m("A", "G", "GET attempt-audio/{D1} · Range: bytes=a-b", "(ms → bayt, D1 saatinde [24000, 24800))",
        anchor="src")
    q.m("G", "A", "bayt aralığı", kind="reply")
    a = q.open("alt", "[Range karşılanamaz]", 40, 575)
    q.m("A", "B", "416 invalid_byte_range", kind="reply")
    q.alt(a, "[geçerli]")
    q.m("A", "B", "206 Partial Content · audio/wav", "Content-Range · Cache-Control: no-store",
        kind="reply")
    q.close(a, 8)
    q.stop("A", 0)
    o = q.open("opt", "[referans erişilebilir ∧ eşleme geçerli]", 40, 860)
    q.m("B", "A", "GET …/clip/audio?analysisId=A2", "&findingId=B1&source=reference", "Range: bytes=0-…", activate=True)
    q.m("A", "P", "yeniden denetle: ri.state ready ∧ rs.deleted_at IS NULL", anchor="src")
    q.m("A", "G", "GET reference-audio/{R1} · R1 saatinde [40000, 40800)", anchor="src")
    q.m("A", "B", "206 Partial Content · no-store", kind="reply", deactivate=True)
    q.close(o, 8)
    q.skip(6)
    note(d, 40, q.y, ["+220 ms = (24220 − 23900) − (40000 − 39900). İki kaynak kendi saatinde, ayrı",
                      "oynatıcıda çalar. Ses adresi API yoludur; imzalı depo URL'si verilmez."],
         fill=TEAL)
    d.write()


# ---------------------------------------------------------------------------
# U12b · Dış açıklama ve yerel yedek
# ---------------------------------------------------------------------------

def explanation_sequence():
    d = Diagram("12b", "Sıra", "Dış açıklama ve yerel yedek",
                "ExplanationService dış hizmet açık ve ölçüm yeterliyse izin listesinden yalnız hedef kodu, "
                "ölçü adı, değer ve birimle yeni bir yük kurar ve Anthropic Messages API'yi yapılandırılmış "
                "çıktı ve 4 s süre sınırıyla çağırır. Yanıt tür, işaret, birim ve değerle doğrulanırsa "
                "kullanılır, aksi hâlde LocalTemplate yerel olgusal cümleyi verir. Hizmet kapalıysa dış "
                "istek sayısı sıfırdır.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Açıklamayı kur", 164)
    X = heads(d, [("E", 150, "API", ": ExplanationService"), ("L", 320, "izin listesi", ": AllowList"),
                  ("D", 490, "bağdaştırıcı", ": AnthropicAdapter"), ("X", 650, "dış hizmet", "Anthropic API"),
                  ("T", 800, "bağdaştırıcı", ": LocalTemplate")], 128, 1150)
    q = Seq(d, X, 190, gap=18)
    q.y += 30
    d.message(30, X["E"], q.y, None, kind="found")
    d.label(34, q.y - 25, "explain(M1,", S, anchor="start")
    d.label(34, q.y - 8, "aralık)", S, anchor="start")
    q.start("E")
    a = q.open("alt", "[dış hizmet kapalı ∨ devre kesici açık]", 40, 870)
    q.m("E", "T", "render(M1, aralık)", anchor="src")
    q.m("T", "E", "yerel cümle · explanation.state = local · dış istek 0", kind="reply", anchor="dst")
    q.alt(a, "[ölçüm yetersiz ∨ dayanak yok]")
    q.m("E", "T", "renderGap(neden)", anchor="src")
    q.m("T", "E", "yalnız neden etiketi · state = insufficient", kind="reply", anchor="dst")
    q.alt(a, "[dış hizmet açık ∧ ölçüm geçerli]")
    q.m("E", "L", "build(note_transition, M1)", anchor="src")
    q.m("L", "E", '{"goalCode": "note_transition",', '"transitionDelay": {"value": 220, "unit": "ms"}}',
        kind="reply", anchor="dst")
    q.m("E", "D", "explain(yük)", anchor="src")
    q.m("D", "X", "POST /v1/messages", "output_config.format = json_schema", "zaman sınırı 4 s",
        anchor="src")
    q.m("X", "D", "yapılandırılmış ifade (JSON)", kind="reply", anchor="dst")
    q.m("D", "E", "ifade · zaman aşımı · hata", kind="reply", anchor="dst")
    q.s("E", "doğrula: ölçü türü, işaret, birim,", "değer = M1 · yön tutarlı")
    a2 = q.open("alt", "[yanıt geldi ∧ doğrulandı]", 60, 850)
    q.s("E", "state = verified_external · aralık metni ve", "kesit bağlantısını ürün ekler")
    q.alt(a2, "[doğrulama başarısız ∨ > 4 s ∨ 5xx ∨ kesinti]")
    q.m("E", "T", "render(M1, aralık)", anchor="src")
    q.m("T", "E", "yerel olgusal cümle · state = local", kind="reply", anchor="dst")
    q.close(a2, 10)
    q.close(a, 10)
    y_ret = q.y + 50
    d.message(X["E"] - 5, 30, y_ret, None, kind="reply")
    d.label(34, y_ret - 25, "Explanation", S, anchor="start")
    d.label(34, y_ret - 8, "{state, text}", S, anchor="start")
    q.y = y_ret
    q.stop("E", 8)
    q.skip(40)
    note(d, 40, q.y, ["AllowList yüküne girmez: ses, referans içeriği, döküm, serbest metin, dosya adı,",
                      "zaman aralığı, kişi veya kayıt kimliği, bağlantı. Hizmet kapalıysa dış istek sayısı 0",
                      "(KAB-19). Dış çağrı kayıt, oynatma ve hazır ölçüm yollarını beklemez (KAB-20)."])
    d.write()


# ---------------------------------------------------------------------------
# U13 · İletişim
# ---------------------------------------------------------------------------

def _obj(d, x, y, w, name, fill=BLUE):
    d.rect(x, y, w, 42, fill)
    d.text(_num(x + w / 2), y + 27, name, 16, anchor="middle", weight=700, underline=True)


def communication():
    d = Diagram("13", "İletişim", "Kesit isteği hangi nesnelerden geçer?",
                "ClipPlayer kesit kanıtını ve sesi ClipController'dan ister. Denetleyici önce SessionGuard ile "
                "oturumu çözer, OwnershipQuery ve AttemptRepository ile bulgu zincirini sahip ve silme "
                "koşuluyla yükler, ses isteğinde yetkiyi yeniden denetleyip ObjectStoreAdapter üzerinden "
                "Garage'dan bayt aralığı okur. Oturum yoksa 401, başka sahip, silinmiş veya olmayan kaynak "
                "aynı 404 gövdesini alır.", 700, width=1240)
    d.frame(18, 92, 1204, 524, "sd Kesiti aç ve oynat", 196)
    _obj(d, 40, 330, 210, ":ClipPlayer")
    _obj(d, 505, 330, 210, ":ClipController", TEAL)
    _obj(d, 505, 140, 210, ":SessionGuard")
    _obj(d, 955, 330, 230, ":OwnershipQuery")
    _obj(d, 955, 140, 230, ":AttemptRepository")
    _obj(d, 505, 540, 210, ":ObjectStoreAdapter")
    _obj(d, 955, 540, 230, ":Garage", WHITE)
    d.line([(250, 351), (505, 351)])
    d.line([(610, 330), (610, 182)])
    d.line([(715, 351), (955, 351)])
    d.line([(1110, 330), (1110, 182)])
    d.line([(610, 372), (610, 540)])
    d.line([(715, 561), (955, 561)])
    # P ↔ C
    d.line([(300, 338), (450, 338)], arrow="dolu")
    d.lines(262, 299, ["1 : GET /clip?analysisId=A2&findingId=B1",
                       "2 : GET /clip/audio?…&source · Range"], size=S, step=STEP + 2)
    d.line([(450, 365), (300, 365)], arrow="ok", dashed=True)
    d.lines(48, 396, ["1.1a [oturum yok] : 401 unauthenticated",
                      "1.2a [başka sahip ∨ yok ∨ silindi] : 404 not_found",
                      "1.4 : 200 ClipEvidence",
                      "2.3 [Range geçerli] : 206 Partial Content · no-store",
                      "2.3a [Range karşılanamaz] : 416"], size=S, step=STEP + 2)
    # C → S
    d.line([(624, 298), (624, 214)], arrow="dolu")
    d.text(638, 252, "1.1 : resolveSession(cookie)", S)
    d.text(638, 271, "→ ownerId", S, color=MUTED)
    # C → O
    d.line([(760, 338), (910, 338)], arrow="dolu")
    d.lines(728, 299, ["1.2 [oturum geçerli] : loadChain(B1, O)",
                       "2.1 : recheck(O, deletedAt, tombstone)"], size=S, step=STEP + 2)
    # O → R
    d.line([(1124, 298), (1124, 214)], arrow="dolu")
    d.lines(1100, 214, ["1.2.1 : findChain(B1, O)", "SQL JOIN findings → … → attempts",
                        "deleted_at IS NULL ∧ tombstone yok"], size=S, step=STEP + 2, anchor="end")
    # C kendine
    d.line([(690, 372), (690, 400), (740, 400), (740, 384), (715, 384)], arrow="dolu")
    d.text(752, 404, "1.3 [sahip ∧ ¬silindi] : buildClip()", S)
    # C → A
    d.line([(624, 430), (624, 510)], arrow="dolu")
    d.text(638, 466, "2.2 [yetki geçerli] : rangedGet(key, bytes)", S)
    d.text(638, 485, "key = attempt-audio/{D1}", S, color=MUTED)
    # A → G
    d.line([(760, 550), (910, 550)], arrow="dolu")
    d.text(728, 532, "2.2.1 : GetObject · Range: bytes=a-b", S)
    d.text(40, 643, "Sıra numarası iç içe çağrıyı gösterir: 1.2.1, 1.2'nin içindedir; a ekli numara aynı adımın "
                    "seçeneğidir. Ses adresi API yoludur, depo konumu ve imzalı URL istemciye verilmez.", 15)
    d.text(40, 667, "Örnek: B1 → M1 → kanıt aralığı → A2 → D1. Başka hesap aynı bağlantıyı açarsa 1.2a "
                    "döner ve D1'in varlığı açığa çıkmaz.", 15)
    d.write()


# ---------------------------------------------------------------------------
# U14 · Etkileşime genel bakış
# ---------------------------------------------------------------------------

def _ref(d, x, y, w, h, title, sub=None):
    d.frame(x, y, w, h, "ref", 52)
    if sub:
        d.text(_num(x + w / 2 + 20), y + 25, title, 16, anchor="middle", weight=700)
        d.text(_num(x + w / 2 + 20), y + 45, sub, S, anchor="middle")
    else:
        d.text(_num(x + w / 2 + 20), _num(y + h / 2 + 6), title, 16, anchor="middle", weight=700)


def _sd(d, x, y, w, h, title, left, right, msgs, loop=None, inset=48):
    """Satır içi etkileşim: iki küçük yaşam çizgisi ve iletiler [(etiket, dönüş mü)]."""
    tab = int(round(text_width(title, 16, 700) + 30))
    d.frame(x, y, w, h, title, tab)
    lx, rx = x + inset, x + w - inset
    for cx, name in ((lx, left), (rx, right)):
        bw = fit_width(name, 14, 700, 8)
        d.rect(_num(cx - bw / 2), y + 38, bw, 24, BLUE)
        d.text(cx, y + 55, name, 14, anchor="middle", weight=700)
        d.line([(cx, y + 62), (cx, y + h - 8)], dashed=True, color=GRAY, width=1.2)
    yy = y + 90
    for i, (label, reply) in enumerate(msgs):
        if loop is not None and i == loop[0]:
            yy += 6
            d.fragment(x + 12, yy - 26, w - 24, 30 + 30 * loop[1] + 6, "loop", [(loop[2], None)])
            yy += 30
        a, b = (rx, lx) if reply else (lx, rx)
        d.message(a, b, yy, None, kind="reply" if reply else "sync")
        d.label(_num((lx + rx) / 2), yy - 7, label, S)
        yy += 30
    return lx, rx


def _guard(d, x, y, text, anchor="start"):
    d.label(x, y, text, S, anchor=anchor)


def interaction_overview():
    d = Diagram("14", "Etkileşime genel bakış", "Kayıttan dinlemeye, A/B'ye ve özete",
                "Akış kaydetme etkileşimiyle başlar. Analiz istenirse tarayıcı durumu sorgularken işçi işi "
                "kiralayıp yayımlar; ready ve bulgu varsa bulgu iki kaynaktan dinlenir ve isteğe bağlı açıklama "
                "açılır, yoksa seçili aralık dinlenir. Ardından iki deneme A/B dinlenebilir, aynı hedef ve "
                "bölümde en az üç deneme varsa geçmiş özeti açılır; silme onaylanırsa U11c etkileşimi çalışır.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Kayıt ve inceleme akışı", 232)
    cx = 300
    d.initial(cx, 136)
    d.line([(cx, 144), (cx, 160)], arrow="ok")
    _ref(d, 110, 160, 380, 60, "U11 · Denemeyi sakla", "POST /attempts → 201 D1 (tekrar 200)")
    d.line([(cx, 220), (cx, 244)], arrow="ok")
    d.decision(cx, 257)
    d.line([(cx + 19, 257), (850, 257), (850, 590)], arrow="ok")
    _guard(d, 335, 249, "[yalnız dinle]")
    d.line([(cx, 270), (cx, 296)], arrow="ok")
    _guard(d, cx + 10, 288, "[analiz istendi]")
    d.bar(90, 720, 299)
    d.line([(cx, 302), (cx, 320)], arrow="ok")
    _sd(d, 40, 320, 450, 180, "sd Analiz iste ve durumu oku", "Tarayıcı", "API",
        [("POST /attempts/D1/analyses → 202 A2", False),
         ("GET /attempts/D1/analyses/A2 → 200 {state}", False)],
        loop=(1, 1, "[state ∈ {pending, processing}]"), inset=60)
    d.line([(640, 302), (640, 354)], arrow="ok")
    _ref(d, 520, 354, 290, 62, "U11b · İşçi kirası", "SKIP LOCKED · tek işlemde yayın")
    d.line([(640, 416), (640, 521)], arrow="ok")
    d.line([(cx, 500), (cx, 521)], arrow="ok")
    d.bar(90, 720, 524)
    d.line([(cx, 527), (cx, 547)], arrow="ok")
    d.decision(cx, 560)
    d.line([(cx + 19, 560), (700, 560), (700, 590)], arrow="ok")
    _guard(d, 330, 551, "[insufficient ∨ failed ∨ bulgu yok]")
    d.line([(cx, 573), (cx, 598)], arrow="ok")
    _guard(d, cx + 10, 590, "[ready ∧ bulgu var]")
    _ref(d, 110, 598, 380, 60, "U12 · Bulguyu aç, iki kaynağı dinle", "GET /clip → 200 · /clip/audio → 206")
    _sd(d, 560, 590, 300, 150, "sd Seçili aralığı dinle", "Tarayıcı", "API",
        [("GET /clip?startMs&endMs → 200", False), ("/clip/audio?source=attempt → 206", False)],
        inset=40)
    d.line([(cx, 658), (cx, 678)], arrow="ok")
    d.decision(cx, 691)
    d.line([(cx, 704), (cx, 724)], arrow="ok")
    _guard(d, cx + 10, 718, "[açıklama istendi]")
    _ref(d, 110, 724, 380, 56, "U12b · Dış açıklama ve yerel yedek")
    d.line([(cx - 19, 691), (64, 691), (64, 816), (cx - 19, 816)], arrow="ok")
    _guard(d, 72, 684, "[istenmedi]")
    d.line([(cx, 780), (cx, 803)], arrow="ok")
    d.line([(710, 740), (710, 816), (cx + 19, 816)], arrow="ok")
    d.decision(cx, 816)
    d.line([(cx, 829), (cx, 856)], arrow="ok")
    d.decision(cx, 869)
    d.line([(cx + 19, 869), (565, 869)], arrow="ok")
    _guard(d, 330, 861, "[iki deneme seçildi]")
    _sd(d, 565, 832, 285, 116, "sd A/B dinle", "Tarayıcı", "API",
        [("GET /comparisons?a[…]&b[…] → 200", False)], inset=40)
    d.line([(cx, 882), (cx, 967)], arrow="ok")
    _guard(d, cx + 10, 924, "[başka seçim]")
    d.decision(cx, 980)
    d.line([(cx + 19, 980), (565, 980)], arrow="ok")
    _guard(d, 326, 972, "[aynı hedef ∧ bölüm ∧ ≥ 3 deneme]")
    _sd(d, 565, 958, 285, 116, "sd Geçmiş özeti", "Tarayıcı", "API",
        [("GET /history/summary?… → 200", False)], inset=40)
    d.line([(cx - 19, 980), (150, 980), (150, 1010)], arrow="ok")
    _guard(d, 274, 972, "[silme onaylandı]", anchor="end")
    _ref(d, 40, 1010, 230, 56, "U11c · Denemeyi sil")
    d.line([(150, 1066), (150, 1124)], arrow="ok")
    d.final(150, 1136)
    d.line([(cx, 993), (cx, 1087)], arrow="ok")
    _guard(d, cx + 10, 1046, "[inceleme biter]")
    d.line([(850, 890), (868, 890), (868, 1100), (cx + 19, 1100)], arrow="ok")
    d.line([(850, 1016), (868, 1016)])
    d.decision(cx, 1100)
    d.line([(cx, 1113), (cx, 1124)], arrow="ok")
    d.final(cx, 1136)
    d.write()


# ---------------------------------------------------------------------------
# U15 · Zamanlama
# ---------------------------------------------------------------------------

def _hdur(d, x1, x2, y, label, lx=None, anchor="start", color=LINE):
    """Yatay süre kısıtı: iki uçta dik çentik, aralarında oklu çizgi ve {…} etiketi."""
    d.line([(x1, y - 5), (x1, y + 5)], width=1.2, color=color)
    d.line([(x2, y - 5), (x2, y + 5)], width=1.2, color=color)
    if x2 - x1 >= 30:
        d.link([(x1, y), (x2, y)], start="ok_bas", end="ok", width=1.3, color=color)
    else:
        d.line([(x1, y), (x2, y)], width=1.3, color=color)
    d.label(_num(lx if lx is not None else x2 + 8), y + 5, label, S, anchor=anchor,
            color=INK if color == LINE else color)


def _timeline(d, ys, steps, x_end, color="#166b68"):
    """Durum zaman çizgisi: steps = [(x, düzey adı)], düzey y'si ``ys`` sözlüğünden."""
    pts = []
    for x, lvl in steps:
        y = ys[lvl]
        if pts:
            pts.append((x, pts[-1][1]))
        pts.append((x, y))
    pts.append((x_end, pts[-1][1]))
    d.line(pts, color=color, width=2.6)


def timing():
    d = Diagram("15", "Zamanlama", "Canlı iz gecikmesi ve oynatma isabeti",
                "Üst çerçevede tek bir ses olayının ilk örneğinden ekranda görünen iz noktasına kadar "
                "giriş tamponu, 42,7 ms perde penceresi, hesap, rAF ve sunum sürelerinin toplamı yaklaşık "
                "120 ms'dir; kabul ölçütü bu tek örnek değil, her profilde en az 100 olayda p95 ≤ 300 ms'dir. "
                "Alt çerçevede D1 dosya saatinde 24000 ms etiketi 24080 ms'de açılır; 80 ms sapma 150 ms "
                "sınırının içindedir ve +220 ms nota geçişi farkından ayrıdır.", 700, width=1240)
    T = lambda t: _num(400 + 2.65 * t)
    xe = T(300)
    d.frame(18, 90, 1204, 408, "sd Canlı iz · tek olay örneği", 260)
    rows = [
        ("Mikrofon", "ses girişi", ["ses olayı", "sessiz"], 140,
         [(360, "sessiz"), (T(0), "ses olayı")]),
        ("AudioWorklet", "128 kare kuantum", ["tamponlar", "boşta"], 198,
         [(360, "boşta"), (T(0), "tamponlar"), (T(20), "boşta")]),
        ("PitchWorker", "2048 örnek · 48 kHz", ["hesaplar", "pencere dolar", "boşta"], 256,
         [(360, "boşta"), (T(20), "pencere dolar"), (T(62.7), "hesaplar"), (T(67.7), "boşta")]),
        ("TraceRenderer", "rAF ile çizer", ["çizer", "kareyi bekler"], 332,
         [(360, "kareyi bekler"), (T(84.4), "çizer"), (T(88.4), "kareyi bekler")]),
        ("Ekran", "compositor", ["iz görünür", "sunum bekler", "eski kare"], 390,
         [(360, "eski kare"), (T(84.4), "sunum bekler"), (T(117.4), "iz görünür")]),
    ]
    ly = {}
    for i, (name, sub, levels, top, steps) in enumerate(rows):
        ys = {lvl: top + 18 * j for j, lvl in enumerate(levels)}
        ly[name] = ys
        d.text(36, top + 4, name, 15, weight=700)
        d.text(36, top + 22, sub, S, color=MUTED)
        for lvl, y in ys.items():
            d.text(350, y + 5, lvl, S, anchor="end")
        _timeline(d, ys, steps, xe)
        if i:
            d.line([(30, top - 30), (1210, top - 30)], color="#cfdae7", width=1)
    for t in (0, 117.4):
        d.line([(T(t), 128), (T(t), 448)], dashed=True, color="#8494a8", width=1.1)
    d.line([(xe, 128), (xe, 448)], dashed=True, color=BOUNDARY, width=1.6)
    # iletiler
    d.line([(T(20), ly["AudioWorklet"]["boşta"]), (T(20), ly["PitchWorker"]["pencere dolar"] - 4)],
           arrow="ok", width=1.3)
    d.line([(T(67.7), ly["PitchWorker"]["boşta"]), (T(67.7), ly["TraceRenderer"]["kareyi bekler"] - 4)],
           arrow="ok", width=1.3)
    d.line([(T(88.4), ly["TraceRenderer"]["kareyi bekler"]), (T(88.4), ly["Ekran"]["sunum bekler"] - 4)],
           arrow="ok", width=1.3)
    # süre kısıtları
    _hdur(d, T(0), T(20), 184, "{≈ 20 ms giriş tamponu}")
    _hdur(d, T(20), T(62.7), 242, "{42,7 ms}", lx=T(20) - 8, anchor="end")
    _hdur(d, T(62.7), T(67.7), 242, "{< 5 ms hesap}")
    _hdur(d, T(67.7), T(84.4), 314, "{≤ 16,7 ms rAF bekleme}")
    _hdur(d, T(84.4), T(117.4), 376, "{≈ 33 ms sunum}")
    d.label(1188, 314, "{p95 ≤ 300 ms · her profilde ≥ 100 olay}", S, anchor="end", color=BOUNDARY)
    d.label(1188, 332, "KAB-03 · NFR-01 · ölçüt bu tek örnek değil", S, anchor="end", color=BOUNDARY)
    # eksen
    d.line([(360, 448), (1205, 448)], arrow="ok")
    for t, lab in [(0, "0"), (20, "20"), (62.7, "62,7"), (84.4, "84,4"), (117.4, "117,4"), (200, "200"),
                   (300, "300 ms")]:
        d.line([(T(t), 444), (T(t), 452)], width=1.2)
        d.text(T(t), 468, lab, S, anchor="middle")
    _hdur(d, T(0), T(117.4), 486, "{≈ 120 ms · tek olay örneği: 20 + 42,7 + 5 + 16,7 + 33 ≈ 117}")

    # alt çerçeve: oynatma
    d.frame(18, 506, 1204, 190, "sd Oynatma · D1 dosya saati", 250)
    F = lambda t: _num(400 + 1.59 * (t - 23800))
    d.text(36, 568, "D1 etiketi", 15, weight=700)
    d.text(36, 604, "ClipPlayer çıkışı", 15, weight=700)
    for yb, cut, left, right in [(550, F(24000), "etiket öncesi", "etiket: 24000 ms"),
                                 (586, F(24080), "sessiz", "çalıyor · ilk örnek 24080 ms")]:
        h = 26
        d.polygon([(360, yb), (cut - 6, yb), (cut, yb + h / 2), (cut - 6, yb + h), (360, yb + h)], WHITE)
        d.polygon([(cut, yb + h / 2), (cut + 6, yb), (1195, yb), (1195, yb + h), (cut + 6, yb + h)], TEAL)
        d.text(370, yb + 18, left, S)
        d.text(cut + 14, yb + 18, right, S, weight=700)
    d.line([(F(24220), 544), (F(24220), 622)], dashed=True, color="#8494a8", width=1.1)
    d.label(1195, 540, "24220 ms: +220 ms nota geçişi farkı · ayrı ölçüm, oynatma hatası değil", S,
            anchor="end")
    d.line([(360, 626), (1205, 626)], arrow="ok")
    for t, anc in ((23850, "middle"), (24000, "end"), (24080, "start"), (24150, "middle"), (24220, "middle")):
        d.line([(F(t), 622), (F(t), 630)], width=1.2)
        d.text(F(t) + (-3 if anc == "end" else 3 if anc == "start" else 0), 645, str(t), S, anchor=anc)
    _hdur(d, F(24000), F(24080), 664, "{|Δ| = 80 ms}", lx=F(24000) - 8, anchor="end")
    _hdur(d, F(23850), F(24150), 684, "{|Δ| ≤ 150 ms, olayların ≥ %95'i} · KAB-06 · NFR-02",
          lx=F(23850) - 8, anchor="end", color=BOUNDARY)
    d.write()


FIGURES = {
    "11": save_sequence,
    "11b": worker_lease_sequence,
    "11c": delete_race_sequence,
    "12": listen_sequence,
    "12b": explanation_sequence,
    "13": communication,
    "14": interaction_overview,
    "15": timing,
}
