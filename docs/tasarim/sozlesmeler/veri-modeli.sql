-- VocalScope · Aşama 3 · PostgreSQL fiziksel veri modeli
-- Erişim, kilit sırası ve yazma koşulları için veri-sozlugu.md dosyasına bakın.
-- Söz dizimi PostgreSQL 15 ve üstüyle uyumludur, hedef çalışma sürümü PostgreSQL 18'dir.
-- Kimlikleri uygulama üretir. PostgreSQL 18'in uuidv7() işlevi ileride varsayılan değer olarak
-- kullanılabilir. Bu şema ona bağlı değildir.

BEGIN;

CREATE TYPE work_state AS ENUM ('pending', 'processing', 'ready', 'insufficient', 'failed');
CREATE TYPE gap_reason AS ENUM ('silent', 'instrumental', 'vocal_uncertain', 'unaligned');
CREATE TYPE metric_code AS ENUM ('pitch_hz', 'pitch_deviation', 'transition_delay', 'pause_duration', 'speech_rate');
CREATE TYPE reference_kind AS ENUM ('catalog', 'uploaded');
CREATE TYPE explanation_goal AS ENUM ('note_transition', 'pitch_accuracy', 'relative_pitch', 'pause_duration', 'speech_rate');
CREATE TYPE deletion_kind AS ENUM ('attempt', 'reference');
CREATE TYPE summary_direction AS ENUM ('toward', 'stable', 'away', 'mixed');
CREATE TYPE request_operation AS ENUM ('save_attempt', 'upload_reference', 'start_analysis');

-- E-posta kırpılmış ve küçük harfe çevrilmiş biçimde saklanır, benzersizlik bu biçimde denetlenir.
-- v1'de hesap silme durumu yoktur, bu yüzden benzersizlik koşulsuzdur.
-- Parola yalnız Argon2id PHC dizisi olarak saklanır. Parametreler dizinin içinde taşınır.
CREATE TABLE accounts (
    id uuid PRIMARY KEY,
    email text NOT NULL UNIQUE
        CHECK (email = lower(btrim(email))
            AND length(email) BETWEEN 3 AND 254
            AND position('@' in email) > 1),
    password_hash text NOT NULL CHECK (starts_with(password_hash, '$argon2id$')),
    password_changed_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (password_changed_at >= created_at)
);

-- Çerez yalnız rastgele belirteci taşır, tabloda belirtecin SHA-256 özeti durur.
-- expires_at mutlak sınırdır (en çok 30 gün). Boşta kalma sınırı last_seen_at + 7 gündür.
CREATE TABLE sessions (
    token_sha256 bytea PRIMARY KEY CHECK (octet_length(token_sha256) = 32),
    owner_id uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    created_at timestamptz NOT NULL DEFAULT now(),
    last_seen_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    CHECK (expires_at > created_at AND expires_at <= created_at + interval '720 hours'),
    CHECK (last_seen_at >= created_at),
    CHECK (revoked_at IS NULL OR revoked_at >= created_at)
);

CREATE TABLE goals (
    code explanation_goal PRIMARY KEY,
    label_tr text NOT NULL CHECK (length(label_tr) > 0)
);

INSERT INTO goals (code, label_tr) VALUES
    ('note_transition', 'Nota geçişi'),
    ('pitch_accuracy', 'Hedefe göre perde'),
    ('relative_pitch', 'Perde hareketi'),
    ('pause_duration', 'Durak süresi'),
    ('speech_rate', 'Konuşma hızı');

CREATE TABLE reference_sources (
    id uuid PRIMARY KEY,
    kind reference_kind NOT NULL,
    owner_id uuid REFERENCES accounts(id),
    display_label text NOT NULL CHECK (length(display_label) BETWEEN 1 AND 160),
    created_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz,
    CHECK ((kind = 'uploaded') = (owner_id IS NOT NULL)),
    CHECK (kind = 'uploaded' OR deleted_at IS NULL)
);

CREATE TABLE reference_versions (
    id uuid PRIMARY KEY,
    reference_id uuid NOT NULL REFERENCES reference_sources(id) ON DELETE CASCADE,
    version integer NOT NULL CHECK (version > 0),
    state work_state NOT NULL DEFAULT 'pending',
    object_key text NOT NULL UNIQUE,
    media_type text NOT NULL CHECK (media_type IN ('audio/wav', 'audio/mpeg')),
    duration_ms integer CHECK (duration_ms > 0),
    method_version text NOT NULL,
    error_code text,
    queued_at timestamptz NOT NULL DEFAULT now(),
    lease_token uuid,
    lease_until timestamptz,
    finished_at timestamptz,
    UNIQUE (reference_id, version),
    UNIQUE (id, duration_ms),
    CHECK (state NOT IN ('ready', 'insufficient') OR duration_ms IS NOT NULL),
    CHECK ((state = 'failed') = (error_code IS NOT NULL)),
    CHECK ((state IN ('ready', 'insufficient', 'failed')) = (finished_at IS NOT NULL)),
    CHECK ((state = 'processing') = (lease_token IS NOT NULL)),
    CHECK ((lease_token IS NULL) = (lease_until IS NULL))
);

