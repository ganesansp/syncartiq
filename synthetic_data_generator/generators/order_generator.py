"""
OrderGenerator (GAN version)

Uses trained CTGAN models to generate raw feature DataFrames for:
  - Customers   (gender, city_tier, account_age_days)
  - Orders      (payment_method, delivery_method, order_status,
                 order_month, n_items, subtotal_amount)
  - Order Items (category_type, quantity, unit_price_inr)

These raw DataFrames are then handed to OrderPostprocessor which:
  - Assigns primary/foreign keys
  - Generates names, emails, phones, addresses
  - Constructs order_date from order_month + account_age
  - Derives tax_amount, shipping_amount, total_amount
  - Ensures all FK references (customer_id, product_id, etc.) are valid
  - Clips/snaps out-of-range GAN outputs
"""

import logging
from typing import Dict

import pandas as pd

from seed_data.seed_builder import (
    build_customers_seed,
    build_orders_seed,
    build_order_items_seed,
)
from trainers.ctgan_trainer import CTGANTrainer

logger = logging.getLogger(__name__)

# Discrete columns per model
CUSTOMERS_DISCRETE   = ["gender", "city_tier"]
ORDERS_DISCRETE      = ["payment_method", "delivery_method",
                         "order_status", "order_month", "n_items"]
ORDER_ITEMS_DISCRETE = ["category_type", "quantity"]


class OrderGenerator:
    """
    Generates raw (un-decorated) synthetic DataFrames for order-history tables
    using per-table CTGAN models.

    Args:
        config:  Full config dict.
        trainer: Shared :class:`CTGANTrainer` instance.
    """

    def __init__(self, config: dict, trainer: CTGANTrainer) -> None:
        self.config  = config
        self.trainer = trainer
        self.seed    = config["seed"]

        self.num_customers = config["num_customers"]
        self.min_orders    = config["min_orders_per_customer"]
        self.max_orders    = config["max_orders_per_customer"]

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────

    def generate_customers_raw(self) -> pd.DataFrame:
        """
        Returns a DataFrame with columns:
            gender, city_tier, account_age_days
        """
        seed_df = build_customers_seed(seed=self.seed)
        logger.info("Customers seed: %d rows", len(seed_df))

        model = self.trainer.load_or_train(
            table_name       = "customers",
            seed_df          = seed_df,
            discrete_columns = CUSTOMERS_DISCRETE,
        )

        raw = self.trainer.sample(model, self.num_customers)
        logger.info("Customers GAN raw output: %d rows", len(raw))
        return raw

    def generate_orders_raw(self, total_orders: int) -> pd.DataFrame:
        """
        Returns a DataFrame with columns:
            payment_method, delivery_method, order_status,
            order_month, n_items, subtotal_amount
        """
        seed_df = build_orders_seed(seed=self.seed)
        logger.info("Orders seed: %d rows", len(seed_df))

        model = self.trainer.load_or_train(
            table_name       = "orders",
            seed_df          = seed_df,
            discrete_columns = ORDERS_DISCRETE,
        )

        raw = self.trainer.sample(model, total_orders)
        logger.info("Orders GAN raw output: %d rows", len(raw))
        return raw

    def generate_order_items_raw(self, total_items: int) -> pd.DataFrame:
        """
        Returns a DataFrame with columns:
            category_type, quantity, unit_price_inr
        """
        seed_df = build_order_items_seed(seed=self.seed)
        logger.info("Order items seed: %d rows", len(seed_df))

        model = self.trainer.load_or_train(
            table_name       = "order_items",
            seed_df          = seed_df,
            discrete_columns = ORDER_ITEMS_DISCRETE,
        )

        raw = self.trainer.sample(model, total_items)
        logger.info("Order items GAN raw output: %d rows", len(raw))
        return raw

    def estimate_total_orders(self) -> int:
        """Midpoint estimate of total orders across all customers."""
        avg = (self.min_orders + self.max_orders) // 2
        return self.num_customers * avg

    def estimate_total_items(self, total_orders: int) -> int:
        """Midpoint estimate of total items across all orders (avg 4 items/order)."""
        return total_orders * 4
