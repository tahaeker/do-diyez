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
    d = Diagram("11", "Sequence", "When the save response is lost",
                "UploadQueue sends the attempt with Idempotency-Key K. The API stores the audio in tmp-uploads, "
                "computes Digest1, validates it, and commits the idempotency record, attempt and audio row in "
                "one database transaction. If the 201 response is lost, a retry with the same K and audio gets "
                "200 and the same D1; a different digest gets 409, a deleted result gets 404, and a concurrent "
                "second request waits on the lock and binds to the same D1.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Save the attempt", 176)
    X = heads(d, [("B", 92, "Browser", ": UploadQueue"), ("A", 330, "API", ": AttemptService"),
                  ("P", 590, "Database", ": PostgreSQL"), ("G", 800, "Object store", ": Garage")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "POST /api/v1/attempts", "Idempotency-Key: K · audio (WAV)", activate=True)
    q.m("A", "P", "sessions: token_sha256 → owner O", anchor="src")
    b = q.open("break", "[no session ∨ expired]", 40, 560)
    q.m("A", "B", "401 unauthenticated", kind="reply")
    q.close(b, 8)
    q.m("A", "G", "PUT tmp-uploads/{u} (body stream)", anchor="src")
    q.s("A", "sha256(audio + significant fields) = Digest1", "decode with ffmpeg · check format and duration")
    b = q.open("break", "[too large ∨ format ∨ decode error]", 40, 560)
    q.m("A", "B", "413 / 415 / 422 · nothing persisted", kind="reply")
    q.close(b, 8)
    q.m("A", "P", "BEGIN", anchor="src")
    y_begin = q.y
    q.m("A", "P", "INSERT idempotency_records (O, save_attempt, O, K, Digest1, D1)",
        "ON CONFLICT DO NOTHING", anchor="src")
    q.m("P", "A", "1 row · K row locked in this transaction", kind="reply", anchor="dst")
    q.m("A", "P", "INSERT attempts (D1, O) · attempt_audio (key, sha256, duration)", anchor="src")
    q.m("A", "G", "COPY tmp-uploads/{u} → attempt-audio/{D1}", anchor="src")
    q.m("A", "P", "COMMIT · deferred FK attempt_has_original checked", anchor="src")
    y_commit = q.y
    bracket(d, 312, y_begin - 6, y_commit + 6)
    note(d, 108, y_begin + 4, ["One database transaction:", "record, attempt and audio row",
                               "appear together. Without", "COMMIT, the scheduled cleanup",
                               "deletes the temporary,", "unlinked object under lock."],
         target=(312, (y_begin + y_commit) / 2), w=196)
    q.m("A", "B", "201 {id: D1}", "response lost", kind="lost", to_x=190, at=262, gap=16)
    q.stop("A")
    q.skip(12)
    q.m("B", "A", "POST /api/v1/attempts (retry)", "same K · same audio", activate=True)
    q.s("A", "digest the body: sha256 = Digest")
    q.skip(4)
    q.m("A", "P", "SELECT … FROM idempotency_records",
        "WHERE (O, save_attempt, O, K) FOR UPDATE", anchor="src")
    q.m("P", "A", "result_id D1 · request_sha256 Digest1 · retired_at", kind="reply", anchor="dst")
    a = q.open("alt", "[Digest = Digest1]", 40, 560)
    q.m("A", "B", "200 OK · same D1, no new attempt", kind="reply")
    q.alt(a, "[Digest ≠ Digest1]")
    q.m("A", "B", "409 idempotency_conflict", kind="reply")
    q.alt(a, "[retired_at set · D1 deleted]")
    q.m("A", "B", "404 not_found · no resource created", kind="reply")
    q.close(a, 8)
    q.stop("A", 4)
    p = q.open("par", "[request 1 · key K]", 40, 860)
    q.start("A", q.y + 6)
    q.m("A", "P", "INSERT idempotency_records … ON CONFLICT → takes the row, continues", anchor="src")
    q.alt(p, "[request 2 · same K, same Digest1, concurrent]")
    q.m("A", "P", "INSERT … ON CONFLICT → unique key: waits for request 1", anchor="src")
    q.m("P", "A", "request 1 COMMIT → 0 rows · SELECT → D1, Digest1", kind="reply", anchor="dst")
    q.m("A", "B", "200 OK · same D1", kind="reply")
    q.stop("A", 4)
    q.close(p, 8)
    d.write()


# ---------------------------------------------------------------------------
# U11b · İşçi kirası ve yayın
# ---------------------------------------------------------------------------

def worker_lease_sequence():
    d = Diagram("11b", "Sequence", "Worker lease and publication",
                "Worker 1 selects the pending job A2 with FOR UPDATE SKIP LOCKED, takes it with lease_token T1 "
                "and a 60 s lease, and renews the lease while working. If it stalls, the lease expires and "
                "Worker 2 leases the same row with T2. Worker 1's late publication finds 0 rows under the T1 "
                "condition and is discarded; Worker 2 checks the lease and that the attempt is not deleted, "
                "then publishes the evidence and the ready state in one transaction.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Lease and publish an analysis job", 262)
    X = heads(d, [("G", 86, "Object store", ": Garage"), ("W1", 240, "vocalscope-worker", "Worker 1"),
                  ("P", 480, "Database", ": PostgreSQL"), ("W2", 715, "vocalscope-worker", "Worker 2")],
              128, 1150)
    q = Seq(d, X, 176)
    lp = q.open("loop", "[every 2 s · until a job is found]", 160, 860)
    q.m("W1", "P", "BEGIN · SELECT id FROM analyses WHERE state = 'pending'",
        "OR (state = 'processing' AND lease_until < now())",
        "ORDER BY queued_at FOR UPDATE SKIP LOCKED LIMIT 1", anchor="src")
    q.m("P", "W1", "row A2 (a locked row is skipped by other workers) or empty", kind="reply", anchor="dst")
    q.close(lp, 8)
    q.m("W1", "P", "UPDATE analyses SET state = 'processing', lease_token = T1,",
        "lease_until = now() + 60 s · COMMIT", anchor="src")
    q.start("W1")
    q.m("W1", "G", "GET attempt-audio/{D1}", anchor="src")
    q.m("G", "W1", "original audio", kind="reply")
    lp = q.open("loop", "[while working · before the lease expires]", 160, 860)
    q.s("W1", "decode with ffmpeg → pYIN pitch → measurements")
    q.m("W1", "P", "UPDATE analyses SET lease_until = now() + 60 s",
        "WHERE id = A2 AND lease_token = T1", anchor="src")
    y_hb = q.m("P", "W1", "1 row", kind="reply", anchor="dst")
    q.close(lp, 8)
    q.stop("W1", 0)
    q.skip(10)
    note(d, 270, q.y, ["Worker 1 stalls (memory, network outage): lease not renewed."], target=(246, q.y + 6))
    q.skip(38)
    y_exp = q.y
    d.duration_constraint(205, y_hb + 2, y_exp, "{60 s}", side="left")
    d.label(60, y_exp + 22, "lease_until < now()", S, anchor="start", color=MUTED)
    q.skip(8)
    q.m("W2", "P", "SELECT … FOR UPDATE SKIP LOCKED LIMIT 1",
        "→ A2 (processing, lease expired)", anchor="src")
    q.m("W2", "P", "UPDATE analyses SET lease_token = T2,",
        "lease_until = now() + 60 s · COMMIT", anchor="src")
    q.start("W2")
    q.m("W2", "G", "GET attempt-audio/{D1}", anchor="src")
    q.m("G", "W2", "original audio", kind="reply")
    q.s("W2", "decode → measure", "(lease T2 renewed)")
    o = q.open("opt", "[Worker 1 returns late]", 160, 690)
    q.m("W1", "P", "BEGIN · UPDATE analyses SET state = 'ready' …",
        "WHERE id = A2 AND lease_token = T1", anchor="src")
    q.m("P", "W1", "0 rows (token is now T2)", kind="reply", anchor="dst")
    q.s("W1", "ROLLBACK · late result discarded, no rows written")
    q.close(o, 8)
    q.m("W2", "P", "BEGIN · lock accounts(O)",
        "→ attempts(D1) → analyses(A2)", anchor="src")
    y_b = q.y
    q.m("W2", "P", "check: lease_token = T2 ∧ lease_until > now()",
        "∧ deleted_at IS NULL ∧ no tombstone", anchor="src")
    q.m("W2", "P", "INSERT analysis_track_segments, evidence_windows,",
        "measurements, findings", anchor="src")
    q.m("W2", "P", "UPDATE state = 'ready', finished_at = now(),",
        "lease_token = NULL, lease_until = NULL · COMMIT", anchor="src")
    y_c = q.y
    q.m("P", "W2", "evidence and state appear together", kind="reply", anchor="dst")
    q.stop("W2", 6)
    bracket(d, 740, y_b - 6, y_c + 6, side="right")
    d.label(750, _num((y_b + y_c) / 2 + 5), "one transaction", S, anchor="start", color=BOUNDARY)
    q.skip(14)
    note(d, 40, q.y, ["If the lease timeout limit runs out, the final state is failed with error_code",
                      "processing_timed_out. Partial evidence is never visible to any read."])
    d.write()


# ---------------------------------------------------------------------------
# U11c · Silme ile geç sonucun yarışı
# ---------------------------------------------------------------------------

def delete_race_sequence():
    d = Diagram("11c", "Sequence", "Deletion racing a late result",
                "While the owner deletes D1, the worker tries to publish the result of A2. Both transactions take "
                "locks in the same order (owner, attempt, analysis), so one waits: if the deletion commits "
                "first, the worker sees the deleted attempt and rolls back; if the publication commits first, "
                "the deletion also removes the new result from access. After deletion the clip gets 404, a "
                "repeated deletion by the owner gets 204, and a deletion by another account gets 404.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Delete the attempt", 150)
    X = heads(d, [("B", 86, "Browser · owner O", ": ApiClient"), ("Q", 222, "Browser", "other account P"),
                  ("A", 370, "API", ": AttemptService"), ("P", 575, "Database", ": PostgreSQL"),
                  ("W", 760, "Worker", "lease T2")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "DELETE /api/v1/attempts/D1", "X-Confirm-Delete: true", activate=True)
    q.s("A", "session → O · check Origin")
    q.start("W", q.y + 14)
    p = q.open("par", "[deletion]", 40, 860)
    q.m("A", "P", "BEGIN · lock accounts(O) → attempts(D1)", "→ analyses(A2)", anchor="src")
    q.alt(p, "[publication]")
    q.m("W", "P", "BEGIN · same order: accounts(O)", "→ attempts(D1) → analyses(A2)", anchor="src")
    q.close(p, 8)
    a = q.open("alt", "[deletion takes the lock first]", 40, 860)
    q.m("A", "P", "INSERT deletion_tombstones (attempt, D1, ≤ 24 sa, ≤ 30 g)", anchor="src")
    q.m("A", "P", "UPDATE attempts SET deleted_at · remove summary headers", anchor="src")
    q.m("A", "P", "UPDATE idempotency_records SET retired_at,", "request_sha256 = NULL · COMMIT", anchor="src")
    q.m("W", "P", "lock released · check: deleted_at IS NULL?", anchor="src")
    q.m("P", "W", "no · tombstone (attempt, D1) exists", kind="reply", anchor="dst")
    q.s("W", "ROLLBACK", "result discarded")
    q.alt(a, "[publication takes the lock first]")
    q.m("W", "P", "lease T2 ∧ not deleted → INSERT evidence rows",
        "state = 'ready' · COMMIT", anchor="src")
    q.m("A", "P", "lock released → same deletion steps · COMMIT", anchor="src")
    q.s("A", "the newly published result is also", "removed from access (physical cleanup ≤ 24 h)")
    q.close(a, 8)
    q.stop("W", -8)
    q.s("A", "stop open playback streams")
    q.m("A", "B", "204 No Content", kind="reply", deactivate=True)
    q.skip(8)
    q.m("B", "A", "GET /api/v1/attempts/D1/clip", "?analysisId=A2&findingId=B1", activate=True)
    q.m("A", "P", "chain query: deleted_at IS NULL ∧ no tombstone", anchor="src")
    q.m("P", "A", "0 rows", kind="reply", anchor="dst")
    q.m("A", "B", "404 not_found · same body as for unknown", kind="reply", deactivate=True)
    q.skip(6)
    q.m("B", "A", "DELETE /api/v1/attempts/D1 (repeat)", activate=True)
    q.m("A", "P", "deletion_tombstones (attempt, D1) · owner_id = O ?", anchor="src")
    q.m("P", "A", "tombstone exists, owner O", kind="reply", anchor="dst")
    q.m("A", "B", "204 No Content (same result)", kind="reply", deactivate=True)
    q.skip(6)
    q.m("Q", "A", "DELETE …/attempts/D1", activate=True)
    q.m("A", "P", "recording owner O ≠ session owner P", anchor="src")
    q.m("A", "Q", "404 not_found (same body)", kind="reply", deactivate=True)
    q.skip(16)
    note(d, 40, q.y, ["The lock order is the same in every short write: owner → attempt → analysis. So the two",
                      "transactions never deadlock; they only queue. A late result cannot be published to a deleted resource."])
    d.write()


# ---------------------------------------------------------------------------
# U12 · Bir bulgunun iki kaynaktan dinlenmesi
# ---------------------------------------------------------------------------

def listen_sequence():
    d = Diagram("12", "Sequence", "Listening to a finding from two sources",
                "ClipPlayer requests the evidence of finding B1 with analysisId and findingId. The API checks the "
                "session and the finding → measurement → interval → A2 → D1 chain in one query with the owner "
                "and deletion conditions, and returns the clips D1 [24000, 24800) and R1 [40000, 40800) as API "
                "paths. Authorisation is re-checked on every audio request, a byte range is read from Garage, "
                "and the two sources play separately with 206 no-store responses.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Open a finding and listen to both sources", 290)
    X = heads(d, [("B", 86, "Browser", ": ClipPlayer"), ("A", 350, "API", ": ClipService"),
                  ("P", 600, "Database", ": PostgreSQL"), ("G", 805, "Object store", ": Garage")], 128, 1150)
    q = Seq(d, X, 176)
    q.m("B", "A", "GET /api/v1/attempts/D1/clip", "?analysisId=A2&findingId=B1", activate=True)
    q.m("A", "P", "sessions: token_sha256 → owner O", anchor="src")
    b = q.open("break", "[no session ∨ expired]", 40, 575)
    q.m("A", "B", "401 unauthenticated", kind="reply")
    q.close(b, 8)
    q.m("A", "P", "chain query (owner O): findings B1 → measurements M1",
        "→ evidence_windows → analyses A2 → attempt_audio → attempts D1",
        "deleted_at IS NULL ∧ no tombstone · reference branch R1 ready", anchor="src")
    q.m("P", "A", "D1 [24000, 24800) · R1 [40000, 40800) · transition_delay 220 ms", kind="reply",
        anchor="dst")
    a = q.open("alt", "[no row: other owner ∨ deleted ∨ missing]", 40, 575)
    q.m("A", "B", "404 not_found (same body)", kind="reply")
    q.alt(a, "[selected interval exceeds the duration]")
    q.m("A", "B", "422 invalid_range", kind="reply")
    q.alt(a, "[chain valid]")
    q.skip(2)
    r_top = q.y + 4
    d.rect(258, r_top, 300, 38, WHITE)
    d.frame(258, r_top, 300, 38, "ref", 52)
    d.text(430, r_top + 25, "U12b · Build the explanation", 15, anchor="middle", weight=700)
    q.skip(42)
    q.m("A", "B", "200 · attempt [24000, 24800)", "reference [40000, 40800) · aligned",
        "+220 ms · audioUrl API path · no-store", kind="reply")
    q.close(a, 8)
    q.stop("A", 0)
    q.m("B", "A", "GET …/clip/audio?analysisId=A2", "&findingId=B1&source=attempt", "Range: bytes=0-…",
        activate=True)
    q.m("A", "P", "re-check: session, owner O, deleted_at, tombstone", anchor="src")
    q.m("A", "G", "GET attempt-audio/{D1} · Range: bytes=a-b", "(ms → bytes, on the D1 clock [24000, 24800))",
        anchor="src")
    q.m("G", "A", "byte range", kind="reply")
    a = q.open("alt", "[Range not satisfiable]", 40, 575)
    q.m("A", "B", "416 invalid_byte_range", kind="reply")
    q.alt(a, "[valid]")
    q.m("A", "B", "206 Partial Content · audio/wav", "Content-Range · Cache-Control: no-store",
        kind="reply")
    q.close(a, 8)
    q.stop("A", 0)
    o = q.open("opt", "[reference accessible ∧ alignment valid]", 40, 860)
    q.m("B", "A", "GET …/clip/audio?analysisId=A2", "&findingId=B1&source=reference", "Range: bytes=0-…", activate=True)
    q.m("A", "P", "re-check: ri.state ready ∧ rs.deleted_at IS NULL", anchor="src")
    q.m("A", "G", "GET reference-audio/{R1} · on the R1 clock [40000, 40800)", anchor="src")
    q.m("A", "B", "206 Partial Content · no-store", kind="reply", deactivate=True)
    q.close(o, 8)
    q.skip(6)
    note(d, 40, q.y, ["+220 ms = (24220 − 23900) − (40000 − 39900). Each source plays on its own clock in a",
                      "separate player. The audio address is an API path; no signed store URL is issued."],
         fill=TEAL)
    d.write()


# ---------------------------------------------------------------------------
# U12b · Dış açıklama ve yerel yedek
# ---------------------------------------------------------------------------

def explanation_sequence():
    d = Diagram("12b", "Sequence", "External explanation and local fallback",
                "If the external service is enabled and the measurement is sufficient, ExplanationService builds "
                "a new payload from the allow-list with only the goal code, measure name, value and unit, and "
                "calls the Anthropic Messages API with structured output and a 4 s time limit. If the response "
                "is verified by type, sign, unit and value, it is used; otherwise LocalTemplate supplies the "
                "local factual sentence. If the service is disabled, the number of external requests is zero.", 1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Build the explanation", 164)
    X = heads(d, [("E", 150, "API", ": ExplanationService"), ("L", 320, "allow-list", ": AllowList"),
                  ("D", 490, "adapter", ": AnthropicAdapter"), ("X", 650, "external service", "Anthropic API"),
                  ("T", 800, "adapter", ": LocalTemplate")], 128, 1150)
    q = Seq(d, X, 190, gap=18)
    q.y += 30
    d.message(30, X["E"], q.y, None, kind="found")
    d.label(34, q.y - 25, "explain(M1,", S, anchor="start")
    d.label(34, q.y - 8, "interval)", S, anchor="start")
    q.start("E")
    a = q.open("alt", "[external service off ∨ circuit breaker open]", 40, 870)
    q.m("E", "T", "render(M1, interval)", anchor="src")
    q.m("T", "E", "local sentence · explanation.state = local · 0 external requests", kind="reply", anchor="dst")
    q.alt(a, "[measurement insufficient ∨ no basis]")
    q.m("E", "T", "renderGap(reason)", anchor="src")
    q.m("T", "E", "reason label only · state = insufficient", kind="reply", anchor="dst")
    q.alt(a, "[external service on ∧ measurement valid]")
    q.m("E", "L", "build(note_transition, M1)", anchor="src")
    q.m("L", "E", '{"goalCode": "note_transition",', '"transitionDelay": {"value": 220, "unit": "ms"}}',
        kind="reply", anchor="dst")
    q.m("E", "D", "explain(payload)", anchor="src")
    q.m("D", "X", "POST /v1/messages", "output_config.format = json_schema", "time limit 4 s",
        anchor="src")
    q.m("X", "D", "structured statement (JSON)", kind="reply", anchor="dst")
    q.m("D", "E", "statement · timeout · error", kind="reply", anchor="dst")
    q.s("E", "verify: measure type, sign, unit,", "value = M1 · direction consistent")
    a2 = q.open("alt", "[response received ∧ verified]", 60, 850)
    q.s("E", "state = verified_external · the product adds", "the interval text and clip link")
    q.alt(a2, "[verification failed ∨ > 4 s ∨ 5xx ∨ outage]")
    q.m("E", "T", "render(M1, interval)", anchor="src")
    q.m("T", "E", "local factual sentence · state = local", kind="reply", anchor="dst")
    q.close(a2, 10)
    q.close(a, 10)
    y_ret = q.y + 50
    d.message(X["E"] - 5, 30, y_ret, None, kind="reply")
    d.label(34, y_ret - 25, "Explanation", S, anchor="start")
    d.label(34, y_ret - 8, "{state, text}", S, anchor="start")
    q.y = y_ret
    q.stop("E", 8)
    q.skip(40)
    note(d, 40, q.y, ["AllowList excludes from the payload: audio, reference content, transcript, free text, file name,",
                      "time interval, person or recording ID, link. If the service is off, external requests = 0",
                      "(KAB-19). The external call never blocks the recording, playback or ready-measurement paths (KAB-20)."])
    d.write()


# ---------------------------------------------------------------------------
# U13 · İletişim
# ---------------------------------------------------------------------------

def _obj(d, x, y, w, name, fill=BLUE):
    d.rect(x, y, w, 42, fill)
    d.text(_num(x + w / 2), y + 27, name, 16, anchor="middle", weight=700, underline=True)


def communication():
    d = Diagram("13", "Communication", "Which objects does a clip request pass through?",
                "ClipPlayer requests the clip evidence and audio from ClipController. The controller first "
                "resolves the session with SessionGuard, loads the finding chain with OwnershipQuery and "
                "AttemptRepository under the owner and deletion conditions, re-checks authorisation on the "
                "audio request, and reads a byte range from Garage through ObjectStoreAdapter. A missing "
                "session gets 401; another owner, a deleted or a missing resource gets the same 404 body.", 700, width=1240)
    d.frame(18, 92, 1204, 524, "sd Open and play a clip", 196)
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
    d.lines(48, 396, ["1.1a [no session] : 401 unauthenticated",
                      "1.2a [other owner ∨ missing ∨ deleted] : 404 not_found",
                      "1.4 : 200 ClipEvidence",
                      "2.3 [valid Range] : 206 Partial Content · no-store",
                      "2.3a [Range not satisfiable] : 416"], size=S, step=STEP + 2)
    # C → S
    d.line([(624, 298), (624, 214)], arrow="dolu")
    d.text(638, 252, "1.1 : resolveSession(cookie)", S)
    d.text(638, 271, "→ ownerId", S, color=MUTED)
    # C → O
    d.line([(760, 338), (910, 338)], arrow="dolu")
    d.lines(728, 299, ["1.2 [session valid] : loadChain(B1, O)",
                       "2.1 : recheck(O, deletedAt, tombstone)"], size=S, step=STEP + 2)
    # O → R
    d.line([(1124, 298), (1124, 214)], arrow="dolu")
    d.lines(1100, 214, ["1.2.1 : findChain(B1, O)", "SQL JOIN findings → … → attempts",
                        "deleted_at IS NULL ∧ no tombstone"], size=S, step=STEP + 2, anchor="end")
    # C kendine
    d.line([(690, 372), (690, 400), (740, 400), (740, 384), (715, 384)], arrow="dolu")
    d.text(752, 404, "1.3 [owner ∧ ¬deleted] : buildClip()", S)
    # C → A
    d.line([(624, 430), (624, 510)], arrow="dolu")
    d.text(638, 466, "2.2 [authorised] : rangedGet(key, bytes)", S)
    d.text(638, 485, "key = attempt-audio/{D1}", S, color=MUTED)
    # A → G
    d.line([(760, 550), (910, 550)], arrow="dolu")
    d.text(728, 532, "2.2.1 : GetObject · Range: bytes=a-b", S)
    d.text(40, 643, "Numbers show nesting: 1.2.1 is inside 1.2; suffix a marks an alternative of the same step. "
                    "The audio address is an API path; no store location or signed URL reaches the client.", 15)
    d.text(40, 667, "Example: B1 → M1 → evidence window → A2 → D1. If another account opens the same link, 1.2a "
                    "is returned and the existence of D1 is not revealed.", 15)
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
    d = Diagram("14", "Interaction overview", "From recording to listening, A/B and summary",
                "The flow starts with the save interaction. If analysis is requested, the browser polls the state "
                "while the worker leases and publishes the job; if the state is ready and a finding exists, the "
                "finding is played from two sources and an optional explanation is opened, otherwise the "
                "selected interval is played. Next, two attempts can be compared A/B; with at least three "
                "attempts for the same goal and passage, the history summary opens; if deletion is confirmed, "
                "interaction U11c runs.",
                1180, width=900)
    d.frame(18, 92, 864, 1072, "sd Recording and review flow", 232)
    cx = 300
    d.initial(cx, 136)
    d.line([(cx, 144), (cx, 160)], arrow="ok")
    _ref(d, 110, 160, 380, 60, "U11 · Save the attempt", "POST /attempts → 201 D1 (repeat 200)")
    d.line([(cx, 220), (cx, 244)], arrow="ok")
    d.decision(cx, 257)
    d.line([(cx + 19, 257), (850, 257), (850, 590)], arrow="ok")
    _guard(d, 335, 249, "[listen only]")
    d.line([(cx, 270), (cx, 296)], arrow="ok")
    _guard(d, cx + 10, 288, "[analysis requested]")
    d.bar(90, 720, 299)
    d.line([(cx, 302), (cx, 320)], arrow="ok")
    _sd(d, 40, 320, 450, 180, "sd Request analysis and read state", "Browser", "API",
        [("POST /attempts/D1/analyses → 202 A2", False),
         ("GET /attempts/D1/analyses/A2 → 200 {state}", False)],
        loop=(1, 1, "[state ∈ {pending, processing}]"), inset=60)
    d.line([(640, 302), (640, 354)], arrow="ok")
    _ref(d, 520, 354, 290, 62, "U11b · Worker lease", "SKIP LOCKED · atomic publish")
    d.line([(640, 416), (640, 521)], arrow="ok")
    d.line([(cx, 500), (cx, 521)], arrow="ok")
    d.bar(90, 720, 524)
    d.line([(cx, 527), (cx, 547)], arrow="ok")
    d.decision(cx, 560)
    d.line([(cx + 19, 560), (700, 560), (700, 590)], arrow="ok")
    _guard(d, 330, 551, "[insufficient ∨ failed ∨ no finding]")
    d.line([(cx, 573), (cx, 598)], arrow="ok")
    _guard(d, cx + 10, 590, "[ready ∧ finding exists]")
    _ref(d, 110, 598, 380, 60, "U12 · Open a finding, listen to both sources", "GET /clip → 200 · /clip/audio → 206")
    _sd(d, 560, 590, 300, 150, "sd Listen to the selected interval", "Browser", "API",
        [("GET /clip?startMs&endMs → 200", False), ("/clip/audio?source=attempt → 206", False)],
        inset=40)
    d.line([(cx, 658), (cx, 678)], arrow="ok")
    d.decision(cx, 691)
    d.line([(cx, 704), (cx, 724)], arrow="ok")
    _guard(d, cx + 10, 718, "[explanation requested]")
    _ref(d, 110, 724, 380, 56, "U12b · External explanation")
    d.line([(cx - 19, 691), (64, 691), (64, 816), (cx - 19, 816)], arrow="ok")
    _guard(d, 72, 684, "[not requested]")
    d.line([(cx, 780), (cx, 803)], arrow="ok")
    d.line([(710, 740), (710, 816), (cx + 19, 816)], arrow="ok")
    d.decision(cx, 816)
    d.line([(cx, 829), (cx, 856)], arrow="ok")
    d.decision(cx, 869)
    d.line([(cx + 19, 869), (565, 869)], arrow="ok")
    _guard(d, 330, 861, "[two attempts selected]")
    _sd(d, 565, 832, 285, 116, "sd A/B listening", "Browser", "API",
        [("GET /comparisons?a[…]&b[…] → 200", False)], inset=40)
    d.line([(cx, 882), (cx, 967)], arrow="ok")
    _guard(d, cx + 10, 924, "[other choice]")
    d.decision(cx, 980)
    d.line([(cx + 19, 980), (565, 980)], arrow="ok")
    _guard(d, 326, 972, "[same goal ∧ passage ∧ ≥ 3 attempts]")
    _sd(d, 565, 958, 285, 116, "sd History summary", "Browser", "API",
        [("GET /history/summary?… → 200", False)], inset=40)
    d.line([(cx - 19, 980), (150, 980), (150, 1010)], arrow="ok")
    _guard(d, 274, 972, "[deletion confirmed]", anchor="end")
    _ref(d, 40, 1010, 230, 56, "U11c · Delete the attempt")
    d.line([(150, 1066), (150, 1124)], arrow="ok")
    d.final(150, 1136)
    d.line([(cx, 993), (cx, 1087)], arrow="ok")
    _guard(d, cx + 10, 1046, "[review ends]")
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
    d = Diagram("15", "Timing", "Live trace latency and playback accuracy",
                "In the upper frame, from the first sample of a single audio event to the trace point visible on "
                "screen, the input buffer, the 42.7 ms pitch window, computation, rAF and presentation add up "
                "to about 120 ms; the acceptance criterion is not this single example but p95 ≤ 300 ms over at "
                "least 100 events per profile. In the lower frame, the 24000 ms label on the D1 file clock "
                "opens at 24080 ms; the 80 ms deviation is within the 150 ms limit and is separate from the "
                "+220 ms note-transition difference.", 700, width=1240)
    T = lambda t: _num(400 + 2.65 * t)
    xe = T(300)
    d.frame(18, 90, 1204, 408, "sd Live trace · single event example", 260)
    rows = [
        ("Microphone", "audio input", ["audio event", "silent"], 140,
         [(360, "silent"), (T(0), "audio event")]),
        ("AudioWorklet", "128-frame quantum", ["buffering", "idle"], 198,
         [(360, "idle"), (T(0), "buffering"), (T(20), "idle")]),
        ("PitchWorker", "2048 samples · 48 kHz", ["computing", "window filling", "idle"], 256,
         [(360, "idle"), (T(20), "window filling"), (T(62.7), "computing"), (T(67.7), "idle")]),
        ("TraceRenderer", "draws with rAF", ["drawing", "awaiting frame"], 332,
         [(360, "awaiting frame"), (T(84.4), "drawing"), (T(88.4), "awaiting frame")]),
        ("Screen", "compositor", ["trace visible", "awaiting present", "old frame"], 390,
         [(360, "old frame"), (T(84.4), "awaiting present"), (T(117.4), "trace visible")]),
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
    d.line([(T(20), ly["AudioWorklet"]["idle"]), (T(20), ly["PitchWorker"]["window filling"] - 4)],
           arrow="ok", width=1.3)
    d.line([(T(67.7), ly["PitchWorker"]["idle"]), (T(67.7), ly["TraceRenderer"]["awaiting frame"] - 4)],
           arrow="ok", width=1.3)
    d.line([(T(88.4), ly["TraceRenderer"]["awaiting frame"]), (T(88.4), ly["Screen"]["awaiting present"] - 4)],
           arrow="ok", width=1.3)
    # süre kısıtları
    _hdur(d, T(0), T(20), 184, "{≈ 20 ms input buffer}")
    _hdur(d, T(20), T(62.7), 242, "{42.7 ms}", lx=T(20) - 8, anchor="end")
    _hdur(d, T(62.7), T(67.7), 242, "{< 5 ms computation}")
    _hdur(d, T(67.7), T(84.4), 314, "{≤ 16.7 ms rAF wait}")
    _hdur(d, T(84.4), T(117.4), 376, "{≈ 33 ms presentation}")
    d.label(1188, 314, "{p95 ≤ 300 ms · ≥ 100 events per profile}", S, anchor="end", color=BOUNDARY)
    d.label(1188, 332, "KAB-03 · NFR-01 · criterion is not this single example", S, anchor="end", color=BOUNDARY)
    # eksen
    d.line([(360, 448), (1205, 448)], arrow="ok")
    for t, lab in [(0, "0"), (20, "20"), (62.7, "62.7"), (84.4, "84.4"), (117.4, "117.4"), (200, "200"),
                   (300, "300 ms")]:
        d.line([(T(t), 444), (T(t), 452)], width=1.2)
        d.text(T(t), 468, lab, S, anchor="middle")
    _hdur(d, T(0), T(117.4), 486, "{≈ 120 ms · single event example: 20 + 42.7 + 5 + 16.7 + 33 ≈ 117}")

    # alt çerçeve: oynatma
    d.frame(18, 506, 1204, 190, "sd Playback · D1 file clock", 250)
    F = lambda t: _num(400 + 1.59 * (t - 23800))
    d.text(36, 568, "D1 label", 15, weight=700)
    d.text(36, 604, "ClipPlayer output", 15, weight=700)
    for yb, cut, left, right in [(550, F(24000), "before label", "label: 24000 ms"),
                                 (586, F(24080), "silent", "playing · first sample 24080 ms")]:
        h = 26
        d.polygon([(360, yb), (cut - 6, yb), (cut, yb + h / 2), (cut - 6, yb + h), (360, yb + h)], WHITE)
        d.polygon([(cut, yb + h / 2), (cut + 6, yb), (1195, yb), (1195, yb + h), (cut + 6, yb + h)], TEAL)
        d.text(370, yb + 18, left, S)
        d.text(cut + 14, yb + 18, right, S, weight=700)
    d.line([(F(24220), 544), (F(24220), 622)], dashed=True, color="#8494a8", width=1.1)
    d.label(1195, 540, "24220 ms: +220 ms note-transition difference · separate measurement, not a playback error", S,
            anchor="end")
    d.line([(360, 626), (1205, 626)], arrow="ok")
    for t, anc in ((23850, "middle"), (24000, "end"), (24080, "start"), (24150, "middle"), (24220, "middle")):
        d.line([(F(t), 622), (F(t), 630)], width=1.2)
        d.text(F(t) + (-3 if anc == "end" else 3 if anc == "start" else 0), 645, str(t), S, anchor=anc)
    _hdur(d, F(24000), F(24080), 664, "{|Δ| = 80 ms}", lx=F(24000) - 8, anchor="end")
    _hdur(d, F(23850), F(24150), 684, "{|Δ| ≤ 150 ms, ≥ 95% of events} · KAB-06 · NFR-02",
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
