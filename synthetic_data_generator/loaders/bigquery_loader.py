"""BigQueryLoader — writes to a parameterised BigQuery dataset.

The dataset_id is passed at construction time, allowing the same loader class
to target synthetic_fmcg_gan, synthetic_fmcg_tvae, or syncartiq_ecommerce
depending on which model / mode is running.
"""

import logging
import os
from typing import Any, Dict, List, Optional

from google.api_core.exceptions import NotFound
from google.cloud import bigquery

from models.schemas import TABLE_SCHEMAS, Product

logger = logging.getLogger(__name__)

DEFAULT_DATASET_ID = os.getenv("BQ_DATASET", "syncartiq_ecommerce")
DEFAULT_LOCATION   = os.getenv("BQ_LOCATION", "asia-south1")


def _parse_numeric(value: Any, default: float = 0.0) -> float:
    """Convert a value to float, stripping any non-numeric trailing characters (e.g. '100ml' → 100.0)."""
    if value is None:
        return default
    import re
    m = re.match(r"^\s*([0-9]*\.?[0-9]+)", str(value))
    return float(m.group(1)) if m else default
DEFAULT_BATCH_SIZE = 1_000


class BigQueryLoader:
    def __init__(
        self,
        project_id: str,
        dataset_id: str = DEFAULT_DATASET_ID,
        location: str = DEFAULT_LOCATION,
    ) -> None:
        self.project_id  = project_id
        self.dataset_id  = dataset_id
        self.location    = location
        self.client      = bigquery.Client(project=project_id, location=location)
        self.dataset_ref = f"{project_id}.{dataset_id}"

    # ──────────────────────────────────────────────
    # Dataset / table lifecycle
    # ──────────────────────────────────────────────

    def ensure_dataset(self) -> None:
        try:
            self.client.get_dataset(self.dataset_ref)
            logger.info("Dataset %s already exists.", self.dataset_ref)
        except NotFound:
            ds          = bigquery.Dataset(self.dataset_ref)
            ds.location = self.location
            self.client.create_dataset(ds, timeout=30)
            logger.info("Created dataset %s.", self.dataset_ref)

    def ensure_table(self, table_name: str) -> None:
        table_ref = f"{self.dataset_ref}.{table_name}"
        schema    = TABLE_SCHEMAS[table_name]
        try:
            self.client.get_table(table_ref)
        except NotFound:
            self.client.create_table(bigquery.Table(table_ref, schema=schema), timeout=30)
            logger.info("Created table %s.", table_ref)

    def ensure_all_tables(self) -> None:
        for t in TABLE_SCHEMAS:
            self.ensure_table(t)

    def drop_and_recreate_table(self, table_name: str) -> None:
        """Delete and recreate — bypasses the streaming-buffer TRUNCATE restriction."""
        table_ref = f"{self.dataset_ref}.{table_name}"
        schema    = TABLE_SCHEMAS[table_name]
        self.client.delete_table(table_ref, not_found_ok=True)
        logger.info("Dropped table %s.", table_ref)
        self.client.create_table(bigquery.Table(table_ref, schema=schema), timeout=30)
        logger.info("Recreated table %s.", table_ref)

    def truncate_table(self, table_name: str) -> None:
        """Truncate via DML — may fail within ~90 min of streaming inserts."""
        self.client.query(
            f"TRUNCATE TABLE `{self.dataset_ref}.{table_name}`"
        ).result()
        logger.info("Truncated %s.%s.", self.dataset_ref, table_name)

    def table_exists(self, table_name: str) -> bool:
        try:
            self.client.get_table(f"{self.dataset_ref}.{table_name}")
            return True
        except NotFound:
            return False

    def row_count(self, table_name: str) -> Optional[int]:
        try:
            return self.client.get_table(
                f"{self.dataset_ref}.{table_name}"
            ).num_rows
        except NotFound:
            return None

    # ──────────────────────────────────────────────
    # Data loading
    # ──────────────────────────────────────────────

    def load_rows(
        self,
        table_name: str,
        rows:       List[Dict[str, Any]],
        batch_size: int = DEFAULT_BATCH_SIZE,  # unused; kept for API compatibility
    ) -> List[Dict]:
        if not rows:
            logger.warning("load_rows: 0 rows for '%s'. Skipping.", table_name)
            return []

        import json as _json

        table_ref = f"{self.dataset_ref}.{table_name}"
        schema    = TABLE_SCHEMAS[table_name]

        # Normalize non-JSON-serializable values (datetime → ISO string, etc.)
        normalized = _json.loads(_json.dumps(rows, default=str))

        job_config = bigquery.LoadJobConfig(
            schema=schema,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        )

        job = self.client.load_table_from_json(normalized, table_ref, job_config=job_config)
        try:
            job.result()
        except Exception as exc:
            logger.error("BQ load job failed for '%s': %s", table_name, exc)
            return [{"error": str(exc)}]

        if job.errors:
            logger.error("BQ load errors for '%s': %s", table_name, job.errors[:3])
            return job.errors

        logger.info("Loaded %d rows → %s.", len(rows), table_ref)
        return []

    # ──────────────────────────────────────────────
    # Data reading
    # ──────────────────────────────────────────────

    def query(self, sql: str) -> List[Dict[str, Any]]:
        return [dict(row) for row in self.client.query(sql).result()]

    def fetch_products(self) -> List[Product]:
        rows = self.query(f"SELECT * FROM `{self.dataset_ref}.products`")
        products = [
            Product(
                product_id          = r["product_id"],
                product_code        = r.get("product_code", ""),
                sku                 = r.get("sku", ""),
                product_name        = r["product_name"],
                product_slug        = r.get("product_slug", ""),
                product_description = r.get("product_description", ""),
                short_description   = r.get("short_description", ""),
                product_image       = r.get("product_image", ""),
                brand_name          = r.get("brand_name", ""),
                brand_code          = r.get("brand_code", ""),
                category_id         = r.get("category_id", ""),
                price_inr           = float(r.get("price_inr") or 0),
                mrp_inr             = float(r.get("mrp_inr") or 0),
                currency_code       = r.get("currency_code", "INR"),
                stock_status        = r.get("stock_status", "in_stock"),
                stock_value         = int(r.get("stock_value") or 0),
                package_unit        = r.get("package_unit", "Weight"),
                package_value       = _parse_numeric(r.get("package_value"), default=1.0),
                unit_display_label  = r.get("unit_display_label", ""),
                avg_usage_days      = int(r.get("avg_usage_days") or 30),
                average_rating      = float(r.get("average_rating") or 0),
                review_count        = int(r.get("review_count") or 0),
                is_active           = bool(r.get("is_active", True)),
                is_searchable       = bool(r.get("is_searchable", True)),
                is_featured         = bool(r.get("is_featured", False)),
                meta_title          = r.get("meta_title", ""),
                meta_description    = r.get("meta_description", ""),
                created_at          = r.get("created_at"),
                updated_at          = r.get("updated_at"),
            )
            for r in rows
        ]
        logger.info("Fetched %d products from %s.", len(products), self.dataset_ref)
        return products
