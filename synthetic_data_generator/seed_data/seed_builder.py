"""
seed_builder.py — Generates statistically realistic seed DataFrames for CTGAN training.

CTGAN learns the *distribution* of each table from these seeds, then generates N rows
that match the same statistical properties (correlations, marginals, categorical mix)
without being tied to hardcoded weights.

Each build_*_seed() function:
  - Uses numpy to sample from domain-calibrated distributions
  - Creates enough variety (100–200 rows) for CTGAN to learn meaningful patterns
  - Only includes columns that CTGAN should model; FK / text columns are added later
    by the postprocessors.
"""

import numpy as np
import pandas as pd
from typing import Dict

# ─────────────────────────────────────────────────
# Per-leaf-category statistical profiles for products
#
# price_mu, price_sigma  → parameters for log-normal price sampling (ln-scale)
# price_min, price_max   → hard clipping bounds
# package_unit           → canonical unit for this category
# stock_mu, stock_sigma  → log-normal params for stock_value (can also be ~Uniform)
# is_staple              → whether the category is a repeat-purchase staple
# ─────────────────────────────────────────────────

CATEGORY_PROFILES: Dict[str, Dict] = {
    "Dairy": {
        "price_mu": 4.3, "price_sigma": 0.85,
        "price_min": 20,  "price_max": 700,
        "package_unit": "Weight", "is_staple": True,
    },
    "Grains": {
        "price_mu": 5.0, "price_sigma": 0.85,
        "price_min": 40,  "price_max": 800,
        "package_unit": "Weight", "is_staple": True,
    },
    "Spices": {
        "price_mu": 4.2, "price_sigma": 0.70,
        "price_min": 30,  "price_max": 500,
        "package_unit": "Weight", "is_staple": True,
    },
    "Beverages": {
        "price_mu": 4.5, "price_sigma": 0.80,
        "price_min": 20,  "price_max": 600,
        "package_unit": "Weight", "is_staple": True,
    },
    "Oils": {
        "price_mu": 5.2, "price_sigma": 0.80,
        "price_min": 80,  "price_max": 900,
        "package_unit": "Volume", "is_staple": True,
    },
    "Snacks": {
        "price_mu": 3.6, "price_sigma": 0.65,
        "price_min": 10,  "price_max": 250,
        "package_unit": "Weight", "is_staple": False,
    },
    "Personal Care": {
        "price_mu": 5.0, "price_sigma": 0.85,
        "price_min": 20,  "price_max": 1500,
        "package_unit": "Volume", "is_staple": True,
    },
    "Household": {
        "price_mu": 4.7, "price_sigma": 0.70,
        "price_min": 20,  "price_max": 600,
        "package_unit": "Weight", "is_staple": True,
    },
    "Fresh": {
        "price_mu": 3.5, "price_sigma": 0.60,
        "price_min": 10,  "price_max": 200,
        "package_unit": "Weight", "is_staple": True,
    },
}

LEAF_CATEGORIES = list(CATEGORY_PROFILES.keys())


# ─────────────────────────────────────────────────
# PRODUCTS seed
# ─────────────────────────────────────────────────

def build_products_seed(rows_per_category: int = 6, seed: int = 42) -> pd.DataFrame:
    """
    Returns a DataFrame with one row per seed product.
    Columns CTGAN will model:
      - category_name  (categorical)
      - package_unit   (categorical: Weight | Volume)
      - is_staple      (categorical: True | False)
      - price_inr      (continuous, log-normal per category)
      - stock_value    (continuous, beta-distributed 0-500)
    """
    rng  = np.random.default_rng(seed)
    rows = []

    for cat_name, p in CATEGORY_PROFILES.items():
        for _ in range(rows_per_category):
            # Log-normal price — learned distribution differs per category
            raw_price = rng.lognormal(mean=p["price_mu"], sigma=p["price_sigma"])
            price     = float(np.clip(raw_price, p["price_min"], p["price_max"]))

            # Stock: most products well-stocked, some low/out
            # Beta(2, 1) → right-skewed towards high stock
            stock_val = int(rng.beta(2.0, 0.3) * 500)

            rows.append({
                "category_name": cat_name,
                "package_unit":  p["package_unit"],
                "is_staple":     str(p["is_staple"]),   # keep as string for CTGAN discrete
                "price_inr":     round(price, 2),
                "stock_value":   stock_val,
            })

    df = pd.DataFrame(rows)
    # Shuffle so CTGAN doesn't see all of one category in sequence
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


# ─────────────────────────────────────────────────
# REVIEWS seed
# ─────────────────────────────────────────────────

def build_reviews_seed(n_rows: int = 150, seed: int = 42) -> pd.DataFrame:
    """
    Columns CTGAN will model:
      - sentiment        (categorical: positive | neutral)
      - days_ago         (continuous — age of review in days)
      - review_word_count(continuous — length proxy; used to choose template)
    """
    rng = np.random.default_rng(seed)

    # 70 % positive, 30 % neutral — CTGAN learns this ratio
    sentiments = rng.choice(
        ["positive", "neutral"],
        size=n_rows,
        p=[0.70, 0.30],
    )

    # Reviews spread over last 3 years; recency-biased (exponential-ish)
    days_ago = rng.exponential(scale=300, size=n_rows).clip(1, 1095).astype(int)

    # Positive reviews tend to be slightly longer
    word_counts = np.where(
        sentiments == "positive",
        rng.integers(18, 45, size=n_rows),
        rng.integers(12, 30, size=n_rows),
    )

    return pd.DataFrame({
        "sentiment":        sentiments,
        "days_ago":         days_ago,
        "review_word_count":word_counts,
    })


# ─────────────────────────────────────────────────
# CUSTOMERS seed
# ─────────────────────────────────────────────────

