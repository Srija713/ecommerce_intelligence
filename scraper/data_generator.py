"""scraper/data_generator.py
Generates realistic synthetic e-commerce data for demonstration and testing.
Replace / supplement with real scraped data in production.
"""

from __future__ import annotations

import random
import hashlib
from datetime import datetime, timedelta, date
from typing import List, Dict, Any

import numpy as np

random.seed(42)
np.random.seed(42)

# ── Seed Data ─────────────────────────────────────────────────────────────────

PRODUCTS_SEED = [
    # (name_template, brand, category, base_price, spec_keys)
    ("Apple iPhone {model} ({storage}GB, {color})",
     "Apple", "Smartphones", 79999,
     {"Storage": ["128GB","256GB","512GB"], "Color": ["Black","White","Blue","Pink"],
      "Model": ["15","15 Plus","15 Pro","14","14 Plus"]}),

    ("Samsung Galaxy S{series} {variant} 5G",
     "Samsung", "Smartphones", 54999,
     {"Series": ["23","24","24 Ultra","23 FE"], "Variant": ["","Plus","Ultra"]}),

    ("OnePlus {series} Pro 5G",
     "OnePlus", "Smartphones", 39999,
     {"Series": ["12","12R","11","Nord 3"]}),

    ("Xiaomi {model} 5G ({ram}GB/{storage}GB)",
     "Xiaomi", "Smartphones", 19999,
     {"Model": ["14 Ultra","13 Pro","Redmi Note 13","Poco X6 Pro"],
      "Ram": ["8","12"], "Storage": ["128","256"]}),

    ("ASUS ROG Strix G{series} Gaming Laptop",
     "ASUS", "Laptops", 89999,
     {"Series": ["16","17","15","18"]}),

    ("Dell Inspiron {series} Laptop",
     "Dell", "Laptops", 54999,
     {"Series": ["15 3520","15 5530","16 Plus","14 5440"]}),

    ("HP Pavilion {model} Laptop",
     "HP", "Laptops", 44999,
     {"Model": ["15-eg3","14-dv2","x360 14","15s-eq3"]}),

    ("Lenovo IdeaPad {series} Slim Laptop",
     "Lenovo", "Laptops", 49999,
     {"Series": ["Slim 5","Slim 3","5i Gen 9","3 15IRU8"]}),

    ("Sony WH-{model} Wireless Headphones",
     "Sony", "Headphones", 29999,
     {"Model": ["1000XM5","1000XM4","CH720N","H910N"]}),

    ("boAt Rockerz {model} Bluetooth Headphone",
     "boAt", "Headphones", 1999,
     {"Model": ["450","550","480","510"]}),

    ("Samsung {size} inch {type} Smart TV",
     "Samsung", "Smart TVs", 34999,
     {"Size": ["43","50","55","65"], "Type": ["Crystal 4K UHD","QLED 4K","Neo QLED"]}),

    ("LG {size} inch OLED {series} Smart TV",
     "LG", "Smart TVs", 89999,
     {"Size": ["48","55","65","77"], "Series": ["C3","C4","B3","G3"]}),

    ("Apple Watch Series {series} GPS {size}mm",
     "Apple", "Smartwatches", 41999,
     {"Series": ["9","8","Ultra 2","SE 2"], "Size": ["41","45","49"]}),

    ("Samsung Galaxy Watch {series}",
     "Samsung", "Smartwatches", 27999,
     {"Series": ["6","6 Classic","5 Pro","FE"]}),

    ("Canon EOS {model} DSLR Camera",
     "Canon", "Cameras", 54999,
     {"Model": ["1500D","200D II","250D","90D"]}),

    ("Sony Alpha {model} Mirrorless Camera",
     "Sony", "Cameras", 74999,
     {"Model": ["a7 IV","ZV-E10","a6700","a7C II"]}),

    ("Whirlpool {capacity}L Double Door Refrigerator",
     "Whirlpool", "Refrigerators", 34999,
     {"Capacity": ["265","292","340","410"]}),

    ("Samsung {capacity}L French Door Refrigerator",
     "Samsung", "Refrigerators", 64999,
     {"Capacity": ["465","523","599","674"]}),

    ("LG {capacity} Kg Front Load Washing Machine",
     "LG", "Washing Machines", 44999,
     {"Capacity": ["7","8","9","10"]}),

    ("Bosch {capacity} Kg Fully Automatic Front Load",
     "Bosch", "Washing Machines", 38999,
     {"Capacity": ["6","7","8","9"]}),

    ("Daikin {ton} Ton {star} Star Inverter AC",
     "Daikin", "Air Conditioners", 34999,
     {"Ton": ["1","1.5","2"], "Star": ["3","5"]}),

    ("Voltas {ton} Ton {star} Star Window AC",
     "Voltas", "Air Conditioners", 27999,
     {"Ton": ["1","1.5","2"], "Star": ["3","5"]}),

    ("Apple iPad {model} {storage}GB Wi-Fi",
     "Apple", "Tablets", 34999,
     {"Model": ["10th Gen","Air M2","Pro M4","mini 6"],
      "Storage": ["64","128","256","512"]}),

    ("Samsung Galaxy Tab {model}",
     "Samsung", "Tablets", 29999,
     {"Model": ["S9+","S9 FE","A9+","S8 Ultra"]}),
]

