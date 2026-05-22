"""
CatalogPipeline — model-agnostic catalog generation.

Steps:
  1. Seed reference tables: payment_methods, shipping_methods
  2. Build the category tree (static topology)
  3. Train / load model for 'products', sample num_products rows
  4. Postprocess raw rows → Product dataclass instances (incl. avg_usage_days)
  5. Train / load model for 'reviews', sample ~avg_reviews × num_products rows
  6. Postprocess raw rows → ProductReview dataclass instances
  7. Update product average_rating / review_count
  8. Validate catalog
  9. Load into the target BigQuery dataset

The generative model (CTGAN or TVAE) is injected via the *trainer* parameter,
keeping this pipeline model-agnostic.
"""

import logging
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List

from generators.catalog_generator import CatalogGenerator
from loaders.bigquery_loader import BigQueryLoader
from models.schemas import PaymentMethod, ShippingMethod
from postprocessors.catalog_postprocessor import CatalogPostprocessor
from trainers.base_trainer import BaseTrainer
from utils.helpers import dataclass_to_bq_row
from validators.data_validator import DataValidator

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────
# Reference data — must match order_postprocessor codes
# ─────────────────────────────────────────────────

_NOW = datetime.utcnow()

PAYMENT_METHOD_SEED: List[PaymentMethod] = [
    PaymentMethod("UPI",         "UPI",                      "Pay via UPI apps like GPay, PhonePe, Paytm", True, 1, _NOW, _NOW),
    PaymentMethod("CREDIT_CARD", "Credit Card",              "Visa / Mastercard / RuPay credit card",      True, 2, _NOW, _NOW),
    PaymentMethod("DEBIT_CARD",  "Debit Card",               "Visa / Mastercard / RuPay debit card",       True, 3, _NOW, _NOW),
    PaymentMethod("NET_BANKING", "Net Banking",              "Internet banking via your bank portal",      True, 4, _NOW, _NOW),
    PaymentMethod("COD",         "Cash on Delivery",         "Pay in cash when your order arrives",        True, 5, _NOW, _NOW),
    PaymentMethod("WALLET",      "Digital Wallet",           "Paytm Wallet / Amazon Pay / MobiKwik",       True, 6, _NOW, _NOW),
]

SHIPPING_METHOD_SEED: List[ShippingMethod] = [
    ShippingMethod("STANDARD", "Standard Delivery",   "Standard shipping via courier partners", "5–7 business days", 50.0,  True, 1, _NOW, _NOW),
    ShippingMethod("EXPRESS",  "Express Delivery",    "Express same-state shipping",            "2–3 business days", 100.0, True, 2, _NOW, _NOW),
    ShippingMethod("SAME_DAY", "Same Day Delivery",   "Order before 12 PM for same-day delivery","Today by 9 PM",   150.0, True, 3, _NOW, _NOW),
]


class CatalogPipeline:
    def __init__(
        self,
        config:    Dict[str, Any],
        bq_loader: BigQueryLoader,
        trainer:   BaseTrainer,
    ) -> None:
        self.config = config
        self.bq     = bq_loader
        self.trainer       = trainer
        self.generator     = CatalogGenerator(config, self.trainer)
        self.postprocessor = CatalogPostprocessor(seed=config["seed"])
        self.validator     = DataValidator()

    def run(self) -> bool:
        model_name = type(self.trainer).__name__
        pipeline_start = time.time()
        logger.info("=== CATALOG PIPELINE [%s] START ===", model_name)

        # ── Step 1: Reference tables ───────────
        logger.info("[1/9] Seeding reference tables (payment & shipping methods) …")
        t = time.time()
        self.bq.ensure_dataset()
        for table in ("payment_methods", "shipping_methods"):
            self.bq.drop_and_recreate_table(table)
        self._load(PAYMENT_METHOD_SEED, "payment_methods")
        self._load(SHIPPING_METHOD_SEED, "shipping_methods")
        logger.info("[1/9] Done in %.1f s", time.time() - t)

        # ── Step 2: Categories ─────────────────
        logger.info("[2/9] Building category tree …")
        t = time.time()
        categories = self.postprocessor.build_categories()
        logger.info("[2/9] %d categories built in %.1f s", len(categories), time.time() - t)

        # ── Step 3: Generate raw products ──────
        logger.info("[3/9] Training / loading %s model for products …", model_name)
        t = time.time()
        raw_products = self.generator.generate_products_raw()
        logger.info("[3/9] Raw product rows ready in %.1f s", time.time() - t)

        # ── Step 4: Postprocess products ───────
        logger.info("[4/9] Postprocessing %d product rows (image resolution included) …", len(raw_products))
        t = time.time()
        products = self.postprocessor.build_products(raw_products)
        logger.info("[4/9] %d products assembled in %.1f s", len(products), time.time() - t)

        # ── Step 5: Generate raw reviews ───────
        total_reviews = self.generator.estimate_total_reviews(actual_product_count=len(products))
        logger.info("[5/9] Training / loading %s model for reviews (~%d rows) …", model_name, total_reviews)
        t = time.time()
        raw_reviews = self.generator.generate_reviews_raw(total_reviews)
        logger.info("[5/9] Raw review rows ready in %.1f s", time.time() - t)

        # ── Step 6: Postprocess reviews ────────
        logger.info("[6/9] Postprocessing %d review rows …", len(raw_reviews))
        t = time.time()
        reviews = self.postprocessor.build_reviews(
            raw_reviews, products,
            app_users = [],
            min_rev   = self.config["min_reviews"],
            max_rev   = self.config["max_reviews"],
        )
        logger.info("[6/9] %d reviews assembled in %.1f s", len(reviews), time.time() - t)

        # ── Step 7: Update product stats ───────
        logger.info("[7/9] Updating product ratings …")
        self.postprocessor.update_product_ratings(products, reviews)
        logger.info("[7/9] Done")

        # ── Step 8: Validate ───────────────────
        logger.info("[8/9] Validating catalog …")
        t = time.time()
        if not self.validator.validate_catalog(categories, products, reviews):
            logger.error("Catalog validation FAILED. Aborting.")
            return False
        logger.info("[8/9] Validation passed in %.1f s", time.time() - t)

        # ── Step 9: Load to BigQuery ───────────
        logger.info("[9/9] Loading to BigQuery …")
        t = time.time()
        # Always recreate catalog tables — they are fully regenerated each run,
        # so appending to existing data would produce duplicate/stale products.
        for table in ("categories", "products", "product_reviews"):
            self.bq.drop_and_recreate_table(table)
        self._load(categories, "categories")
        self._load(products,   "products")
        self._load(reviews,    "product_reviews")
        logger.info("[9/9] BigQuery load complete in %.1f s", time.time() - t)

        total_elapsed = time.time() - pipeline_start
        logger.info(
            "=== CATALOG PIPELINE [%s] COMPLETE — total %.1f s ===",
            model_name, total_elapsed,
        )
        return True

    def _load(self, records: list, table_name: str) -> None:
        errors = self.bq.load_rows(table_name, [dataclass_to_bq_row(r) for r in records])
        if errors:
            logger.error("Errors loading '%s': %s", table_name, errors[:3])
