"""
OrderPipeline — GAN-based order/customer generation.

Steps:
  1. Fetch products from BigQuery (written by the catalog pipeline)
  2. Train / load GAN model for 'customers', sample num_customers rows
  3. Postprocess → AppUser + CustomerProfile + CustomerAddress instances
  4. Train / load GAN model for 'orders', sample total_orders rows
  5. Train / load GAN model for 'order_items', sample total_items rows
  6. Postprocess → Order + OrderItem + OrderStatusHistory instances
  7. Validate order history
  8. Always truncate and reload all order tables (prevents stale product references)
"""

import logging
from typing import Any, Dict

from generators.order_generator import OrderGenerator
from loaders.bigquery_loader import BigQueryLoader
from postprocessors.order_postprocessor import OrderPostprocessor
from trainers.base_trainer import BaseTrainer
from utils.helpers import dataclass_to_bq_row, get_seed_users
from validators.data_validator import DataValidator

logger = logging.getLogger(__name__)


class OrderPipeline:
    def __init__(
        self,
        config:    Dict[str, Any],
        bq_loader: BigQueryLoader,
        trainer:   BaseTrainer,
    ) -> None:
        self.config  = config
        self.bq      = bq_loader
        self.trainer   = trainer
        self.generator = OrderGenerator(config, self.trainer)
        self.validator = DataValidator()

    def run(self) -> bool:
        model_name = type(self.trainer).__name__
        logger.info("=== ORDER PIPELINE [%s] START ===", model_name)

        # ── Step 1: Fetch catalog products ─────
        if not self.bq.table_exists("products"):
            logger.error(
                "Products table missing. Run `python main.py --mode catalog` first."
            )
            return False

        products = self.bq.fetch_products()
        if not products:
            logger.error("No products in BigQuery. Run catalog pipeline first.")
            return False

        logger.info("Fetched %d catalog products.", len(products))

        # ── Step 2: Generate customer raw data ─
        logger.info("Generating customers via CTGAN …")
        raw_customers = self.generator.generate_customers_raw()

        postprocessor = OrderPostprocessor(
            products    = products,
            order_years = self.config["order_years"],
            seed        = self.config["seed"],
        )

        # ── Step 2a: Seed users (real email+password accounts) ──
        seed_user_defs = get_seed_users()
        if seed_user_defs:
            logger.info("Injecting %d seed user(s) from SEED_USERS …", len(seed_user_defs))
        seed_users, seed_profiles, seed_addresses = (
            postprocessor.build_seed_users_customers_addresses(seed_user_defs)
        )

        # ── Step 3: Postprocess generated users/customers/addresses ──
        gen_users, gen_profiles, gen_addresses = postprocessor.build_users_customers_addresses(raw_customers)

        # Merge: seed users first, then generated users
        app_users = seed_users + gen_users
        profiles  = seed_profiles + gen_profiles
        addresses = seed_addresses + gen_addresses

        logger.info(
            "%d app_users (%d seed + %d generated), %d customer_profiles, %d addresses built.",
            len(app_users), len(seed_users), len(gen_users), len(profiles), len(addresses),
        )

        # ── Step 4–5: Orders + Items raw ───────
        total_orders = self.generator.estimate_total_orders()
        logger.info("Generating ~%d orders via CTGAN …", total_orders)
        raw_orders = self.generator.generate_orders_raw(total_orders)

        total_items = self.generator.estimate_total_items(total_orders)
        logger.info("Generating ~%d order items via CTGAN …", total_items)
        raw_items = self.generator.generate_order_items_raw(total_items)

        # ── Step 6: Postprocess orders/items/history ──
        logger.info("Building orders, order items, and status history …")
        orders, order_items, status_history = postprocessor.build_orders_and_items(
            app_users     = app_users,
            profiles      = profiles,
            addresses     = addresses,
            raw_orders_df = raw_orders,
            raw_items_df  = raw_items,
            min_orders    = self.config["min_orders_per_customer"],
            max_orders    = self.config["max_orders_per_customer"],
        )
        logger.info(
            "%d orders, %d items, %d status-history rows built.",
            len(orders), len(order_items), len(status_history),
        )

        # ── Step 7: Validate ───────────────────
        logger.info("Validating order history …")
        product_ids = {p.product_id for p in products}
        if not self.validator.validate_orders(
            app_users, profiles, addresses, orders, order_items, product_ids
        ):
            logger.error("Order validation FAILED. Aborting.")
            return False

        # ── Step 8: Load to BigQuery ───────────
        # Always recreate order tables — they reference product_ids from the
        # current catalog run. Appending would leave stale references to old products.
        logger.info("Preparing BigQuery …")
        self.bq.ensure_dataset()

        tables = (
            "app_users", "customer_profiles", "customer_addresses",
            "orders", "order_items", "order_status_history",
        )
        for table in tables:
            self.bq.drop_and_recreate_table(table)

        self._load(app_users,      "app_users")
        self._load(profiles,       "customer_profiles")
        self._load(addresses,      "customer_addresses")
        self._load(orders,         "orders")
        self._load(order_items,    "order_items")
        self._load(status_history, "order_status_history")

        logger.info("=== ORDER PIPELINE (GAN) COMPLETE ===")
        return True

    def _load(self, records: list, table_name: str) -> None:
        errors = self.bq.load_rows(table_name, [dataclass_to_bq_row(r) for r in records])
        if errors:
            logger.error("Errors loading '%s': %s", table_name, errors[:3])
