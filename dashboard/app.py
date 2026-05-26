"""dashboard/app.py — Interactive Price Intelligence & Sentiment Analytics Dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ── Path setup ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

CLEAN_DIR = ROOT / "data" / "cleaned"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PriceIQ — E-Commerce Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ---------- global ---------- */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0D0F14;
    color: #E8EAF0;
}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {
    background: #13161E;
    border-right: 1px solid #1F2330;
}

/* ---------- cards ---------- */
.kpi-card {
    background: linear-gradient(135deg, #1A1D28 0%, #1E2235 100%);
    border: 1px solid #2A2F45;
    border-radius: 14px;
    padding: 22px 24px;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent, #5B8DEF);
}
.kpi-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #7B82A0;
    margin-bottom: 8px;
}
.kpi-value {
    font-family: 'Space Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: #E8EAF0;
    line-height: 1.1;
}
.kpi-sub {
    font-size: 12px;
    color: #5B8DEF;
    margin-top: 5px;
}

/* ---------- section headers ---------- */
.section-header {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #5B8DEF;
    padding-bottom: 8px;
    border-bottom: 1px solid #1F2330;
    margin-bottom: 16px;
}

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] {
    background: #13161E;
    border-radius: 10px;
    padding: 4px;
    gap: 2px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 500;
    color: #7B82A0;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: #5B8DEF !important;
    color: white !important;
}

/* ---------- plotly charts background ---------- */
.js-plotly-plot {
    background: transparent !important;
}

/* ---------- dataframe ---------- */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* ---------- badges ---------- */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
}
.badge-positive { background: #1A3A2A; color: #3DD68C; }
.badge-negative { background: #3A1A1A; color: #FF6B6B; }
.badge-neutral  { background: #2A2A1A; color: #FFD166; }

div[data-testid="stMetricValue"] { font-family: 'Space Mono', monospace; font-size: 24px; }
</style>
""", unsafe_allow_html=True)

# ── Plotly theme ──────────────────────────────────────────────────────────────
PLOT_BG   = "rgba(0,0,0,0)"
PAPER_BG  = "rgba(0,0,0,0)"
FONT_CLR  = "#C8CAD8"
GRID_CLR  = "#1F2330"
ACCENT    = "#5B8DEF"
PALETTE   = ["#5B8DEF","#3DD68C","#FFD166","#FF6B6B","#C77DFF",
             "#00B4D8","#F77F00","#06D6A0","#EF476F","#118AB2"]

LAYOUT_DEFAULTS = dict(
    paper_bgcolor=PAPER_BG,
    plot_bgcolor=PLOT_BG,
    font=dict(family="DM Sans", color=FONT_CLR, size=12),
    margin=dict(l=0, r=0, t=30, b=0),
    legend=dict(
        bgcolor="rgba(19,22,30,0.8)",
        bordercolor="#2A2F45", borderwidth=1,
        font=dict(size=11),
    ),
    colorway=PALETTE,
)

AXIS_DEFAULTS = dict(
    gridcolor=GRID_CLR,
    zerolinecolor=GRID_CLR,
    tickfont=dict(size=11),
    titlefont=dict(size=12),
)


def styled_layout(fig, title: str = "") -> go.Figure:
    fig.update_layout(**LAYOUT_DEFAULTS, title=dict(
        text=title, font=dict(size=14, color="#E8EAF0"), x=0, xanchor="left"
    ))
    fig.update_xaxes(**AXIS_DEFAULTS)
    fig.update_yaxes(**AXIS_DEFAULTS)
    return fig


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    products = pd.read_csv(CLEAN_DIR / "products.csv")
    reviews  = pd.read_csv(CLEAN_DIR / "reviews.csv")
    history  = pd.read_csv(CLEAN_DIR / "price_history.csv")
    history["scraped_at"] = pd.to_datetime(history["scraped_at"])
    return products, reviews, history


# ── KPI card helper ───────────────────────────────────────────────────────────
def kpi(label: str, value: str, sub: str = "", accent: str = ACCENT) -> str:
    return f"""
    <div class="kpi-card" style="--accent:{accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {"<div class='kpi-sub'>" + sub + "</div>" if sub else ""}
    </div>"""


