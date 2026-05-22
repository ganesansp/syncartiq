#!/usr/bin/env python3
"""
init_schema.py - Initialize BigQuery dataset and tables for syncartiq_ecommerce.

Usage:
    python init_schema.py

Environment variables required:
    BIGQUERY_PROJECT_ID  - GCP project ID
    BQ_DATASET           - BigQuery dataset name (default: syncartiq_ecommerce)
    GOOGLE_APPLICATION_CREDENTIALS - Path to service account JSON (optional if using ADC)
"""

import os
import sys

from dotenv import load_dotenv
from google.cloud import bigquery
from google.cloud.exceptions import Conflict

# Load .env if present (useful for local dev)
env_path = os.path.join(os.path.dirname(__file__), "..", "backend", ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)

PROJECT_ID = os.environ.get("BIGQUERY_PROJECT_ID", "")
DATASET_ID = os.environ.get("BQ_DATASET", "syncartiq_ecommerce")

if not PROJECT_ID:
    print("ERROR: BIGQUERY_PROJECT_ID environment variable is not set.")
    sys.exit(1)

SCHEMA_DIR      = os.path.join(os.path.dirname(__file__), "schema")
MIGRATIONS_DIR  = os.path.join(os.path.dirname(__file__), "migrations")

TABLE_SQL_FILES = [
    "01_categories.sql",
    "02_products.sql",
    "03_product_reviews.sql",
    "04_app_users.sql",
    "05_customer_profiles.sql",
    "06_customer_addresses.sql",
    "07_carts.sql",
    "08_cart_items.sql",
    "09_checkout_sessions.sql",
    "10_payment_methods.sql",
    "11_shipping_methods.sql",
    "12_orders.sql",
    "13_order_items.sql",
    "14_order_status_history.sql",
]


def get_client() -> bigquery.Client:
    return bigquery.Client(project=PROJECT_ID)


def create_dataset(client: bigquery.Client) -> None:
    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = os.environ.get("BQ_LOCATION", "asia-south1")
    try:
        client.create_dataset(dataset_ref, timeout=30)
        print(f"  Created dataset: {PROJECT_ID}.{DATASET_ID}")
    except Conflict:
        print(f"  Dataset already exists: {PROJECT_ID}.{DATASET_ID}")


def execute_sql_file(client: bigquery.Client, filename: str) -> None:
    filepath = os.path.join(SCHEMA_DIR, filename)
    with open(filepath, "r") as f:
        sql = f.read()

    # Substitute placeholders
    sql = sql.replace("{project}", PROJECT_ID).replace("{dataset}", DATASET_ID)

    # BigQuery does not support multiple statements in a single query job
    # Split by semicolon and execute each statement individually
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    for stmt in statements:
        job = client.query(stmt)
        job.result()  # Wait for completion


def apply_migrations(client: bigquery.Client) -> None:
    if not os.path.isdir(MIGRATIONS_DIR):
        return
    migration_files = sorted(f for f in os.listdir(MIGRATIONS_DIR) if f.endswith(".sql"))
    if not migration_files:
        return
    for mf in migration_files:
        filepath = os.path.join(MIGRATIONS_DIR, mf)
        with open(filepath) as f:
            sql = f.read()
        sql = sql.replace("{project}", PROJECT_ID).replace("{dataset}", DATASET_ID)
        # Strip comment-only lines, then split by semicolon
        stripped_lines = [ln for ln in sql.splitlines() if not ln.strip().startswith("--")]
        sql_no_comments = "\n".join(stripped_lines)
        statements = [s.strip() for s in sql_no_comments.split(";") if s.strip()]
        for stmt in statements:
            print(f"  Applying {mf} ... ", end="", flush=True)
            try:
                job = client.query(stmt)
                job.result()
                print("OK")
            except Exception as exc:
                print(f"ERROR: {exc}")
                raise


def main() -> None:
    print(f"Initializing schema for project={PROJECT_ID} dataset={DATASET_ID}")
    print("=" * 60)

    client = get_client()

    print("\n[1/3] Creating dataset if not exists...")
    create_dataset(client)

    print("\n[2/3] Creating tables...")
    for i, sql_file in enumerate(TABLE_SQL_FILES, start=1):
        table_name = sql_file.replace(".sql", "").split("_", 1)[1]
        print(f"  [{i:02d}/{len(TABLE_SQL_FILES)}] {table_name} ... ", end="", flush=True)
        try:
            execute_sql_file(client, sql_file)
            print("OK")
        except Exception as exc:
            print(f"ERROR: {exc}")
            raise

    print("\n[3/3] Applying migrations...")
    apply_migrations(client)

    print("\nSchema initialization complete.")


if __name__ == "__main__":
    main()