CREATE TABLE reference_track_segments (
    reference_version_id uuid NOT NULL,
    duration_ms integer NOT NULL,
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    reason gap_reason,
    frames jsonb,
    PRIMARY KEY (reference_version_id, start_ms),
    FOREIGN KEY (reference_version_id, duration_ms)
        REFERENCES reference_versions(id, duration_ms) ON DELETE CASCADE,
    CHECK (start_ms >= 0 AND end_ms > start_ms AND end_ms <= duration_ms),
    CHECK (reason IS DISTINCT FROM 'unaligned'),
    CHECK ((reason IS NULL) = (frames IS NOT NULL)),
    CHECK (frames IS NULL OR (jsonb_typeof(frames) = 'array' AND frames <> '[]'::jsonb))
);

CREATE TABLE attempts (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL REFERENCES accounts(id),
    goal_code explanation_goal REFERENCES goals(code),
    selected_reference_version_id uuid REFERENCES reference_versions(id) ON DELETE SET NULL,
    saved_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz,
    UNIQUE (id, owner_id)
);

CREATE TABLE attempt_audio (
    attempt_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    object_key text NOT NULL UNIQUE,
    media_type text NOT NULL CHECK (media_type = 'audio/wav'),
    sha256 bytea NOT NULL CHECK (octet_length(sha256) = 32),
    duration_ms integer NOT NULL CHECK (duration_ms > 0),
    FOREIGN KEY (attempt_id, owner_id) REFERENCES attempts(id, owner_id) ON DELETE CASCADE,
    UNIQUE (attempt_id, owner_id),
    UNIQUE (attempt_id, owner_id, duration_ms)
);

ALTER TABLE attempts ADD CONSTRAINT attempt_has_original
    FOREIGN KEY (id, owner_id) REFERENCES attempt_audio(attempt_id, owner_id) DEFERRABLE INITIALLY DEFERRED;

CREATE TABLE analyses (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    goal_code explanation_goal REFERENCES goals(code),
    passage_code text CHECK (length(passage_code) BETWEEN 1 AND 64),
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    attempt_duration_ms integer NOT NULL,
    semitones integer NOT NULL DEFAULT 0,
    method_version text NOT NULL,
    state work_state NOT NULL DEFAULT 'pending',
    queued_at timestamptz NOT NULL DEFAULT now(),
    lease_token uuid,
    lease_until timestamptz,
    finished_at timestamptz,
    error_code text,
    FOREIGN KEY (attempt_id, owner_id, attempt_duration_ms)
        REFERENCES attempt_audio(attempt_id, owner_id, duration_ms) ON DELETE CASCADE,
    UNIQUE (attempt_id, version),
    UNIQUE (id, owner_id, attempt_id, start_ms, end_ms),
    UNIQUE (id, owner_id, attempt_id, attempt_duration_ms),
    CHECK (start_ms >= 0 AND end_ms > start_ms AND end_ms <= attempt_duration_ms),
    CHECK ((state = 'failed') = (error_code IS NOT NULL)),
    CHECK ((state IN ('ready', 'insufficient', 'failed')) = (finished_at IS NOT NULL)),
    CHECK ((state = 'processing') = (lease_token IS NOT NULL)),
    CHECK ((lease_token IS NULL) = (lease_until IS NULL))
);

