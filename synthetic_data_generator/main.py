#!/usr/bin/env python3
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

"""
main.py — CLI entry point for the Synthetic Data Generator (GAN only).

Usage:
    python main.py --mode all          # generate catalog + orders
    python main.py --mode catalog      # catalog only (products, categories, reviews)
    python main.py --mode orders       # orders only (requires catalog to be done first)
    python main.py --mode all --retrain  # force GAN re-training
    python main.py --mode sync         # push GAN data → syncartiq_ecommerce
    python main.py --mode clean        # drop and recreate all tables

Environment variables:
    GOOGLE_CLOUD_PROJECT   GCP project ID
"""

import argparse
import logging
import sys

from utils.helpers import (
    get_project_id,
    load_config,
    load_models_config,
    setup_logging,
)

CLEAN_ORDER = [
    "order_status_history",
    "order_items",
    "orders",
    "customer_addresses",
    "customer_profiles",
    "app_users",
    "product_reviews",
    "products",
    "categories",
    "shipping_methods",
    "payment_methods",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthetic Data Generator — GAN",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--mode",
        choices=["catalog", "orders", "all", "clean", "sync"],
        required=True,
        help="Pipeline mode to run.",
    )
    parser.add_argument(
        "--config",
        default="config/config.json",
        help="Path to config JSON (default: config/config.json).",
    )
    parser.add_argument(
        "--models-config",
        default="config/models_config.json",
        help="Path to models config JSON (default: config/models_config.json).",
    )
    parser.add_argument(
        "--retrain",
        action="store_true",
        help="Force GAN model re-training even if cached models exist.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser.parse_args()


def _build_trainer(config: dict, retrain: bool):
    from trainers.ctgan_trainer import CTGANTrainer
    cfg = config.get("ctgan", {})
    if retrain:
        cfg["force_retrain"] = True
    return CTGANTrainer(cfg, global_seed=config["seed"])


def main() -> int:
    args   = parse_args()
    logger = setup_logging(getattr(logging, args.log_level))

    if args.mode == "sync":
        return _run_sync(args, logger)

    logger.info("Loading config from '%s' …", args.config)
    try:
        config = load_config(args.config)
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Config error: %s", exc)
        return 1

    try:
        project_id = get_project_id()
    except RuntimeError as exc:
        logger.error("%s", exc)
        return 1

    models_cfg = load_models_config(args.models_config)
    dataset_id = models_cfg["datasets"]["gan"]
    logger.info("GCP project : %s", project_id)
    logger.info("Dataset     : %s", dataset_id)

    from loaders.bigquery_loader import BigQueryLoader
    bq_loader = BigQueryLoader(project_id=project_id, dataset_id=dataset_id)
    trainer   = _build_trainer(config, args.retrain)

    if args.mode == "clean":
        logger.info("Cleaning tables in %s …", bq_loader.dataset_ref)
        for table in CLEAN_ORDER:
            if bq_loader.table_exists(table):
                try:
                    bq_loader.drop_and_recreate_table(table)
                except Exception as exc:
                    logger.warning("Could not clean '%s': %s", table, exc)
            else:
                logger.info("Table '%s' does not exist — skipping.", table)
        logger.info("Clean complete.")
        return 0

    exit_code = 0

    if args.mode in ("catalog", "all"):
        from pipelines.catalog_pipeline import CatalogPipeline
        pipeline = CatalogPipeline(config, bq_loader, trainer=trainer)
        if not pipeline.run():
            logger.error("Catalog pipeline FAILED.")
            exit_code = 1
            if args.mode == "all":
                logger.error("Aborting — order pipeline requires successful catalog run.")
                return exit_code

    if args.mode in ("orders", "all"):
        from pipelines.order_pipeline import OrderPipeline
        pipeline = OrderPipeline(config, bq_loader, trainer=trainer)
        if not pipeline.run():
            logger.error("Order pipeline FAILED.")
            exit_code = 1

    return exit_code


def _run_sync(args, logger) -> int:
    try:
        project_id = get_project_id()
    except RuntimeError as exc:
        logger.error("%s", exc)
        return 1

    models_cfg     = load_models_config(args.models_config)
    source_dataset = models_cfg["datasets"]["gan"]
    target_dataset = models_cfg["datasets"]["ecommerce"]

    logger.info("Syncing GAN data (%s → %s) …", source_dataset, target_dataset)
    from pipelines.production_sync_pipeline import ProductionSyncPipeline
    pipeline = ProductionSyncPipeline(project_id, source_dataset, target_dataset)
    return 0 if pipeline.run() else 1


if __name__ == "__main__":
    sys.exit(main())
