-- UMU Mektebi — to'liq sxema (yangi baza uchun).
-- MAVJUD bazani yangilash uchun faylning pastidagi MIGRATSIYA bo'limini ishlating.

CREATE TABLE users (
    id              BIGSERIAL PRIMARY KEY,
    first_name      VARCHAR(60) NOT NULL,
    last_name       VARCHAR(60) NOT NULL,
    phone           VARCHAR(13) UNIQUE,
    login_hash      CHAR(64) UNIQUE,          -- faqat admin: maxfiy loginning HMAC xeshi
    password_hash   TEXT NOT NULL,            -- Argon2id
    role            VARCHAR(10) NOT NULL DEFAULT 'student' CHECK (role IN ('student','teacher','admin')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    failed_attempts INT NOT NULL DEFAULT 0,
    locked_until    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login_at   TIMESTAMPTZ,
    CONSTRAINT chk_identity CHECK (
        (role = 'admin' AND login_hash IS NOT NULL) OR (role <> 'admin' AND phone IS NOT NULL))
);

-- Admin sessiyalari: oxirgi faollik vaqti serverda saqlanadi (60 soniyalik avto-chiqish uchun)
CREATE TABLE admin_sessions (
    jti          UUID PRIMARY KEY,
    user_id      BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_admin_sessions_user ON admin_sessions(user_id);

-- Lug'at bo'limlari (modullar). source/code: PDF'dan yuklanganlarni qayta yangilash uchun
CREATE TABLE vocab_categories (
    id         SERIAL PRIMARY KEY,
    name       JSONB NOT NULL,                -- {"uz":"..","qq":"..","ru":"..","en":".."}
    sort_order INT NOT NULL DEFAULT 0,
    source     TEXT,
    code       TEXT,
    module     INT,
    CONSTRAINT uq_cat_source_code UNIQUE (source, code)
);

CREATE TABLE vocab_words (
    id          SERIAL PRIMARY KEY,
    category_id INT NOT NULL REFERENCES vocab_categories(id) ON DELETE CASCADE,
    en TEXT NOT NULL, uz TEXT NOT NULL, ru TEXT NOT NULL, qq TEXT,
    sort_order  INT NOT NULL DEFAULT 0,
    source      TEXT,
    src_no      INT,                          -- PDF dagi tartib raqami
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_word_source_no UNIQUE (source, src_no)
);
CREATE INDEX idx_words_cat ON vocab_words(category_id);

CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    title JSONB NOT NULL, description JSONB NOT NULL DEFAULT '{}',
    badge JSONB, level JSONB, duration JSONB,
    sort_order INT NOT NULL DEFAULT 0, is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE branches (
    id SERIAL PRIMARY KEY,
    tag JSONB, name TEXT NOT NULL, address TEXT NOT NULL, phone TEXT,
    hours TEXT NOT NULL DEFAULT '09:00 – 22:00',
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INT NOT NULL DEFAULT 0, is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE grammar_topics (
    id SERIAL PRIMARY KEY,
    title JSONB NOT NULL, level TEXT, formula TEXT,
    explanation JSONB NOT NULL DEFAULT '{}',
    examples JSONB NOT NULL DEFAULT '[]',
    quiz JSONB NOT NULL DEFAULT '[]',
    sort_order INT NOT NULL DEFAULT 0, is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE user_progress (
    id         BIGSERIAL PRIMARY KEY,
    user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind       VARCHAR(10) NOT NULL CHECK (kind IN ('word','grammar','game')),
    ref_id     BIGINT NOT NULL DEFAULT 0,
    status     VARCHAR(10) NOT NULL DEFAULT 'learning' CHECK (status IN ('learning','mastered','missed')),
    score      INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, kind, ref_id)
);
CREATE INDEX idx_progress_user ON user_progress(user_id, kind);

CREATE TABLE site_content (
    key   TEXT NOT NULL,
    lang  VARCHAR(2) NOT NULL CHECK (lang IN ('uz','qq','ru','en')),
    value TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (key, lang)
);

/* =====================  MIGRATSIYA (bazangiz allaqachon bor bo'lsa, FAQAT BIR MARTA)  =====================
CREATE TABLE admin_sessions (
    jti UUID PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(), last_seen_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE INDEX idx_admin_sessions_user ON admin_sessions(user_id);

ALTER TABLE vocab_categories ADD COLUMN source TEXT, ADD COLUMN code TEXT, ADD COLUMN module INT;
ALTER TABLE vocab_categories ADD CONSTRAINT uq_cat_source_code UNIQUE (source, code);
ALTER TABLE vocab_words ADD COLUMN source TEXT, ADD COLUMN src_no INT;
ALTER TABLE vocab_words ADD CONSTRAINT uq_word_source_no UNIQUE (source, src_no);
CREATE INDEX idx_words_cat ON vocab_words(category_id);
CREATE INDEX idx_progress_user ON user_progress(user_id, kind);

ALTER TABLE courses
  ALTER COLUMN badge    TYPE JSONB USING CASE WHEN badge    IS NULL THEN NULL ELSE jsonb_build_object('uz', badge)    END,
  ALTER COLUMN level    TYPE JSONB USING CASE WHEN level    IS NULL THEN NULL ELSE jsonb_build_object('uz', level)    END,
  ALTER COLUMN duration TYPE JSONB USING CASE WHEN duration IS NULL THEN NULL ELSE jsonb_build_object('uz', duration) END;
ALTER TABLE branches
  ALTER COLUMN tag TYPE JSONB USING CASE WHEN tag IS NULL THEN NULL ELSE jsonb_build_object('uz', tag) END;
=========================================================================================================== */
