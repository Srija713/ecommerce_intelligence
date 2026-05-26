"""database/db.py — SQLAlchemy engine, session factory, and ORM models."""

from __future__ import annotations

import json
from datetime import datetime, date
from typing import Optional, List

from sqlalchemy import (
    create_engine, Column, String, Integer, Numeric, Boolean,
    Text, Date, DateTime, ForeignKey, Index, BigInteger,
    func, ARRAY,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker, Session
from sqlalchemy.pool import NullPool

from utils.config import config
from loguru import logger


# ── Engine ────────────────────────────────────────────────────────────────────

def get_engine(echo: bool = False):
    return create_engine(
        config.db_url,
        echo=echo,
        poolclass=NullPool,
        connect_args={"connect_timeout": 10},
    )


engine = get_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db() -> Session:
    """Dependency-style session provider."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── ORM Models ────────────────────────────────────────────────────────────────

class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id         = Column(Integer, primary_key=True)
    name       = Column(String(120), nullable=False, unique=True)
    slug       = Column(String(120), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    products = relationship("Product", back_populates="category")


class Brand(Base):
    __tablename__ = "brands"

    id         = Column(Integer, primary_key=True)
    name       = Column(String(120), nullable=False, unique=True)
    slug       = Column(String(120), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    products = relationship("Product", back_populates="brand")


class Product(Base):
    __tablename__ = "products"

    id                = Column(String(12), primary_key=True)
    name              = Column(Text, nullable=False)
    brand_id          = Column(Integer, ForeignKey("brands.id"))
    category_id       = Column(Integer, ForeignKey("categories.id"))
    current_price     = Column(Numeric(12, 2))
    original_price    = Column(Numeric(12, 2))
    discount_pct      = Column(Numeric(5, 2))
    rating            = Column(Numeric(3, 2))
    review_count      = Column(Integer)
    specifications    = Column(JSONB)
    product_url       = Column(Text, nullable=False)
    image_url         = Column(Text)
    platform          = Column(String(40), default="amazon_in")
    is_available      = Column(Boolean, default=True)
    first_seen_at     = Column(DateTime(timezone=True), server_default=func.now())
    last_scraped_at   = Column(DateTime(timezone=True), server_default=func.now())
    created_at        = Column(DateTime(timezone=True), server_default=func.now())
    updated_at        = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    brand    = relationship("Brand", back_populates="products")
    category = relationship("Category", back_populates="products")
    reviews  = relationship("Review", back_populates="product", cascade="all, delete-orphan")
    price_history = relationship("PriceHistory", back_populates="product", cascade="all, delete-orphan")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id             = Column(BigInteger, primary_key=True, autoincrement=True)
    product_id     = Column(String(12), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    current_price  = Column(Numeric(12, 2))
    original_price = Column(Numeric(12, 2))
    discount_pct   = Column(Numeric(5, 2))
    scraped_at     = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="price_history")

    __table_args__ = (
        Index("idx_ph_product", "product_id"),
        Index("idx_ph_time",    "scraped_at"),
    )


class Review(Base):
    __tablename__ = "reviews"

    id                = Column(BigInteger, primary_key=True, autoincrement=True)
    product_id        = Column(String(12), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    reviewer_name     = Column(String(200))
    review_title      = Column(Text)
    review_text       = Column(Text)
    review_rating     = Column(Numeric(3, 2))
    review_date       = Column(Date)
    verified_purchase = Column(Boolean, default=False)
    helpful_votes     = Column(Integer, default=0)
    sentiment_label   = Column(String(20))
    sentiment_score   = Column(Numeric(6, 4))
    subjectivity      = Column(Numeric(5, 4))
    keywords          = Column(ARRAY(Text))
    scraped_at        = Column(DateTime(timezone=True), server_default=func.now())
    analysed_at       = Column(DateTime(timezone=True))

    product = relationship("Product", back_populates="reviews")


class ScrapeJob(Base):
    __tablename__ = "scrape_jobs"

    id             = Column(BigInteger, primary_key=True, autoincrement=True)
    platform       = Column(String(40))
    category       = Column(String(120))
    keyword        = Column(String(200))
    pages_scraped  = Column(Integer, default=0)
    products_found = Column(Integer, default=0)
    reviews_found  = Column(Integer, default=0)
    status         = Column(String(20), default="running")
    error_message  = Column(Text)
    started_at     = Column(DateTime(timezone=True), server_default=func.now())
    finished_at    = Column(DateTime(timezone=True))


# ── DB Utilities ──────────────────────────────────────────────────────────────

def init_db() -> None:
    """Create all tables (idempotent)."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialised successfully.")
    except Exception as exc:
        logger.error(f"DB init failed: {exc}")
        raise


def upsert_product(session: Session, data: dict) -> Product:
    """Insert or update a product record and record price history."""
    pid = data["id"]
    existing = session.get(Product, pid)

    if existing:
        # Record price history if price changed
        if float(existing.current_price or 0) != float(data.get("current_price") or 0):
            session.add(PriceHistory(
                product_id=pid,
                current_price=data.get("current_price"),
                original_price=data.get("original_price"),
                discount_pct=data.get("discount_pct"),
            ))
        for key, val in data.items():
            if hasattr(existing, key):
                setattr(existing, key, val)
        existing.last_scraped_at = datetime.utcnow()
        return existing
    else:
        product = Product(**{k: v for k, v in data.items() if hasattr(Product, k)})
        session.add(product)
        session.add(PriceHistory(
            product_id=pid,
            current_price=data.get("current_price"),
            original_price=data.get("original_price"),
            discount_pct=data.get("discount_pct"),
        ))
        return product
