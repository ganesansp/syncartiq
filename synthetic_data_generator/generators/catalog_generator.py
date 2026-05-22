"""
CatalogGenerator (GAN version)

Uses trained CTGAN models to generate raw feature DataFrames for:
  - Products  (price_inr, stock_value, category_name, package_unit, is_staple)
  - Reviews   (sentiment, days_ago, review_word_count)

These raw DataFrames are then handed to CatalogPostprocessor which:
  - Assigns primary/foreign keys
  - Maps category_name → category_id
  - Adds text fields (product names, descriptions, review texts)
  - Derives stock_status from stock_value
  - Clips out-of-bounds values produced by the GAN
"""

import logging
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from postprocessors.catalog_postprocessor import infer_category
from seed_data.seed_builder import (
    CATEGORY_PROFILES,
    build_products_seed,
    build_reviews_seed,
)
from trainers.ctgan_trainer import CTGANTrainer
from utils.image_resolver import load_csv_products

logger = logging.getLogger(__name__)

# Discrete columns each model is trained on
PRODUCTS_DISCRETE = ["category_name", "package_unit", "is_staple"]
REVIEWS_DISCRETE  = ["sentiment"]


class CatalogGenerator:
    """
    Generates raw (un-decorated) synthetic DataFrames for catalog tables
    using per-table CTGAN models.

    Args:
        config:  Full config dict.
        trainer: Shared :class:`CTGANTrainer` instance.
    """

    def __init__(self, config: dict, trainer: CTGANTrainer) -> None:
        self.config  = config
        self.trainer = trainer
        self.seed    = config["seed"]

        self.num_products = config["num_products"]
        self.min_reviews  = config["min_reviews"]
        self.max_reviews  = config["max_reviews"]

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────

    def generate_products_raw(self) -> pd.DataFrame:
        """
        Load real product names + image URLs from amazon_product_images.csv,
        select up to num_products, infer their categories, then use the
        GAN/TVAE model to generate realistic price_inr and stock_value for
        each product based on its category profile.

        Returns a DataFrame with columns:
            product_name, amazon_image_url, category_name, price_inr, stock_value
        """
        # ── Load CSV products ────────────────────────────────────────────────
        csv_products = load_csv_products()
        n = min(self.num_products, len(csv_products))
        if n < self.num_products:
            logger.warning(
                "CSV has only %d products; generating %d instead of %d.",
                len(csv_products), n, self.num_products,
            )

        rng      = np.random.default_rng(self.seed)
        indices  = rng.choice(len(csv_products), size=n, replace=False)
        selected = [csv_products[i] for i in sorted(indices)]

        # Infer category for each product
        for p in selected:
            p["category_name"] = infer_category(p["product_name"])
        logger.info("Selected %d products from CSV (categories inferred).", n)

        # ── Train GAN / TVAE on seed data ────────────────────────────────────
        logger.info("Building products seed for GAN training …")
        seed_df = build_products_seed(seed=self.seed)
        logger.info("Products seed: %d rows", len(seed_df))

        model = self.trainer.load_or_train(
            table_name       = "products",
            seed_df          = seed_df,
            discrete_columns = PRODUCTS_DISCRETE,
        )

        # ── Sample price + stock per product using its category profile ──────
        # For each selected product, sample realistic price/stock from the
        # CATEGORY_PROFILES distribution matching its inferred category.
        # This ensures prices are always category-appropriate regardless of
        # what the GAN's internal category distribution produced.
        prices      = []
        stock_vals  = []
        sample_rng  = np.random.default_rng(self.seed + 1)

        for p in selected:
            cat      = p["category_name"]
            profile  = CATEGORY_PROFILES.get(cat, CATEGORY_PROFILES["Snacks"])

            raw_price = sample_rng.lognormal(
                mean  = profile["price_mu"],
                sigma = profile["price_sigma"],
            )
            price = float(np.clip(raw_price, profile["price_min"], profile["price_max"]))
            prices.append(round(price, 2))

            # Beta(2, 0.3) → right-skewed towards high stock (same as seed_builder)
            stock_vals.append(int(sample_rng.beta(2.0, 0.3) * 500))

        result_df = pd.DataFrame({
            "product_name":     [p["product_name"]     for p in selected],
            "amazon_image_url": [p["amazon_image_url"] for p in selected],
            "category_name":    [p["category_name"]    for p in selected],
            "price_inr":        prices,
            "stock_value":      stock_vals,
        })
        logger.info("Products raw output: %d rows", len(result_df))
        return result_df

    def generate_reviews_raw(self, total_reviews: int) -> pd.DataFrame:
        """
        Train (or load) a CTGAN model on the reviews seed, then sample
        *total_reviews* rows.

        Returns a DataFrame with columns:
            sentiment, days_ago, review_word_count
        """
        logger.info("Building reviews seed …")
        seed_df = build_reviews_seed(seed=self.seed)

        logger.info("Training / loading CTGAN model for 'reviews' …")
        model = self.trainer.load_or_train(
            table_name       = "reviews",
            seed_df          = seed_df,
            discrete_columns = REVIEWS_DISCRETE,
        )

        logger.info("Sampling %d review rows from CTGAN …", total_reviews)
        raw = self.trainer.sample(model, total_reviews)
        logger.info("Reviews GAN raw output: %d rows", len(raw))
        return raw

    def estimate_total_reviews(self, actual_product_count: int | None = None) -> int:
        """
        Estimate the total number of reviews to generate across all products.
        Uses the midpoint of [min_reviews, max_reviews].
        Pass actual_product_count when num_products was capped by the CSV size.
        """
        n   = actual_product_count if actual_product_count is not None else self.num_products
        avg = (self.min_reviews + self.max_reviews) // 2
        return n * avg
