# %% [markdown]
# # PriceIQ — Exploratory Data Analysis Notebook
# **E-Commerce Price Intelligence & Consumer Sentiment Analytics**

# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

plt.rcParams.update({
    "figure.facecolor": "#0D1117", "axes.facecolor": "#0D1117",
    "axes.edgecolor": "#30363D", "axes.labelcolor": "#C9D1D9",
    "text.color": "#C9D1D9", "xtick.color": "#8B949E", "ytick.color": "#8B949E",
    "grid.color": "#21262D", "grid.alpha": 0.6, "axes.grid": True,
    "figure.dpi": 120,
})
PALETTE = ["#58A6FF","#3FB950","#F78166","#D2A8FF","#FFA657","#79C0FF","#56D364","#FF7B72"]

CLEAN_DIR = Path(__file__).parent.parent / "data" / "cleaned"
REPORT_DIR = Path(__file__).parent.parent / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# %% Load data
products = pd.read_csv(CLEAN_DIR / "products.csv")
reviews  = pd.read_csv(CLEAN_DIR / "reviews.csv")
history  = pd.read_csv(CLEAN_DIR / "price_history.csv")
history["scraped_at"] = pd.to_datetime(history["scraped_at"])

print(f"Products: {len(products):,} | Reviews: {len(reviews):,} | History: {len(history):,}")
print(products[["current_price","discount_pct","rating"]].describe().round(2))

# %% Fig 1: Price distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Price Distribution", color="#C9D1D9", fontsize=14, fontweight="bold")
axes[0].hist(products["current_price"].dropna().clip(upper=200000), bins=40, color="#58A6FF", alpha=0.85, edgecolor="#0D1117")
axes[0].set_title("Current Price (₹)", color="#C9D1D9")
axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"₹{x/1000:.0f}K"))
axes[1].hist(products["discount_pct"].dropna(), bins=25, color="#3FB950", alpha=0.85, edgecolor="#0D1117")
axes[1].axvline(products["discount_pct"].mean(), color="#FFA657", lw=2, linestyle="--", label=f'Mean: {products["discount_pct"].mean():.1f}%')
axes[1].set_title("Discount % Distribution", color="#C9D1D9")
axes[1].legend()
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_price_distribution.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_price_distribution.png")

# %% Fig 2: Price by category
fig, ax = plt.subplots(figsize=(14, 6))
cat_order = products.groupby("category")["current_price"].median().sort_values(ascending=False).index
data_by_cat = [products[products["category"]==cat]["current_price"].dropna().clip(upper=200000).values for cat in cat_order]
bp = ax.boxplot(data_by_cat, labels=cat_order, patch_artist=True, medianprops=dict(color="#FFA657",lw=2),
                whiskerprops=dict(color="#8B949E"), capprops=dict(color="#8B949E"),
                flierprops=dict(marker="o",markersize=3,color="#8B949E",alpha=0.4))
for i,patch in enumerate(bp["boxes"]): patch.set_facecolor(PALETTE[i%len(PALETTE)]); patch.set_alpha(0.7)
ax.set_title("Price Distribution by Category", color="#C9D1D9", fontsize=13, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"₹{x/1000:.0f}K"))
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_price_by_category.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_price_by_category.png")

# %% Fig 3: Brand intelligence
brand_summary = products.groupby("brand").agg(products=("id","count"), avg_price=("current_price","mean"),
    avg_discount=("discount_pct","mean"), avg_rating=("rating","mean")).round(2).sort_values("products",ascending=False).head(12).reset_index()
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Brand Intelligence", color="#C9D1D9", fontsize=14, fontweight="bold")
bars = axes[0].barh(brand_summary["brand"], brand_summary["products"], color=PALETTE[:len(brand_summary)], alpha=0.85)
axes[0].set_title("Product Count by Brand", color="#C9D1D9"); axes[0].invert_yaxis()
for bar,val in zip(bars,brand_summary["products"]):
    axes[0].text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2, f"{int(val)}", va="center", fontsize=9, color="#8B949E")
sorted_disc = brand_summary.sort_values("avg_discount", ascending=False)
axes[1].barh(sorted_disc["brand"], sorted_disc["avg_discount"], color=PALETTE[:len(sorted_disc)], alpha=0.85)
axes[1].set_title("Avg Discount % by Brand", color="#C9D1D9"); axes[1].invert_yaxis()
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_brand_intelligence.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_brand_intelligence.png")

