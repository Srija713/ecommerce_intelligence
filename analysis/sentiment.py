"""analysis/sentiment.py — Multi-method sentiment analysis pipeline."""

from __future__ import annotations

import re
from typing import List, Dict, Optional, Tuple

import pandas as pd
import numpy as np
from loguru import logger

# VADER (rule-based, fast, great for short reviews)
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    vader = SentimentIntensityAnalyzer()
    VADER_OK = True
except ImportError:
    VADER_OK = False
    logger.warning("vaderSentiment not installed — VADER scores will be skipped.")

# TextBlob (pattern-based)
try:
    from textblob import TextBlob
    TEXTBLOB_OK = True
except ImportError:
    TEXTBLOB_OK = False
    logger.warning("textblob not installed — subjectivity scores will be skipped.")

# NLTK for keyword extraction
try:
    import nltk
    for pkg in ["punkt", "stopwords", "averaged_perceptron_tagger"]:
        try:
            nltk.data.find(f"tokenizers/{pkg}" if pkg == "punkt" else f"corpora/{pkg}"
                           if pkg == "stopwords" else f"taggers/{pkg}")
        except LookupError:
            nltk.download(pkg, quiet=True)
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    STOP_WORDS = set(stopwords.words("english"))
    NLTK_OK = True
except Exception:
    NLTK_OK = False
    STOP_WORDS = set()
    logger.warning("NLTK resources not available — keyword extraction will be limited.")


# ── Core Analysis Functions ───────────────────────────────────────────────────

def vader_scores(text: str) -> Dict[str, float]:
    """Return VADER sentiment dict: {neg, neu, pos, compound}."""
    if not VADER_OK or not text:
        return {"neg": 0, "neu": 1, "pos": 0, "compound": 0}
    return vader.polarity_scores(text)


def textblob_scores(text: str) -> Dict[str, float]:
    """Return TextBlob polarity and subjectivity."""
    if not TEXTBLOB_OK or not text:
        return {"polarity": 0, "subjectivity": 0.5}
    blob = TextBlob(text)
    return {
        "polarity":     round(blob.sentiment.polarity, 4),
        "subjectivity": round(blob.sentiment.subjectivity, 4),
    }


def classify_sentiment(compound: float) -> str:
    """Map VADER compound score to label."""
    if compound >= 0.05:
        return "positive"
    elif compound <= -0.05:
        return "negative"
    return "neutral"


def extract_keywords(text: str, top_n: int = 8) -> List[str]:
    """Return top N content words (nouns + adjectives) from text."""
    if not text:
        return []

    if NLTK_OK:
        try:
            tokens = word_tokenize(text.lower())
            filtered = [
                t for t in tokens
                if t.isalpha() and t not in STOP_WORDS and len(t) > 3
            ]
            # POS tagging: keep NN*, JJ*
            tagged = nltk.pos_tag(filtered)
            keywords = [
                word for word, pos in tagged
                if pos.startswith(("NN", "JJ"))
            ]
            # Frequency
            freq: Dict[str, int] = {}
            for w in keywords:
                freq[w] = freq.get(w, 0) + 1
            return sorted(freq, key=freq.get, reverse=True)[:top_n]
        except Exception:
            pass

    # Fallback: simple frequency
    words = re.findall(r"\b[a-z]{4,}\b", text.lower())
    basic_stops = {"this", "that", "with", "have", "from", "they", "were",
                   "been", "what", "when", "will", "your", "very", "also"}
    words = [w for w in words if w not in basic_stops]
    freq: Dict[str, int] = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    return sorted(freq, key=freq.get, reverse=True)[:top_n]


# ── DataFrame-Level Analysis ──────────────────────────────────────────────────

def analyse_reviews_df(df: pd.DataFrame) -> pd.DataFrame:
    """Add sentiment columns to a reviews DataFrame (in-place copy)."""
    logger.info(f"Running sentiment analysis on {len(df)} reviews…")
    df = df.copy()

    compound_scores   = []
    sentiment_labels  = []
    subjectivities    = []
    keywords_list     = []

    for _, row in df.iterrows():
        text = str(row.get("review_text", "") or "")

        vs   = vader_scores(text)
        tb   = textblob_scores(text)
        comp = round(vs["compound"], 4)
        label = classify_sentiment(comp)
        kw    = extract_keywords(text)

        compound_scores.append(comp)
        sentiment_labels.append(label)
        subjectivities.append(tb["subjectivity"])
        keywords_list.append(kw)

    df["sentiment_score"]  = compound_scores
    df["sentiment_label"]  = sentiment_labels
    df["subjectivity"]     = subjectivities
    df["keywords"]         = keywords_list

    # Stats
    dist = df["sentiment_label"].value_counts()
    logger.info(f"  Sentiment distribution:\n{dist.to_string()}")

    return df


# ── Aggregated Insights ───────────────────────────────────────────────────────

def compute_product_sentiment_summary(reviews_df: pd.DataFrame) -> pd.DataFrame:
    """Return per-product sentiment aggregation."""
    if reviews_df.empty:
        return pd.DataFrame()

    agg = (
        reviews_df.groupby("product_id")
        .agg(
            avg_sentiment=("sentiment_score", "mean"),
            pct_positive=("sentiment_label", lambda s: (s == "positive").mean() * 100),
            pct_negative=("sentiment_label", lambda s: (s == "negative").mean() * 100),
            pct_neutral=("sentiment_label",  lambda s: (s == "neutral").mean() * 100),
            total_reviews=("sentiment_label", "count"),
            avg_subjectivity=("subjectivity", "mean"),
        )
        .round(2)
        .reset_index()
    )
    return agg


def top_complaint_keywords(reviews_df: pd.DataFrame, top_n: int = 20) -> pd.Series:
    """Return most frequent keywords in negative reviews."""
    neg = reviews_df[reviews_df["sentiment_label"] == "negative"]
    if neg.empty:
        return pd.Series(dtype=int)

    all_kw: List[str] = []
    for kw_list in neg["keywords"]:
        if isinstance(kw_list, list):
            all_kw.extend(kw_list)

    return pd.Series(all_kw).value_counts().head(top_n)


def top_praise_keywords(reviews_df: pd.DataFrame, top_n: int = 20) -> pd.Series:
    """Return most frequent keywords in positive reviews."""
    pos = reviews_df[reviews_df["sentiment_label"] == "positive"]
    if pos.empty:
        return pd.Series(dtype=int)

    all_kw: List[str] = []
    for kw_list in pos["keywords"]:
        if isinstance(kw_list, list):
            all_kw.extend(kw_list)

    return pd.Series(all_kw).value_counts().head(top_n)