REVIEW_POSITIVES = [
    "Amazing product, exceeded expectations completely!",
    "Excellent build quality and performance. Highly recommend.",
    "Battery life is outstanding. Very happy with purchase.",
    "Great value for money. Works perfectly.",
    "Premium feel, smooth performance. Worth every rupee.",
    "Absolutely love it! Best purchase I've made this year.",
    "Delivery was fast and product is genuine. 5 stars!",
    "Superb camera quality. Pictures come out amazing.",
    "Sound quality is incredible. Very satisfied.",
    "Build quality is top-notch. Feels very premium.",
    "Excellent display. Colors are vivid and crisp.",
    "Works as advertised. No complaints whatsoever.",
    "Outstanding performance for the price.",
    "Very light and portable. Easy to carry around.",
    "Customer support was also very helpful.",
]

REVIEW_NEGATIVES = [
    "Battery drains too fast. Disappointed.",
    "Display flickering issue after 2 weeks of use.",
    "Overheating problem while gaming. Annoying.",
    "Camera quality is not as advertised. Blurry photos.",
    "Product stopped working after 1 month. Poor quality.",
    "Very slow performance. Not worth the price.",
    "Charging port is loose. Seems like a defect.",
    "Software bugs make it unusable at times.",
    "Build quality is cheap for this price point.",
    "Customer service was unhelpful when I had an issue.",
    "Speaker volume is too low. Cannot hear properly.",
    "Screen scratches easily despite using a cover.",
    "Missing some features shown in the advertisement.",
    "Connectivity issues with Bluetooth. Keeps disconnecting.",
    "The product packaging was damaged on arrival.",
]

REVIEW_NEUTRAL = [
    "Average product. Neither great nor bad.",
    "Decent for the price. Could be better.",
    "Works as expected. Nothing special.",
    "OK product. Does the job.",
    "Some pros and cons. Mixed feelings.",
    "Not bad, not great. Middle of the road.",
    "Acceptable quality. Met basic expectations.",
    "Typical product in this segment.",
    "Features are standard. Nothing standout.",
    "Reasonable value. Wouldn't mind a few improvements.",
]

REVIEWER_NAMES = [
    "Rahul S.", "Priya M.", "Amit K.", "Sneha T.", "Vikram R.",
    "Ananya P.", "Rohan G.", "Deepika N.", "Arjun V.", "Meera L.",
    "Karan B.", "Pooja S.", "Aditya C.", "Kavya M.", "Suresh P.",
    "Nisha R.", "Rohit A.", "Tanvi K.", "Sanjay H.", "Lakshmi D.",
    "Vivek J.", "Ritu G.", "Manish T.", "Swati B.", "Nikhil S.",
]


def _make_name(template: str, specs: dict) -> tuple[str, dict]:
    """Instantiate a product name template with random spec values."""
    chosen = {}
    for key, values in specs.items():
        if isinstance(values, list):
            chosen[key.lower()] = random.choice(values)

    try:
        name = template.format(**chosen)
    except KeyError:
        name = template
    return name, chosen