# ══════════════════════════════════════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════════════════════════════════════

def main():
    products, reviews, history = load_data()

    # ── SIDEBAR ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("## 📊 PriceIQ")
        st.caption("E-Commerce Price Intelligence")
        st.divider()

        st.markdown("**🏷 Brand Filter**")
        all_brands = sorted(products["brand"].dropna().unique())
        sel_brands = st.multiselect("Select brands", all_brands, default=all_brands[:8],
                                     label_visibility="collapsed")

        st.markdown("**📂 Category Filter**")
        all_cats = sorted(products["category"].dropna().unique())
        sel_cats = st.multiselect("Select categories", all_cats, default=all_cats,
                                   label_visibility="collapsed")

        st.markdown("**💰 Price Range (₹)**")
        price_min = int(products["current_price"].min())
        price_max = int(products["current_price"].max())
        price_range = st.slider("Price", price_min, price_max,
                                 (price_min, price_max), step=500,
                                 label_visibility="collapsed")

        st.markdown("**⭐ Min Rating**")
        min_rating = st.slider("Rating", 1.0, 5.0, 3.0, 0.5, label_visibility="collapsed")

        st.markdown("**😊 Sentiment Filter**")
        sel_sentiments = st.multiselect(
            "Sentiment", ["positive", "neutral", "negative"],
            default=["positive", "neutral", "negative"],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Data refreshes every 5 min")

    # ── FILTER DATA ───────────────────────────────────────────────────────────
    fp = products.copy()
    if sel_brands:
        fp = fp[fp["brand"].isin(sel_brands)]
    if sel_cats:
        fp = fp[fp["category"].isin(sel_cats)]
    fp = fp[
        (fp["current_price"] >= price_range[0]) &
        (fp["current_price"] <= price_range[1]) &
        (fp["rating"].fillna(0) >= min_rating)
    ]

    fr = reviews[reviews["product_id"].isin(fp["id"])]
    if sel_sentiments:
        fr = fr[fr["sentiment_label"].isin(sel_sentiments)]

    # ── HEADER ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px">
        <span style="font-size:28px;font-weight:700;letter-spacing:-0.5px">
            📊 Price Intelligence & Consumer Sentiment
        </span>
    </div>
    <div style="color:#7B82A0;font-size:14px;margin-bottom:24px">
        Real-time e-commerce analytics · Amazon India · Powered by Python
    </div>
    """, unsafe_allow_html=True)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    total_products = len(fp)
    avg_price = fp["current_price"].mean()
    avg_discount = fp["discount_pct"].mean()
    avg_rating = fp["rating"].mean()
    total_reviews = len(fr)
    pct_positive = (fr["sentiment_label"] == "positive").mean() * 100 if len(fr) else 0

    with k1:
        st.markdown(kpi("Products", f"{total_products:,}", f"{len(all_brands)} brands"), unsafe_allow_html=True)
    with k2:
        st.markdown(kpi("Avg Price", f"₹{avg_price:,.0f}", "filtered", "#3DD68C"), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi("Avg Discount", f"{avg_discount:.1f}%", "off MRP", "#FFD166"), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi("Avg Rating", f"{avg_rating:.2f} ★", "out of 5.0", "#C77DFF"), unsafe_allow_html=True)
    with k5:
        st.markdown(kpi("Reviews", f"{total_reviews:,}", "analysed"), unsafe_allow_html=True)
    with k6:
        st.markdown(kpi("Positive %", f"{pct_positive:.1f}%", "customer sentiment", "#3DD68C"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── TABS ──────────────────────────────────────────────────────────────────
    tabs = st.tabs([
        "📈 Price Analysis",
        "⭐ Ratings & Reviews",
        "😊 Sentiment",
        "🏷 Brand Intelligence",
        "📉 Price History",
        "🔍 Product Explorer",
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — Price Analysis
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[0]:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="section-header">Price Distribution by Category</div>', unsafe_allow_html=True)
            fig = px.box(
                fp.dropna(subset=["current_price", "category"]),
                x="category", y="current_price",
                color="category",
                color_discrete_sequence=PALETTE,
                labels={"current_price": "Price (₹)", "category": ""},
            )
            fig.update_traces(marker_size=3, line_width=1.5)
            fig = styled_layout(fig)
            fig.update_xaxes(tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown('<div class="section-header">Discount Distribution</div>', unsafe_allow_html=True)
            bins   = [0, 5, 10, 20, 30, 40, 50, 101]
            labels = ["0-5%","5-10%","10-20%","20-30%","30-40%","40-50%","50%+"]
            fp2 = fp.copy()
            fp2["disc_bucket"] = pd.cut(fp2["discount_pct"].fillna(0), bins=bins, labels=labels, right=False)
            disc_counts = fp2["disc_bucket"].value_counts().sort_index().reset_index()
            fig2 = px.bar(disc_counts, x="disc_bucket", y="count",
                          color="count",
                          color_continuous_scale=["#1E2235","#5B8DEF","#3DD68C"],
                          labels={"disc_bucket": "Discount Range", "count": "Products"})
            fig2.update_coloraxes(showscale=False)
            fig2 = styled_layout(fig2)
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            st.markdown('<div class="section-header">Price vs. Rating Scatter</div>', unsafe_allow_html=True)
            scatter_df = fp.dropna(subset=["current_price","rating","category"]).copy()
            scatter_df["price_log"] = np.log10(scatter_df["current_price"] + 1)
            fig3 = px.scatter(
                scatter_df.sample(min(300, len(scatter_df)), random_state=42),
                x="current_price", y="rating",
                color="category", size="review_count",
                size_max=20,
                color_discrete_sequence=PALETTE,
                labels={"current_price": "Price (₹)", "rating": "Rating ★"},
                hover_data=["name", "brand"],
                opacity=0.75,
            )
            fig3 = styled_layout(fig3)
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            st.markdown('<div class="section-header">Top 10 Most Discounted Brands</div>', unsafe_allow_html=True)
            brand_disc = (
                fp.groupby("brand")["discount_pct"]
                .mean().round(1).reset_index()
                .nlargest(10, "discount_pct")
            )
            fig4 = px.bar(brand_disc, x="discount_pct", y="brand",
                          orientation="h",
                          color="discount_pct",
                          color_continuous_scale=["#1E2235","#FFD166","#FF6B6B"],
                          labels={"discount_pct": "Avg Discount %", "brand": ""})
            fig4.update_coloraxes(showscale=False)
            fig4 = styled_layout(fig4)
            st.plotly_chart(fig4, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — Ratings & Reviews
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[1]:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="section-header">Rating Distribution</div>', unsafe_allow_html=True)
            fp3 = fp.dropna(subset=["rating"]).copy()
            fp3["rating_bucket"] = (fp3["rating"] * 2).round() / 2
            r_dist = fp3["rating_bucket"].value_counts().sort_index().reset_index()
            r_dist.columns = ["rating", "count"]
            fig5 = px.bar(r_dist, x="rating", y="count",
                          color="rating",
                          color_continuous_scale=["#FF6B6B","#FFD166","#3DD68C"],
                          labels={"rating": "Rating ★", "count": "Products"})
            fig5.update_coloraxes(showscale=False)
            fig5 = styled_layout(fig5)
            st.plotly_chart(fig5, use_container_width=True)

        with col2:
            st.markdown('<div class="section-header">Avg Rating by Category</div>', unsafe_allow_html=True)
            cat_rating = fp.groupby("category")["rating"].mean().round(2).sort_values().reset_index()
            fig6 = go.Figure(go.Bar(
                x=cat_rating["rating"], y=cat_rating["category"],
                orientation="h",
                marker=dict(
                    color=cat_rating["rating"],
                    colorscale=[[0,"#FF6B6B"],[0.5,"#FFD166"],[1,"#3DD68C"]],
                ),
                text=cat_rating["rating"].apply(lambda x: f"★ {x:.2f}"),
                textposition="outside",
            ))
            fig6 = styled_layout(fig6)
            st.plotly_chart(fig6, use_container_width=True)

        st.markdown('<div class="section-header">Top 15 Products by Value Score (Rating × log Reviews)</div>', unsafe_allow_html=True)
        best = fp[fp["review_count"] >= 30].copy()
        best["value_score"] = best["rating"] * np.log1p(best["review_count"])
        best = best.nlargest(15, "value_score")[
            ["name","brand","category","current_price","discount_pct","rating","review_count","value_score"]
        ].round(2)
        st.dataframe(
            best.style.background_gradient(subset=["value_score"], cmap="Blues")
                       .format({"current_price": "₹{:,.0f}", "discount_pct": "{:.1f}%",
                                "rating": "{:.2f} ★", "value_score": "{:.2f}"}),
            use_container_width=True, height=450,
        )

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — Sentiment
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[2]:
        if fr.empty:
            st.info("No reviews match the current filters.")
        else:
            col1, col2, col3 = st.columns(3)

            sentiment_counts = fr["sentiment_label"].value_counts()
            pos_n = sentiment_counts.get("positive", 0)
            neu_n = sentiment_counts.get("neutral",  0)
            neg_n = sentiment_counts.get("negative", 0)
            total_n = len(fr)

            with col1:
                st.markdown(kpi("Positive Reviews",
                                f"{pos_n:,}",
                                f"{pos_n/total_n*100:.1f}% of total", "#3DD68C"),
                            unsafe_allow_html=True)
            with col2:
                st.markdown(kpi("Neutral Reviews",
                                f"{neu_n:,}",
                                f"{neu_n/total_n*100:.1f}% of total", "#FFD166"),
                            unsafe_allow_html=True)
            with col3:
                st.markdown(kpi("Negative Reviews",
                                f"{neg_n:,}",
                                f"{neg_n/total_n*100:.1f}% of total", "#FF6B6B"),
                            unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            col4, col5 = st.columns(2)

            with col4:
                st.markdown('<div class="section-header">Sentiment Breakdown</div>', unsafe_allow_html=True)
                fig_pie = go.Figure(go.Pie(
                    labels=["Positive","Neutral","Negative"],
                    values=[pos_n, neu_n, neg_n],
                    hole=0.55,
                    marker=dict(colors=["#3DD68C","#FFD166","#FF6B6B"],
                                line=dict(color="#0D0F14", width=2)),
                    textinfo="percent",
                    textfont_size=13,
                ))
                fig_pie.update_layout(**LAYOUT_DEFAULTS)
                st.plotly_chart(fig_pie, use_container_width=True)

            with col5:
                st.markdown('<div class="section-header">Sentiment Score Distribution</div>', unsafe_allow_html=True)
                fig_hist = px.histogram(
                    fr.dropna(subset=["sentiment_score"]),
                    x="sentiment_score", nbins=40,
                    color="sentiment_label",
                    color_discrete_map={"positive":"#3DD68C","neutral":"#FFD166","negative":"#FF6B6B"},
                    labels={"sentiment_score": "VADER Compound Score", "count": "Reviews"},
                    barmode="overlay", opacity=0.75,
                )
                fig_hist = styled_layout(fig_hist)
                st.plotly_chart(fig_hist, use_container_width=True)

            col6, col7 = st.columns(2)

            with col6:
                st.markdown('<div class="section-header">Sentiment by Category</div>', unsafe_allow_html=True)
                fr_cat = fr.merge(fp[["id","category"]], left_on="product_id", right_on="id", how="left")
                cat_sent = (
                    fr_cat.groupby(["category","sentiment_label"]).size()
                    .reset_index(name="count")
                )
                fig_sent_cat = px.bar(cat_sent, x="count", y="category",
                                       color="sentiment_label", barmode="stack",
                                       orientation="h",
                                       color_discrete_map={
                                           "positive":"#3DD68C","neutral":"#FFD166","negative":"#FF6B6B"
                                       },
                                       labels={"count":"Reviews","category":""})
                fig_sent_cat = styled_layout(fig_sent_cat)
                st.plotly_chart(fig_sent_cat, use_container_width=True)

            with col7:
                st.markdown('<div class="section-header">Rating vs Sentiment Score</div>', unsafe_allow_html=True)
                fig_rv = px.scatter(
                    fr.dropna(subset=["review_rating","sentiment_score"]).sample(min(500,len(fr)), random_state=1),
                    x="review_rating", y="sentiment_score",
                    color="sentiment_label",
                    color_discrete_map={"positive":"#3DD68C","neutral":"#FFD166","negative":"#FF6B6B"},
                    opacity=0.55,
                    labels={"review_rating":"Review Rating ★","sentiment_score":"Sentiment Score"},
                )
                fig_rv = styled_layout(fig_rv)
                st.plotly_chart(fig_rv, use_container_width=True)

            # Keyword frequency
            st.markdown('<div class="section-header">Top Complaint Keywords (Negative Reviews)</div>', unsafe_allow_html=True)
            neg_reviews = fr[fr["sentiment_label"] == "negative"]
            if not neg_reviews.empty:
                from analysis.sentiment import top_complaint_keywords
                complaint_kw = top_complaint_keywords(neg_reviews, top_n=20)
                if not complaint_kw.empty:
                    kw_df = complaint_kw.reset_index()
                    kw_df.columns = ["keyword", "count"]
                    fig_kw = px.bar(kw_df, x="count", y="keyword",
                                    orientation="h",
                                    color="count",
                                    color_continuous_scale=["#3A1A1A","#FF6B6B"],
                                    labels={"count":"Frequency","keyword":""})
                    fig_kw.update_coloraxes(showscale=False)
                    fig_kw = styled_layout(fig_kw)
                    st.plotly_chart(fig_kw, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — Brand Intelligence
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[3]:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="section-header">Brand Market Share (Product Count)</div>', unsafe_allow_html=True)
            brand_share = fp["brand"].value_counts().reset_index()
            brand_share.columns = ["brand", "count"]
            fig_bs = go.Figure(go.Pie(
                labels=brand_share["brand"],
                values=brand_share["count"],
                hole=0.4,
                textinfo="label+percent",
                textfont_size=11,
                marker=dict(line=dict(color="#0D0F14", width=1)),
            ))
            fig_bs.update_layout(**LAYOUT_DEFAULTS)
            st.plotly_chart(fig_bs, use_container_width=True)

        with col2:
            st.markdown('<div class="section-header">Brand Comparison: Avg Price vs Avg Rating</div>', unsafe_allow_html=True)
            brand_comp = (
                fp.groupby("brand")
                .agg(avg_price=("current_price","mean"),
                     avg_rating=("rating","mean"),
                     product_count=("id","count"))
                .round(2).reset_index()
            )
            fig_bc = px.scatter(
                brand_comp,
                x="avg_price", y="avg_rating",
                size="product_count", color="brand",
                color_discrete_sequence=PALETTE,
                text="brand", size_max=35,
                labels={"avg_price":"Avg Price (₹)","avg_rating":"Avg Rating ★"},
            )
            fig_bc.update_traces(textposition="top center", textfont_size=9)
            fig_bc = styled_layout(fig_bc)
            st.plotly_chart(fig_bc, use_container_width=True)

        st.markdown('<div class="section-header">Brand Summary Table</div>', unsafe_allow_html=True)
        brand_tbl = (
            fp.groupby("brand")
            .agg(
                products=("id","count"),
                avg_price=("current_price","mean"),
                avg_discount=("discount_pct","mean"),
                avg_rating=("rating","mean"),
                total_reviews=("review_count","sum"),
            )
            .round(2).reset_index()
            .sort_values("products", ascending=False)
        )
        st.dataframe(
            brand_tbl.style
                .format({"avg_price":"₹{:,.0f}","avg_discount":"{:.1f}%","avg_rating":"{:.2f}★"})
                .background_gradient(subset=["avg_rating"], cmap="RdYlGn"),
            use_container_width=True,
        )

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 5 — Price History
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[4]:
        st.markdown('<div class="section-header">Category Average Price Over Time</div>', unsafe_allow_html=True)

        merged_h = history.merge(products[["id","category","brand"]], left_on="product_id", right_on="id", how="left")
        merged_h = merged_h[merged_h["category"].isin(sel_cats)]
        merged_h["week"] = merged_h["scraped_at"].dt.to_period("W").dt.start_time

        cat_time = (
            merged_h.groupby(["category","week"])["current_price"]
            .mean().round(2).reset_index()
        )
        cat_time.columns = ["category","week","avg_price"]

        fig_time = px.line(cat_time, x="week", y="avg_price", color="category",
                           color_discrete_sequence=PALETTE,
                           labels={"week":"","avg_price":"Avg Price (₹)","category":"Category"})
        fig_time.update_traces(line_width=2)
        fig_time = styled_layout(fig_time)
        st.plotly_chart(fig_time, use_container_width=True)

        st.markdown('<div class="section-header">Product Price Drill-down</div>', unsafe_allow_html=True)
        product_options = fp[["id","name"]].drop_duplicates()
        product_options["label"] = product_options["name"].str[:60]
        sel_product = st.selectbox("Select a product", product_options["label"].tolist(),
                                    label_visibility="collapsed")

        if sel_product:
            pid = product_options[product_options["label"] == sel_product]["id"].values[0]
            prod_h = history[history["product_id"] == pid].sort_values("scraped_at")
            if not prod_h.empty:
                fig_prod = make_subplots(specs=[[{"secondary_y": True}]])
                fig_prod.add_trace(
                    go.Scatter(x=prod_h["scraped_at"], y=prod_h["current_price"],
                               name="Current Price", line=dict(color=ACCENT, width=2)),
                    secondary_y=False,
                )
                fig_prod.add_trace(
                    go.Scatter(x=prod_h["scraped_at"], y=prod_h["original_price"],
                               name="Original Price", line=dict(color="#7B82A0", width=1, dash="dot")),
                    secondary_y=False,
                )
                fig_prod.add_trace(
                    go.Bar(x=prod_h["scraped_at"], y=prod_h["discount_pct"],
                           name="Discount %", marker_color="#FFD166", opacity=0.4),
                    secondary_y=True,
                )
                fig_prod.update_yaxes(title_text="Price (₹)", secondary_y=False, **AXIS_DEFAULTS)
                fig_prod.update_yaxes(title_text="Discount %", secondary_y=True, **AXIS_DEFAULTS)
                fig_prod.update_layout(**LAYOUT_DEFAULTS)
                st.plotly_chart(fig_prod, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 6 — Product Explorer
    # ══════════════════════════════════════════════════════════════════════════
    with tabs[5]:
        st.markdown('<div class="section-header">Product Catalogue</div>', unsafe_allow_html=True)

        search = st.text_input("🔍 Search products", placeholder="e.g. Samsung 5G, Sony headphone…")
        sort_col = st.selectbox("Sort by", ["current_price","rating","review_count","discount_pct"], index=0)
        sort_asc = st.checkbox("Ascending", value=True)

        display = fp.copy()
        if search:
            display = display[display["name"].str.contains(search, case=False, na=False)]

        display = display.sort_values(sort_col, ascending=sort_asc)

        st.dataframe(
            display[["name","brand","category","current_price","original_price",
                     "discount_pct","rating","review_count"]]
            .rename(columns={
                "name":"Product","brand":"Brand","category":"Category",
                "current_price":"Price (₹)","original_price":"MRP (₹)",
                "discount_pct":"Discount %","rating":"Rating","review_count":"Reviews",
            })
            .style.format({
                "Price (₹)": "₹{:,.0f}", "MRP (₹)": "₹{:,.0f}",
                "Discount %": "{:.1f}%", "Rating": "{:.2f} ★",
                "Reviews": "{:,}",
            })
            .background_gradient(subset=["Rating"], cmap="RdYlGn"),
            use_container_width=True,
            height=600,
        )

    # ── Footer ─────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center;color:#3A3F55;font-size:11px;
                border-top:1px solid #1F2330;margin-top:40px;padding-top:16px">
        PriceIQ · E-Commerce Price Intelligence Platform · Built with Python, Pandas & Streamlit
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