CREATE TABLE analysis_reference_inputs (
    analysis_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    attempt_duration_ms integer NOT NULL,
    reference_version_id uuid NOT NULL,
    reference_duration_ms integer NOT NULL,
    attempt_anchor_ms integer NOT NULL,
    reference_anchor_ms integer NOT NULL,
    state work_state NOT NULL DEFAULT 'pending',
    lease_token uuid,
    lease_until timestamptz,
    finished_at timestamptz,
    error_code text,
    FOREIGN KEY (analysis_id, owner_id, attempt_id, attempt_duration_ms)
        REFERENCES analyses(id, owner_id, attempt_id, attempt_duration_ms) ON DELETE CASCADE,
    FOREIGN KEY (reference_version_id, reference_duration_ms)
        REFERENCES reference_versions(id, duration_ms) ON DELETE CASCADE,
    UNIQUE (analysis_id, owner_id, attempt_id, reference_version_id, reference_duration_ms),
    CHECK (attempt_anchor_ms >= 0 AND attempt_anchor_ms < attempt_duration_ms),
    CHECK (reference_anchor_ms >= 0 AND reference_anchor_ms < reference_duration_ms),
    CHECK ((state = 'failed') = (error_code IS NOT NULL)),
    CHECK ((state IN ('ready', 'insufficient', 'failed')) = (finished_at IS NOT NULL)),
    CHECK ((state = 'processing') = (lease_token IS NOT NULL)),
    CHECK ((lease_token IS NULL) = (lease_until IS NULL))
);

CREATE TABLE analysis_track_segments (
    analysis_id uuid NOT NULL,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    analysis_start_ms integer NOT NULL,
    analysis_end_ms integer NOT NULL,
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    reason gap_reason,
    frames jsonb,
    PRIMARY KEY (analysis_id, start_ms),
    FOREIGN KEY (analysis_id, owner_id, attempt_id, analysis_start_ms, analysis_end_ms)
        REFERENCES analyses(id, owner_id, attempt_id, start_ms, end_ms) ON DELETE CASCADE,
    CHECK (start_ms >= analysis_start_ms AND end_ms > start_ms AND end_ms <= analysis_end_ms),
    CHECK (reason IS DISTINCT FROM 'unaligned'),
    CHECK ((reason IS NULL) = (frames IS NOT NULL)),
    CHECK (frames IS NULL OR (jsonb_typeof(frames) = 'array' AND frames <> '[]'::jsonb))
);

CREATE TABLE evidence_windows (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    analysis_id uuid NOT NULL,
    analysis_start_ms integer NOT NULL,
    analysis_end_ms integer NOT NULL,
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    reference_version_id uuid,
    reference_duration_ms integer,
    reference_start_ms integer,
    reference_end_ms integer,
    FOREIGN KEY (analysis_id, owner_id, attempt_id, analysis_start_ms, analysis_end_ms)
        REFERENCES analyses(id, owner_id, attempt_id, start_ms, end_ms) ON DELETE CASCADE,
    FOREIGN KEY (analysis_id, owner_id, attempt_id, reference_version_id, reference_duration_ms)
        REFERENCES analysis_reference_inputs(analysis_id, owner_id, attempt_id, reference_version_id, reference_duration_ms)
        ON DELETE CASCADE,
    UNIQUE (id, owner_id, attempt_id, analysis_id),
    CHECK (start_ms >= analysis_start_ms AND end_ms > start_ms AND end_ms <= analysis_end_ms),
    CHECK (num_nonnulls(reference_version_id, reference_duration_ms, reference_start_ms, reference_end_ms) IN (0, 4)),
    CHECK (reference_start_ms >= 0 AND reference_end_ms > reference_start_ms AND reference_end_ms <= reference_duration_ms)
);

CREATE TABLE measurements (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    analysis_id uuid NOT NULL,
    window_id uuid NOT NULL,
    code metric_code NOT NULL,
    value numeric NOT NULL CHECK (value > '-Infinity'::numeric AND value < 'Infinity'::numeric),
    unit text NOT NULL,
    uncertainty_p95 numeric CHECK (uncertainty_p95 >= 0 AND uncertainty_p95 < 'Infinity'::numeric),
    FOREIGN KEY (window_id, owner_id, attempt_id, analysis_id)
        REFERENCES evidence_windows(id, owner_id, attempt_id, analysis_id) ON DELETE CASCADE,
    UNIQUE (id, owner_id, attempt_id, analysis_id, window_id),
    UNIQUE (window_id, code),
    CHECK ((code = 'pitch_hz' AND unit = 'Hz' AND value > 0)
        OR (code = 'pitch_deviation' AND unit = 'cent')
        OR (code = 'transition_delay' AND unit = 'ms')
        OR (code = 'pause_duration' AND unit = 'ms' AND value > 0)
        OR (code = 'speech_rate' AND unit = 'syllables/s' AND value >= 0))
);

CREATE TABLE findings (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    analysis_id uuid NOT NULL,
    window_id uuid NOT NULL,
    measurement_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (measurement_id, owner_id, attempt_id, analysis_id, window_id)
        REFERENCES measurements(id, owner_id, attempt_id, analysis_id, window_id) ON DELETE CASCADE,
    UNIQUE (id, owner_id, attempt_id),
    UNIQUE (measurement_id)
);