# %% Fig 4: Ratings analysis
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Ratings Analysis", color="#C9D1D9", fontsize=14, fontweight="bold")
axes[0].hist(products["rating"].dropna(), bins=20, color="#D2A8FF", alpha=0.85, edgecolor="#0D1117")
axes[0].axvline(products["rating"].mean(), color="#FFA657", lw=2, linestyle="--", label=f'Mean: {products["rating"].mean():.2f}★')
axes[0].set_title("Rating Distribution", color="#C9D1D9"); axes[0].legend()
clean = products.dropna(subset=["current_price","rating"])
sample = clean.sample(min(300,len(clean)), random_state=42)
sc = axes[1].scatter(sample["current_price"].clip(upper=200000), sample["rating"],
    c=sample["discount_pct"].fillna(0), cmap="YlOrRd", alpha=0.6, s=25, edgecolors="none")
axes[1].set_title("Price vs Rating", color="#C9D1D9")
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"₹{x/1000:.0f}K"))
corr = clean["current_price"].corr(clean["rating"])
axes[1].text(0.05,0.95,f"Pearson r = {corr:.3f}", transform=axes[1].transAxes, color="#FFA657", fontsize=10, va="top")
plt.colorbar(sc, ax=axes[1], label="Discount %")
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_ratings_analysis.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_ratings_analysis.png")

# %% Fig 5: Sentiment
sent_dist = reviews["sentiment_label"].value_counts()
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Sentiment Analysis", color="#C9D1D9", fontsize=14, fontweight="bold")
axes[0].pie(sent_dist.values, labels=sent_dist.index, colors=["#3FB950","#FFA657","#F78166"],
    autopct="%1.1f%%", startangle=90, wedgeprops=dict(edgecolor="#0D1117",linewidth=1.5), textprops=dict(color="#C9D1D9"))
axes[0].set_title("Sentiment Breakdown", color="#C9D1D9")
for label,color in [("positive","#3FB950"),("neutral","#FFA657"),("negative","#F78166")]:
    subset = reviews[reviews["sentiment_label"]==label]["sentiment_score"]
    axes[1].hist(subset, bins=25, alpha=0.6, color=color, label=label, edgecolor="none")
axes[1].set_title("Sentiment Score Distribution (VADER)", color="#C9D1D9")
axes[1].set_xlabel("Compound Score"); axes[1].set_ylabel("Review Count"); axes[1].legend()
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_sentiment_analysis.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_sentiment_analysis.png")

# %% Fig 6: Sentiment by category
reviews_with_cat = reviews.merge(products[["id","category"]], left_on="product_id", right_on="id", how="left")
cat_sent = reviews_with_cat.groupby(["category","sentiment_label"]).size().unstack(fill_value=0)
cat_sent_pct = cat_sent.div(cat_sent.sum(axis=1),axis=0)*100
fig, ax = plt.subplots(figsize=(12, 5))
cat_sent_pct[["positive","neutral","negative"]].plot(kind="barh", stacked=True, ax=ax,
    color=["#3FB950","#FFA657","#F78166"], alpha=0.85, edgecolor="none")
ax.set_title("Sentiment Distribution by Category (%)", color="#C9D1D9", fontsize=13, fontweight="bold")
ax.set_xlabel("Percentage (%)"); ax.set_ylabel("")
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_sentiment_by_category.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_sentiment_by_category.png")

# %% Fig 7: Price history trend
merged = history.merge(products[["id","category"]], left_on="product_id", right_on="id")
merged["week"] = merged["scraped_at"].dt.to_period("W").dt.start_time
weekly = merged.groupby(["category","week"])["current_price"].mean().reset_index()
weekly.columns = ["category","week","avg_price"]
fig, ax = plt.subplots(figsize=(14, 6))
for i,cat in enumerate(["Smartphones","Laptops","Smart TVs","Cameras"]):
    subset = weekly[weekly["category"]==cat].sort_values("week")
    ax.plot(subset["week"], subset["avg_price"], label=cat, color=PALETTE[i], lw=2, marker="o", markersize=3)
ax.set_title("Weekly Average Price Trend — Top Categories", color="#C9D1D9", fontsize=13, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"₹{x/1000:.0f}K"))
ax.legend(); plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(REPORT_DIR / "fig_price_history_trend.png", bbox_inches="tight", facecolor="#0D1117")
print("✓ fig_price_history_trend.png")

# %% Business Summary
print("\n" + "="*55)
print("  BUSINESS INSIGHTS SUMMARY")
print("="*55)
print(f"  Products tracked   : {len(products):,}")
print(f"  Reviews analysed   : {len(reviews):,}")
print(f"  Avg price          : ₹{products['current_price'].mean():,.0f}")
print(f"  Avg discount       : {products['discount_pct'].mean():.1f}%")
print(f"  Avg rating         : {products['rating'].mean():.2f} ★")
print(f"  Positive sentiment : {(reviews['sentiment_label']=='positive').mean()*100:.1f}%")
corr_val = products["current_price"].corr(products["rating"])
print(f"  Price-rating corr  : {corr_val:.4f}")
print("="*55)
print("  All charts saved to /reports/")
