# 📊 PriceIQ — E-Commerce Price Intelligence & Consumer Sentiment Analytics

A production-grade end-to-end data analytics pipeline for e-commerce competitive intelligence.

---

## 🏗 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA PIPELINE                               │
│                                                                     │
│  [Web Scraper]  →  [Data Cleaner]  →  [Sentiment Engine]  →  [EDA] │
│  Amazon/Flipkart   Pandas/NumPy       VADER + TextBlob      Plotly  │
│       ↓                ↓                    ↓                  ↓    │
│  [Raw CSVs]    [Clean CSVs]        [Scored Reviews]    [Analytics]  │
│       ↓                ↓                    ↓                  ↓    │
│                   [PostgreSQL Database]                             │
│                    products | reviews | price_history               │
│                              ↓                                      │
│                   [Streamlit Dashboard]                              │
│              KPIs · Charts · Filters · Insights                     │
└─────────────────────────────────────────────────────────────────────┘
         ↑ Automated via APScheduler (daily 02:00 IST)
```

---

## 📁 Project Structure

```
ecommerce_intelligence/
├── scraper/
│   ├── base_scraper.py       # Abstract scraper with retry + rotation
│   ├── amazon_scraper.py     # Amazon India scraper
│   └── data_generator.py     # Synthetic data for testing
│
├── data/
│   ├── cleaner.py            # Pandas cleaning pipeline
│   ├── raw/                  # Raw scraped CSVs
│   └── cleaned/              # Processed, analysis-ready CSVs
│
├── database/
│   ├── schema.sql            # PostgreSQL DDL (normalised tables)
│   └── db.py                 # SQLAlchemy ORM models + upsert logic
│
├── analysis/
│   ├── sentiment.py          # VADER + TextBlob + keyword extraction
│   └── eda.py                # EDA functions (pricing, ratings, trends)
│
├── dashboard/
│   └── app.py                # Streamlit interactive dashboard
│
├── automation/
│   └── scheduler.py          # APScheduler cron jobs
│
├── utils/
│   ├── config.py             # Environment config
│   ├── helpers.py            # Shared utility functions
│   └── logger.py             # Loguru logging setup
│
├── notebooks/                # Jupyter EDA notebooks
├── reports/                  # Generated business insights
├── logs/                     # Rotating log files
├── pipeline.py               # Master pipeline entry point
├── requirements.txt
└── .env.example
```

---

## ⚡ Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/your-repo/ecommerce_intelligence
cd ecommerce_intelligence
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 3. Set Up Database (optional — pipeline also runs with CSV output)

```bash
psql -U postgres -c "CREATE DATABASE ecommerce_intelligence;"
psql -U postgres -d ecommerce_intelligence -f database/schema.sql
```

### 4. Run the Pipeline

```bash
python pipeline.py
# Outputs: data/cleaned/*.csv + EDA results
```

### 5. Launch the Dashboard

```bash
streamlit run dashboard/app.py
# Opens http://localhost:8501
```

### 6. Start Automation

```bash
python automation/scheduler.py
# Daily pipeline at 02:00 IST, price check every 6 hours
```

---

## 📊 Dashboard Features

| Tab | Features |
|-----|---------|
| **Price Analysis** | Box plots by category, discount distribution, price-rating scatter, top discounted brands |
| **Ratings & Reviews** | Rating histogram, category comparison, best-value products table |
| **Sentiment** | Pie chart, score distribution, sentiment by category, complaint keywords |
| **Brand Intelligence** | Market share, price-vs-rating scatter, brand comparison table |
| **Price History** | Category time series, product price drill-down with discount overlay |
| **Product Explorer** | Searchable/sortable full product catalogue |

**Sidebar filters**: Brand · Category · Price range · Min rating · Sentiment

---

## 🔧 Key Modules

### Web Scraper (`scraper/amazon_scraper.py`)
- Rotates User-Agent headers from a pool
- Exponential backoff with 3 retries (Tenacity)
- Handles pagination, dynamic fields, missing data
- Extracts: name, brand, price, rating, reviews, specs, images

### Data Cleaner (`data/cleaner.py`)
- Null handling, deduplication, type conversion
- Price normalisation (strips ₹/commas/K/M suffixes)
- Brand alias resolution (Mi → Xiaomi, etc.)
- Review text sanitisation (HTML stripping, unicode cleanup)

### Sentiment Engine (`analysis/sentiment.py`)
- **VADER**: compound scores → positive/neutral/negative labels
- **TextBlob**: subjectivity scores
- **NLTK**: POS-tagged keyword extraction (nouns + adjectives)
- Per-product sentiment aggregation

### EDA Module (`analysis/eda.py`)
- Brand-wise pricing trends
- Category discount distributions
- Rating vs. price correlation (Pearson)
- Value-score ranking (rating × log reviews)
- Weekly category price trends

---

## 🗃 Database Schema

```sql
categories   (id, name, slug)
brands       (id, name, slug)
products     (id PK, name, brand_id FK, category_id FK, current_price,
              original_price, discount_pct, rating, review_count,
              specifications JSONB, product_url, platform, ...)
price_history(id, product_id FK, current_price, original_price,
              discount_pct, scraped_at)
reviews      (id, product_id FK, reviewer_name, review_text,
              review_rating, sentiment_label, sentiment_score,
              subjectivity, keywords[], ...)
scrape_jobs  (id, platform, status, pages_scraped, products_found, ...)
```

---

## 📈 Business Insights Generated

1. **Price Intelligence**: Which brands offer the best discounts? How does price correlate with ratings?
2. **Competitive Positioning**: Category-level average price benchmarks per brand
3. **Customer Satisfaction**: Sentiment breakdown → CSAT scores per product/brand
4. **Complaint Analysis**: Top keywords in negative reviews → product improvement signals
5. **Price Fluctuation**: Weekly price trends reveal promotional patterns
6. **Value Identification**: Best-value products (high rating + many reviews)

---

## ⚙ Production Considerations

- **Anti-scraping**: Rotate proxies, randomise delays, use Playwright for JS-heavy pages
- **Rate limiting**: Respect `robots.txt`; set `SCRAPE_DELAY_MIN=3`
- **Scaling**: Move to Scrapy + Kafka for high-volume pipelines
- **Monitoring**: Loguru error logs + APScheduler job status in `scrape_jobs` table
- **Airflow**: Replace APScheduler with Apache Airflow for complex DAG orchestration

---

## 📄 License

MIT — for educational and research use. Respect platform Terms of Service when scraping.
