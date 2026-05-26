#!/usr/bin/env python3
"""reports/generate_architecture.py — Generate data flow architecture diagram as SVG."""

SVG = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="1100" height="720" viewBox="0 0 1100 720" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, system-ui, sans-serif">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748B"/>
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#3B82F6"/>
    </marker>
    <marker id="arrow-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#10B981"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#00000033"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="1100" height="720" fill="#0F172A"/>

  <!-- Title -->
  <text x="550" y="38" text-anchor="middle" font-size="20" font-weight="700" fill="#F1F5F9">PriceIQ — Data Flow Architecture</text>
  <text x="550" y="58" text-anchor="middle" font-size="12" fill="#64748B">E-Commerce Price Intelligence &amp; Consumer Sentiment Analytics Pipeline</text>

  <!-- ════ LAYER 1: Data Sources ════ -->
  <text x="42" y="105" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">DATA SOURCES</text>

  <!-- Amazon box -->
  <rect x="30" y="115" width="140" height="70" rx="10" fill="#1E293B" stroke="#FF9900" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="100" y="141" text-anchor="middle" font-size="13" font-weight="600" fill="#FF9900">Amazon India</text>
  <text x="100" y="158" text-anchor="middle" font-size="10" fill="#94A3B8">amazon.in</text>
  <text x="100" y="174" text-anchor="middle" font-size="10" fill="#64748B">Products · Reviews</text>

  <!-- Flipkart box -->
  <rect x="195" y="115" width="140" height="70" rx="10" fill="#1E293B" stroke="#2874F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="265" y="141" text-anchor="middle" font-size="13" font-weight="600" fill="#2874F0">Flipkart</text>
  <text x="265" y="158" text-anchor="middle" font-size="10" fill="#94A3B8">flipkart.com</text>
  <text x="265" y="174" text-anchor="middle" font-size="10" fill="#64748B">Products · Reviews</text>

  <!-- Croma box -->
  <rect x="360" y="115" width="140" height="70" rx="10" fill="#1E293B" stroke="#E91E63" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="430" y="141" text-anchor="middle" font-size="13" font-weight="600" fill="#E91E63">Croma</text>
  <text x="430" y="158" text-anchor="middle" font-size="10" fill="#94A3B8">croma.com</text>
  <text x="430" y="174" text-anchor="middle" font-size="10" fill="#64748B">Products · Pricing</text>

  <!-- ════ LAYER 2: Scraper ════ -->
  <text x="42" y="230" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">SCRAPING LAYER</text>

  <!-- Scraper box -->
  <rect x="30" y="240" width="470" height="90" rx="10" fill="#162032" stroke="#3B82F6" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="265" y="265" text-anchor="middle" font-size="13" font-weight="600" fill="#3B82F6">Web Scraper Module  /scraper/</text>

  <!-- scraper sub-boxes -->
  <rect x="50" y="278" width="105" height="38" rx="6" fill="#1E3A5F" stroke="#3B82F6" stroke-width="1"/>
  <text x="103" y="294" text-anchor="middle" font-size="10" fill="#93C5FD">BaseScraper</text>
  <text x="103" y="308" text-anchor="middle" font-size="9" fill="#64748B">retry · headers</text>

  <rect x="172" y="278" width="105" height="38" rx="6" fill="#1E3A5F" stroke="#3B82F6" stroke-width="1"/>
  <text x="225" y="294" text-anchor="middle" font-size="10" fill="#93C5FD">AmazonScraper</text>
  <text x="225" y="308" text-anchor="middle" font-size="9" fill="#64748B">BS4 · pagination</text>

  <rect x="294" y="278" width="105" height="38" rx="6" fill="#1E3A5F" stroke="#3B82F6" stroke-width="1"/>
  <text x="347" y="294" text-anchor="middle" font-size="10" fill="#93C5FD">FlipkartScraper</text>
  <text x="347" y="308" text-anchor="middle" font-size="9" fill="#64748B">BS4 · Selenium</text>

  <rect x="416" y="278" width="68" height="38" rx="6" fill="#1E3A5F" stroke="#3B82F6" stroke-width="1"/>
  <text x="450" y="294" text-anchor="middle" font-size="10" fill="#93C5FD">Generator</text>
  <text x="450" y="308" text-anchor="middle" font-size="9" fill="#64748B">synthetic</text>

  <!-- ════ LAYER 3: Raw Storage ════ -->
  <rect x="30" y="365" width="220" height="70" rx="10" fill="#1A2E1A" stroke="#10B981" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="140" y="388" text-anchor="middle" font-size="12" font-weight="600" fill="#10B981">Raw Data Store  /data/raw/</text>
  <text x="140" y="406" text-anchor="middle" font-size="10" fill="#64748B">raw_products.csv</text>
  <text x="140" y="420" text-anchor="middle" font-size="10" fill="#64748B">raw_reviews.csv · raw_price_history.csv</text>

  <!-- ════ LAYER 3b: Cleaner ════ -->
  <rect x="280" y="365" width="220" height="70" rx="10" fill="#2D1B1B" stroke="#F59E0B" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="390" y="388" text-anchor="middle" font-size="12" font-weight="600" fill="#F59E0B">Data Cleaner  /data/</text>
  <text x="390" y="406" text-anchor="middle" font-size="10" fill="#64748B">Pandas · NumPy</text>
  <text x="390" y="420" text-anchor="middle" font-size="10" fill="#64748B">null handling · dedup · normalise</text>

  <!-- ════ LAYER 4: Database ════ -->
  <text x="575" y="105" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">DATABASE LAYER</text>

  <rect x="570" y="115" width="210" height="230" rx="10" fill="#1A1F2E" stroke="#8B5CF6" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="675" y="140" text-anchor="middle" font-size="13" font-weight="600" fill="#8B5CF6">PostgreSQL  /database/</text>

  <!-- tables -->
  <rect x="590" y="153" width="172" height="28" rx="5" fill="#2D1B4E" stroke="#8B5CF6" stroke-width="1"/>
  <text x="676" y="171" text-anchor="middle" font-size="11" fill="#C4B5FD">🗂 products</text>

  <rect x="590" y="189" width="172" height="28" rx="5" fill="#2D1B4E" stroke="#8B5CF6" stroke-width="1"/>
  <text x="676" y="207" text-anchor="middle" font-size="11" fill="#C4B5FD">💬 reviews</text>

  <rect x="590" y="225" width="172" height="28" rx="5" fill="#2D1B4E" stroke="#8B5CF6" stroke-width="1"/>
  <text x="676" y="243" text-anchor="middle" font-size="11" fill="#C4B5FD">📈 price_history</text>

  <rect x="590" y="261" width="172" height="28" rx="5" fill="#2D1B4E" stroke="#8B5CF6" stroke-width="1"/>
  <text x="676" y="279" text-anchor="middle" font-size="11" fill="#C4B5FD">🏷 brands / categories</text>

  <rect x="590" y="297" width="172" height="28" rx="5" fill="#2D1B4E" stroke="#8B5CF6" stroke-width="1"/>
  <text x="676" y="315" text-anchor="middle" font-size="11" fill="#C4B5FD">⚙ scrape_jobs</text>

  <!-- ════ LAYER 4b: Analysis ════ -->
  <text x="575" y="368" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">ANALYSIS LAYER</text>

  <rect x="570" y="378" width="210" height="145" rx="10" fill="#1A2635" stroke="#06B6D4" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="675" y="400" text-anchor="middle" font-size="13" font-weight="600" fill="#06B6D4">Analytics Engine  /analysis/</text>

  <rect x="590" y="412" width="172" height="28" rx="5" fill="#0D3340" stroke="#06B6D4" stroke-width="1"/>
  <text x="676" y="430" text-anchor="middle" font-size="11" fill="#67E8F9">EDA Module  eda.py</text>

  <rect x="590" y="448" width="172" height="28" rx="5" fill="#0D3340" stroke="#06B6D4" stroke-width="1"/>
  <text x="676" y="466" text-anchor="middle" font-size="11" fill="#67E8F9">Sentiment  sentiment.py</text>

  <rect x="590" y="484" width="172" height="28" rx="5" fill="#0D3340" stroke="#06B6D4" stroke-width="1"/>
  <text x="676" y="502" text-anchor="middle" font-size="11" fill="#67E8F9">VADER · TextBlob · NLTK</text>

  <!-- ════ LAYER 5: Dashboard ════ -->
  <text x="840" y="105" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">VISUALISATION</text>

  <rect x="835" y="115" width="230" height="280" rx="10" fill="#1A1A2E" stroke="#EC4899" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="950" y="140" text-anchor="middle" font-size="13" font-weight="600" fill="#EC4899">Streamlit Dashboard  /dashboard/</text>

  <rect x="853" y="153" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="171" text-anchor="middle" font-size="11" fill="#F9A8D4">📊 KPI Cards</text>

  <rect x="853" y="189" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="207" text-anchor="middle" font-size="11" fill="#F9A8D4">📈 Price Trend Charts</text>

  <rect x="853" y="225" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="243" text-anchor="middle" font-size="11" fill="#F9A8D4">😊 Sentiment Charts</text>

  <rect x="853" y="261" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="279" text-anchor="middle" font-size="11" fill="#F9A8D4">🏷 Brand Comparison</text>

  <rect x="853" y="297" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="315" text-anchor="middle" font-size="11" fill="#F9A8D4">🔍 Product Explorer</text>

  <rect x="853" y="333" width="194" height="28" rx="5" fill="#3D0E2A" stroke="#EC4899" stroke-width="1"/>
  <text x="950" y="351" text-anchor="middle" font-size="11" fill="#F9A8D4">💰 Price History Drill-down</text>

  <!-- ════ LAYER 6: Automation ════ -->
  <text x="840" y="422" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">AUTOMATION</text>

  <rect x="835" y="432" width="230" height="90" rx="10" fill="#1F1A10" stroke="#F59E0B" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="950" y="455" text-anchor="middle" font-size="13" font-weight="600" fill="#F59E0B">Scheduler  /automation/</text>
  <text x="950" y="475" text-anchor="middle" font-size="11" fill="#94A3B8">APScheduler · Cron</text>
  <text x="950" y="493" text-anchor="middle" font-size="11" fill="#64748B">Daily 02:00 IST · Price checks /6h</text>
  <text x="950" y="509" text-anchor="middle" font-size="11" fill="#64748B">Apache Airflow (production)</text>

  <!-- ════ LAYER 7: Reports ════ -->
  <rect x="570" y="545" width="490" height="60" rx="10" fill="#111827" stroke="#6B7280" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="815" y="570" text-anchor="middle" font-size="12" font-weight="600" fill="#9CA3AF">Reports &amp; Exports  /reports/</text>
  <text x="815" y="592" text-anchor="middle" font-size="10" fill="#64748B">BUSINESS_INSIGHTS.md · EDA charts (PNG) · Cleaned CSVs · SQL Schema</text>

  <!-- ════ ARROWS — Sources → Scraper ════ -->
  <line x1="100" y1="185" x2="100" y2="237" stroke="#64748B" stroke-width="1.5" marker-end="url(#arrow)"/>
  <line x1="265" y1="185" x2="265" y2="237" stroke="#64748B" stroke-width="1.5" marker-end="url(#arrow)"/>
  <line x1="430" y1="185" x2="430" y2="237" stroke="#64748B" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Scraper → Raw -->
  <line x1="140" y1="330" x2="140" y2="362" stroke="#10B981" stroke-width="1.5" marker-end="url(#arrow-green)"/>

  <!-- Raw → Cleaner -->
  <line x1="250" y1="400" x2="278" y2="400" stroke="#F59E0B" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Cleaner → DB -->
  <line x1="490" y1="400" x2="568" y2="280" stroke="#8B5CF6" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#arrow)"/>

  <!-- Cleaner → Analysis -->
  <line x1="490" y1="400" x2="568" y2="460" stroke="#06B6D4" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- DB → Analysis -->
  <line x1="675" y1="345" x2="675" y2="376" stroke="#06B6D4" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Analysis → Dashboard -->
  <line x1="780" y1="460" x2="833" y2="300" stroke="#EC4899" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- DB → Dashboard -->
  <line x1="780" y1="250" x2="833" y2="250" stroke="#EC4899" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Scheduler → Scraper -->
  <path d="M 835 470 Q 750 470 750 300 Q 750 200 500 200" stroke="#F59E0B" stroke-width="1.5" stroke-dasharray="6,3" fill="none" marker-end="url(#arrow)"/>
  <text x="757" y="350" font-size="9" fill="#F59E0B" transform="rotate(-90 757 350)">auto-trigger</text>

  <!-- Analysis → Reports -->
  <line x1="675" y1="523" x2="675" y2="543" stroke="#6B7280" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Dashboard → Reports -->
  <line x1="950" y1="522" x2="950" y2="543" stroke="#6B7280" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- ════ LEGEND ════ -->
  <text x="42" y="580" font-size="11" font-weight="600" fill="#64748B" letter-spacing="1">LEGEND</text>
  <rect x="42" y="592" width="14" height="10" rx="2" fill="none" stroke="#3B82F6" stroke-width="1.5"/>
  <text x="62" y="602" font-size="10" fill="#94A3B8">Scraping Layer</text>
  <rect x="140" y="592" width="14" height="10" rx="2" fill="none" stroke="#8B5CF6" stroke-width="1.5"/>
  <text x="160" y="602" font-size="10" fill="#94A3B8">Database</text>
  <rect x="235" y="592" width="14" height="10" rx="2" fill="none" stroke="#06B6D4" stroke-width="1.5"/>
  <text x="255" y="602" font-size="10" fill="#94A3B8">Analysis</text>
  <rect x="315" y="592" width="14" height="10" rx="2" fill="none" stroke="#EC4899" stroke-width="1.5"/>
  <text x="335" y="602" font-size="10" fill="#94A3B8">Dashboard</text>
  <rect x="408" y="592" width="14" height="10" rx="2" fill="none" stroke="#F59E0B" stroke-width="1.5"/>
  <text x="428" y="602" font-size="10" fill="#94A3B8">Automation</text>
  <line x1="42" y1="620" x2="56" y2="620" stroke="#64748B" stroke-width="1.5" stroke-dasharray="4,2"/>
  <text x="62" y="624" font-size="10" fill="#94A3B8">Optional / async flow</text>

  <!-- Tech stack footer -->
  <text x="550" y="660" text-anchor="middle" font-size="11" fill="#475569">
    Python 3.12 · BeautifulSoup4 · Selenium · Pandas · NumPy · VADER · TextBlob · NLTK · SQLAlchemy · PostgreSQL · Streamlit · Plotly · APScheduler
  </text>
  <text x="550" y="678" text-anchor="middle" font-size="10" fill="#334155">
    Tenacity · Loguru · python-dotenv · scikit-learn · WordCloud · Scrapy · httpx
  </text>
</svg>'''

out = __import__('pathlib').Path(__file__).parent / "DATA_ARCHITECTURE.svg"
out.write_text(SVG)
print(f"✓ Architecture diagram saved to {out}")

if __name__ == "__main__":
    pass