CREATE TABLE history_summaries (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL REFERENCES accounts(id),
    goal_code explanation_goal NOT NULL REFERENCES goals(code),
    passage_code text NOT NULL CHECK (length(passage_code) BETWEEN 1 AND 64),
    reference_version_id uuid REFERENCES reference_versions(id) ON DELETE CASCADE,
    semitones integer NOT NULL,
    metric metric_code NOT NULL,
    method_version text NOT NULL,
    uncertainty_profile_version text NOT NULL,
    direction summary_direction NOT NULL,
    calculated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (id, owner_id),
    UNIQUE NULLS NOT DISTINCT (owner_id, goal_code, passage_code, reference_version_id,
        semitones, metric, method_version, uncertainty_profile_version)
);

CREATE TABLE summary_evidence (
    summary_id uuid NOT NULL,
    owner_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    finding_id uuid NOT NULL,
    target_distance numeric NOT NULL CHECK (target_distance >= 0 AND target_distance < 'Infinity'::numeric),
    PRIMARY KEY (summary_id, attempt_id),
    FOREIGN KEY (summary_id, owner_id) REFERENCES history_summaries(id, owner_id) ON DELETE CASCADE,
    FOREIGN KEY (finding_id, owner_id, attempt_id) REFERENCES findings(id, owner_id, attempt_id) ON DELETE CASCADE
);

CREATE TABLE idempotency_records (
    owner_id uuid NOT NULL REFERENCES accounts(id),
    operation request_operation NOT NULL,
    scope_id uuid NOT NULL,
    key uuid NOT NULL,
    request_sha256 bytea CHECK (octet_length(request_sha256) = 32),
    result_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    retired_at timestamptz,
    PRIMARY KEY (owner_id, operation, scope_id, key),
    CHECK (operation = 'start_analysis' OR scope_id = owner_id),
    CHECK ((retired_at IS NULL) = (request_sha256 IS NOT NULL))
);

CREATE TABLE deletion_tombstones (
    resource_kind deletion_kind NOT NULL,
    resource_id uuid NOT NULL,
    owner_id uuid NOT NULL REFERENCES accounts(id),
    requested_at timestamptz NOT NULL,
    active_due_at timestamptz NOT NULL,
    backup_due_at timestamptz NOT NULL,
    active_erased_at timestamptz,
    backup_erased_at timestamptz,
    PRIMARY KEY (resource_kind, resource_id),
    CHECK (active_due_at > requested_at AND active_due_at <= requested_at + interval '24 hours'),
    CHECK (backup_due_at > active_due_at AND backup_due_at <= requested_at + interval '720 hours'),
    CHECK (active_erased_at IS NULL OR active_erased_at >= requested_at),
    CHECK (backup_erased_at IS NULL OR backup_erased_at >= requested_at)
);

CREATE INDEX sessions_expiry ON sessions (expires_at);
CREATE INDEX sessions_owner_active ON sessions (owner_id) WHERE revoked_at IS NULL;
CREATE INDEX attempts_owner_history ON attempts (owner_id, saved_at DESC, id DESC) WHERE deleted_at IS NULL;
CREATE INDEX attempts_selected_reference ON attempts (selected_reference_version_id) WHERE selected_reference_version_id IS NOT NULL;
CREATE INDEX reference_sources_owner_catalog ON reference_sources (owner_id, created_at DESC, id DESC) WHERE deleted_at IS NULL;
CREATE INDEX reference_versions_queue ON reference_versions (state, lease_until, queued_at) WHERE state IN ('pending', 'processing');
CREATE INDEX analyses_queue ON analyses (state, lease_until, queued_at) WHERE state IN ('pending', 'processing');
CREATE INDEX analysis_references_source ON analysis_reference_inputs (reference_version_id);
CREATE INDEX analysis_references_queue ON analysis_reference_inputs (state, lease_until, analysis_id) WHERE state IN ('pending', 'processing');
CREATE INDEX evidence_windows_analysis_range ON evidence_windows (analysis_id, start_ms, end_ms);
CREATE INDEX findings_analysis ON findings (analysis_id, id);
CREATE INDEX summary_evidence_attempt ON summary_evidence (attempt_id, summary_id);
CREATE INDEX summaries_reference ON history_summaries (reference_version_id) WHERE reference_version_id IS NOT NULL;
CREATE INDEX tombstones_active_due ON deletion_tombstones (active_due_at) WHERE active_erased_at IS NULL;
CREATE INDEX tombstones_backup_due ON deletion_tombstones (backup_due_at) WHERE backup_erased_at IS NULL;

COMMIT;