def generate_products(n: int = 500) -> List[Dict[str, Any]]:
    """Generate n synthetic product records."""
    products = []
    seen_ids = set()

    for _ in range(n):
        seed_item = random.choice(PRODUCTS_SEED)
        template, brand, category, base_price, spec_keys = seed_item

        name, chosen_specs = _make_name(template, spec_keys)

        # Price with ±40% variation
        original_price = round(base_price * random.uniform(0.7, 1.6), -2)
        discount = random.choice([0, 0, 0, 5, 8, 10, 12, 15, 18, 20, 25, 30, 35, 40])
        current_price = round(original_price * (1 - discount / 100), -2)

        rating = round(random.gauss(4.0, 0.6), 1)
        rating = max(1.0, min(5.0, rating))

        review_count = int(random.lognormvariate(6, 1.5))

        # Scraped at random time in last 30 days
        scraped_at = datetime.utcnow() - timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 23),
        )

        url_slug = name.lower().replace(" ", "-").replace("/", "-")[:50]
        product_url = f"https://www.amazon.in/dp/{_fake_asin()}/{url_slug}"
        pid = hashlib.md5(product_url.encode()).hexdigest()[:12]

        if pid in seen_ids:
            continue
        seen_ids.add(pid)

        products.append({
            "id":             pid,
            "name":           name,
            "brand":          brand,
            "category":       category,
            "current_price":  current_price,
            "original_price": original_price,
            "discount_pct":   discount,
            "rating":         rating,
            "review_count":   review_count,
            "specifications": chosen_specs,
            "product_url":    product_url,
            "image_url":      None,
            "platform":       "amazon_in",
            "scraped_at":     scraped_at.isoformat(),
        })

    return products


def generate_reviews(products: List[Dict], reviews_per_product: int = 15) -> List[Dict[str, Any]]:
    """Generate realistic reviews for each product."""
    reviews = []
    for product in products:
        n = random.randint(3, reviews_per_product)
        rating_mean = float(product.get("rating") or 4.0)

        for _ in range(n):
            # Skew sentiment based on product rating
            roll = random.random()
            if rating_mean >= 4.0:
                if roll < 0.65:
                    text = random.choice(REVIEW_POSITIVES)
                    r = round(random.uniform(4.0, 5.0), 1)
                elif roll < 0.85:
                    text = random.choice(REVIEW_NEUTRAL)
                    r = round(random.uniform(3.0, 4.0), 1)
                else:
                    text = random.choice(REVIEW_NEGATIVES)
                    r = round(random.uniform(1.0, 3.0), 1)
            elif rating_mean >= 3.0:
                if roll < 0.4:
                    text = random.choice(REVIEW_POSITIVES)
                    r = round(random.uniform(4.0, 5.0), 1)
                elif roll < 0.7:
                    text = random.choice(REVIEW_NEUTRAL)
                    r = round(random.uniform(3.0, 4.0), 1)
                else:
                    text = random.choice(REVIEW_NEGATIVES)
                    r = round(random.uniform(1.0, 3.0), 1)
            else:
                if roll < 0.25:
                    text = random.choice(REVIEW_POSITIVES)
                    r = round(random.uniform(4.0, 5.0), 1)
                elif roll < 0.5:
                    text = random.choice(REVIEW_NEUTRAL)
                    r = round(random.uniform(3.0, 4.0), 1)
                else:
                    text = random.choice(REVIEW_NEGATIVES)
                    r = round(random.uniform(1.0, 3.0), 1)

            review_date = (
                datetime.utcnow() - timedelta(days=random.randint(1, 365))
            ).date().isoformat()

            reviews.append({
                "product_id":        product["id"],
                "reviewer_name":     random.choice(REVIEWER_NAMES),
                "review_title":      text[:60],
                "review_text":       text,
                "review_rating":     r,
                "review_date":       review_date,
                "verified_purchase": random.random() > 0.3,
                "helpful_votes":     random.randint(0, 150),
                "scraped_at":        datetime.utcnow().isoformat(),
            })

    return reviews


def generate_price_history(products: List[Dict], days: int = 90) -> List[Dict[str, Any]]:
    """Generate price history time series for each product."""
    history = []
    for product in products:
        price = float(product["current_price"])
        for day_offset in range(days, -1, -7):
            # Random walk ±5% per week
            price *= random.uniform(0.95, 1.05)
            price = round(price, -2)
            original = float(product["original_price"])
            discount = round((original - price) / original * 100, 2) if original > price else 0

            scraped_at = (
                datetime.utcnow() - timedelta(days=day_offset)
            ).isoformat()

            history.append({
                "product_id":     product["id"],
                "current_price":  price,
                "original_price": original,
                "discount_pct":   discount,
                "scraped_at":     scraped_at,
            })

    return history


def _fake_asin() -> str:
    import string
    chars = string.ascii_uppercase + string.digits
    return "B0" + "".join(random.choices(chars, k=8))