def build_customers_seed(n_rows: int = 80, seed: int = 42) -> pd.DataFrame:
    """
    Columns CTGAN will model:
      - gender          (categorical: M | F)
      - city_tier       (categorical: Tier1 | Tier2 | Tier3)
      - account_age_days(continuous — how long the customer has been registered)
    """
    rng = np.random.default_rng(seed)

    genders   = rng.choice(["M", "F"], size=n_rows, p=[0.52, 0.48])

    # Indian city tier distribution: more Tier1 online shoppers
    city_tiers = rng.choice(
        ["Tier1", "Tier2", "Tier3"],
        size=n_rows,
        p=[0.50, 0.35, 0.15],
    )

    # Account age: uniform between 2.5 and 3.5 years (1080–1260 days)
    account_age = rng.integers(900, 1300, size=n_rows)

    return pd.DataFrame({
        "gender":           genders,
        "city_tier":        city_tiers,
        "account_age_days": account_age,
    })


# ─────────────────────────────────────────────────
# ORDERS seed
# ─────────────────────────────────────────────────

def build_orders_seed(n_rows: int = 200, seed: int = 42) -> pd.DataFrame:
    """
    Columns CTGAN will model:
      - payment_method  (categorical)
      - delivery_method (categorical)
      - order_status    (categorical)
      - order_month     (categorical 1–12, captures seasonality)
      - subtotal_amount (continuous, log-normal; correlated with delivery_method)
      - n_items         (categorical 3 | 4 | 5)

    CTGAN learns correlations:
      - Express/SameDay delivery → higher subtotals
      - Delivered orders → higher average subtotals than Cancelled
      - Seasonal month distribution (Nov/Dec peak)
    """
    rng = np.random.default_rng(seed)

    # ── Categorical features ─────────────────────

    payment_methods = rng.choice(
        ["UPI", "CreditCard", "DebitCard", "NetBanking", "CashOnDelivery"],
        size=n_rows,
        p=[0.40, 0.20, 0.20, 0.10, 0.10],
    )

    delivery_methods = rng.choice(
        ["Standard", "Express", "SameDay"],
        size=n_rows,
        p=[0.60, 0.30, 0.10],
    )

    order_statuses = rng.choice(
        ["Delivered", "Cancelled", "Returned", "PartiallyReturned"],
        size=n_rows,
        p=[0.70, 0.15, 0.10, 0.05],
    )

    # Seasonal month distribution (Nov=1.8, Dec=1.6, Oct=1.5, others ~1.0)
    seasonal_w = np.array([1.0, 0.9, 0.9, 0.95, 1.0, 1.1,
                            1.0, 1.2, 1.0, 1.5,  1.8, 1.6])
    seasonal_w /= seasonal_w.sum()
    order_months = rng.choice(np.arange(1, 13), size=n_rows, p=seasonal_w).astype(str)

    n_items = rng.choice(["3", "4", "5"], size=n_rows, p=[0.40, 0.40, 0.20])

    # ── Subtotal: log-normal, conditioned on delivery method ─────
    # SameDay → customers tend to spend more to justify premium shipping
    base_mu = np.where(
        delivery_methods == "SameDay", 6.8,
        np.where(delivery_methods == "Express", 6.5, 6.2),
    )
    base_sigma = 0.55

    # Cancelled orders tend to be for lower-value items
    status_adj = np.where(order_statuses == "Cancelled", -0.3, 0.0)

    log_subtotals = rng.normal(loc=base_mu + status_adj, scale=base_sigma)
    subtotals     = np.clip(np.exp(log_subtotals), 80, 8000).round(2)

    return pd.DataFrame({
        "payment_method":  payment_methods,
        "delivery_method": delivery_methods,
        "order_status":    order_statuses,
        "order_month":     order_months,       # string so CTGAN treats as discrete
        "n_items":         n_items,            # string for discrete
        "subtotal_amount": subtotals,
    })


# ─────────────────────────────────────────────────
# ORDER ITEMS seed
# ─────────────────────────────────────────────────

def build_order_items_seed(n_rows: int = 500, seed: int = 42) -> pd.DataFrame:
    """
    Columns CTGAN will model:
      - quantity         (categorical 1–6)
      - unit_price_inr   (continuous, log-normal; driven by category_type)
      - category_type    (categorical: staple | regular | premium)

    Correlations learned:
      - Staples → lower unit prices, higher quantities
      - Premium → higher prices, quantity usually 1
    """
    rng = np.random.default_rng(seed)

    cat_types = rng.choice(
        ["staple", "regular", "premium"],
        size=n_rows,
        p=[0.45, 0.40, 0.15],
    )

    # Quantity: staples bought in larger amounts
    qty_probs = {
        "staple":  [0.20, 0.30, 0.20, 0.15, 0.10, 0.05],
        "regular": [0.35, 0.30, 0.15, 0.10, 0.05, 0.05],
        "premium": [0.55, 0.30, 0.10, 0.03, 0.01, 0.01],
    }
    quantities = np.array([
        rng.choice([1, 2, 3, 4, 5, 6], p=qty_probs[ct]) for ct in cat_types
    ])

    # Unit price: log-normal per category_type
    price_params = {
        "staple":  (4.5, 0.70),   # mean ~₹90, lower range
        "regular": (5.0, 0.75),   # mean ~₹148
        "premium": (5.8, 0.80),   # mean ~₹330
    }
    prices = np.array([
        float(np.clip(
            rng.lognormal(*price_params[ct]),
            15.0, 2000.0
        ).round(2))
        for ct in cat_types
    ])

    return pd.DataFrame({
        "category_type": cat_types,
        "quantity":      quantities.astype(str),  # discrete
        "unit_price_inr":prices,
    })
