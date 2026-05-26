-- =============================================================================
-- E-Commerce Price Intelligence — PostgreSQL Schema
-- =============================================================================

-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pg_trgm;   -- fast text search on product names

-- ── Lookup Tables ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS categories (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(120) NOT NULL UNIQUE,
    slug        VARCHAR(120) NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS brands (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(120) NOT NULL UNIQUE,
    slug        VARCHAR(120) NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ── Core Product Table ────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS products (
    id                  VARCHAR(12)  PRIMARY KEY,          -- MD5 hash of URL
    name                TEXT         NOT NULL,
    brand_id            INT          REFERENCES brands(id),
    category_id         INT          REFERENCES categories(id),
    current_price       NUMERIC(12,2),
    original_price      NUMERIC(12,2),
    discount_pct        NUMERIC(5,2),
    rating              NUMERIC(3,2),
    review_count        INT,
    specifications      JSONB,
    product_url         TEXT         NOT NULL,
    image_url           TEXT,
    platform            VARCHAR(40)  NOT NULL DEFAULT 'amazon_in',
    is_available        BOOLEAN      NOT NULL DEFAULT TRUE,
    first_seen_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    last_scraped_at     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_products_brand     ON products(brand_id);
CREATE INDEX IF NOT EXISTS idx_products_category  ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_rating    ON products(rating);
CREATE INDEX IF NOT EXISTS idx_products_price     ON products(current_price);
CREATE INDEX IF NOT EXISTS idx_products_name_trgm ON products USING gin(name gin_trgm_ops);

-- ── Price History Table (append-only time series) ─────────────────────────────

CREATE TABLE IF NOT EXISTS price_history (
    id              BIGSERIAL    PRIMARY KEY,
    product_id      VARCHAR(12)  NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    current_price   NUMERIC(12,2),
    original_price  NUMERIC(12,2),
    discount_pct    NUMERIC(5,2),
    scraped_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_price_history_product  ON price_history(product_id);
CREATE INDEX IF NOT EXISTS idx_price_history_time     ON price_history(scraped_at DESC);

-- ── Reviews Table ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS reviews (
    id                  BIGSERIAL    PRIMARY KEY,
    product_id          VARCHAR(12)  NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    reviewer_name       VARCHAR(200),
    review_title        TEXT,
    review_text         TEXT,
    review_rating       NUMERIC(3,2),
    review_date         DATE,
    verified_purchase   BOOLEAN      DEFAULT FALSE,
    helpful_votes       INT          DEFAULT 0,
    -- Sentiment fields populated by analysis pipeline
    sentiment_label     VARCHAR(20),                   -- positive / negative / neutral
    sentiment_score     NUMERIC(6,4),                  -- compound VADER score
    subjectivity        NUMERIC(5,4),                  -- TextBlob
    keywords            TEXT[],
    scraped_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    analysed_at         TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_reviews_product    ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_reviews_sentiment  ON reviews(sentiment_label);
CREATE INDEX IF NOT EXISTS idx_reviews_date       ON reviews(review_date DESC);

-- ── Scrape Job Log ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS scrape_jobs (
    id              BIGSERIAL   PRIMARY KEY,
    platform        VARCHAR(40),
    category        VARCHAR(120),
    keyword         VARCHAR(200),
    pages_scraped   INT         DEFAULT 0,
    products_found  INT         DEFAULT 0,
    reviews_found   INT         DEFAULT 0,
    status          VARCHAR(20) DEFAULT 'running',   -- running / success / failed
    error_message   TEXT,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at     TIMESTAMPTZ
);

-- ── Auto-update updated_at trigger ───────────────────────────────────────────

CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_products_updated_at ON products;
CREATE TRIGGER trg_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ── Seed Lookup Data ──────────────────────────────────────────────────────────

INSERT INTO categories (name, slug) VALUES
    ('Smartphones',       'smartphones'),
    ('Laptops',           'laptops'),
    ('Tablets',           'tablets'),
    ('Headphones',        'headphones'),
    ('Smart TVs',         'smart-tvs'),
    ('Cameras',           'cameras'),
    ('Smartwatches',      'smartwatches'),
    ('Refrigerators',     'refrigerators'),
    ('Washing Machines',  'washing-machines'),
    ('Air Conditioners',  'air-conditioners')
ON CONFLICT (slug) DO NOTHING;

INSERT INTO brands (name, slug) VALUES
    ('Apple',       'apple'),
    ('Samsung',     'samsung'),
    ('OnePlus',     'oneplus'),
    ('Xiaomi',      'xiaomi'),
    ('ASUS',        'asus'),
    ('Dell',        'dell'),
    ('HP',          'hp'),
    ('Lenovo',      'lenovo'),
    ('Sony',        'sony'),
    ('LG',          'lg'),
    ('Bosch',       'bosch'),
    ('Whirlpool',   'whirlpool'),
    ('Realme',      'realme'),
    ('Vivo',        'vivo'),
    ('OPPO',        'oppo')
ON CONFLICT (slug) DO NOTHING;
