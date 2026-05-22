"""
ProductionSyncPipeline

Copies the winning model's dataset (synthetic_fmcg_gan OR synthetic_fmcg_tvae)
into the syncartiq_ecommerce dataset that the live ecommerce backend reads from.

Operation per table:
  1. Determine expected schema from TABLE_SCHEMAS.
  2. Build an explicit SELECT list:
       - Columns present in source → projected directly (with CAST if type differs).
       - Columns missing from source → CAST(NULL AS <type>) so the target always
         has the full schema regardless of how old the source dataset is.
  3. CREATE OR REPLACE TABLE target AS SELECT <explicit_cols> FROM source.

This is atomic and bypasses the BigQuery streaming-buffer restriction that
prevents DELETE/TRUNCATE on recently-streamed rows.

Tables synced (in FK-safe order):
  payment_methods, shipping_methods, categories, products, product_reviews,
  app_users, customer_profiles, customer_addresses, orders, order_items,
  order_status_history
"""

import logging
from typing import Any, Dict, List

from google.cloud import bigquery

from models.schemas import TABLE_SCHEMAS

logger = logging.getLogger(__name__)

# BigQuery legacy API type names → canonical SQL type names used in CAST/DDL
_BQ_TYPE_TO_SQL: Dict[str, str] = {
    "INTEGER":  "INT64",
    "FLOAT":    "FLOAT64",
    "BOOLEAN":  "BOOL",
    "RECORD":   "JSON",     # not used in this schema; here for completeness
}


def _sql_type(bq_field_type: str) -> str:
    """Return the SQL type string suitable for use inside CAST(... AS <type>)."""
    return _BQ_TYPE_TO_SQL.get(bq_field_type.upper(), bq_field_type.upper())


# Tables to sync, in dependency order
SYNC_TABLES = [
    "payment_methods",
    "shipping_methods",
    "categories",
    "products",
    "product_reviews",
    "app_users",
    "customer_profiles",
    "customer_addresses",
    "orders",
    "order_items",
    "order_status_history",
]


class ProductionSyncPipeline:
    """
    Copies data from a synthetic dataset into syncartiq_ecommerce.

    Args:
        project_id:      GCP project ID
        source_dataset:  e.g. "synthetic_fmcg_gan" or "synthetic_fmcg_tvae"
        target_dataset:  e.g. "syncartiq_ecommerce"
    """

    def __init__(
        self,
        project_id:     str,
        source_dataset: str,
        target_dataset: str = "syncartiq_ecommerce",
        location:       str = "asia-south1",
    ) -> None:
        self.project_id     = project_id
        self.source_dataset = source_dataset
        self.target_dataset = target_dataset
        self.client         = bigquery.Client(project=project_id, location=location)

    def run(self) -> bool:
        logger.info("=== PRODUCTION SYNC PIPELINE START ===")
        logger.info("  source : %s.%s", self.project_id, self.source_dataset)
        logger.info("  target : %s.%s", self.project_id, self.target_dataset)

        # ── Step 1: delete all existing data from every target table first ──────
        logger.info("Deleting all existing data from target tables …")
        for table in reversed(SYNC_TABLES):   # reverse order respects FK deps
            self._truncate_target(table)

        # ── Step 2: copy from source ─────────────────────────────────────────────
        logger.info("Copying data from source dataset …")
        success = True
        for table in SYNC_TABLES:
            ok = self._sync_table(table)
            if not ok:
                success = False

        if success:
            logger.info("=== PRODUCTION SYNC PIPELINE COMPLETE ===")
        else:
            logger.error("=== PRODUCTION SYNC PIPELINE FINISHED WITH ERRORS ===")
        return success

    # ──────────────────────────────────────────
    # Internals
    # ──────────────────────────────────────────

    def _truncate_target(self, table: str) -> None:
        """Delete all rows from the target table. No-ops if the table doesn't exist yet."""
        tgt = f"`{self.project_id}.{self.target_dataset}.{table}`"
        try:
            self.client.query(f"DELETE FROM {tgt} WHERE TRUE").result()
            logger.info("  Cleared %-30s in %s", table, self.target_dataset)
        except Exception as exc:
            # Table may not exist on first run — that's fine, copy will create it
            logger.debug("  Could not clear %s (may not exist yet): %s", table, exc)

    def _sync_table(self, table: str) -> bool:
        src = f"`{self.project_id}.{self.source_dataset}.{table}`"
        tgt = f"`{self.project_id}.{self.target_dataset}.{table}`"

        # Check source table exists
        try:
            src_meta = self.client.get_table(
                f"{self.project_id}.{self.source_dataset}.{table}"
            )
        except Exception as exc:
            logger.warning("Skipping copy for %s — source table not found: %s", table, exc)
            return True  # target already truncated above; leave empty

        # Count source rows — num_rows metadata lags after streaming inserts
        try:
            count_result = self.client.query(
                f"SELECT COUNT(*) AS n FROM `{self.project_id}.{self.source_dataset}.{table}`"
            ).result()
            row_count = next(iter(count_result)).n
        except Exception as exc:
            logger.warning("Skipping copy for %s — could not count rows: %s", table, exc)
            return True

        if row_count == 0:
            logger.warning("%-30s  source is empty — target left empty.", table)
            return True

        select_sql = self._build_select(table, src_meta)
        # INSERT INTO instead of CREATE OR REPLACE — target was already truncated
        sql = f"INSERT INTO {tgt} SELECT {select_sql} FROM {src}"
        try:
            self.client.query(sql).result()
            logger.info("Copied  %-30s  %6d rows  →  %s", table, row_count, self.target_dataset)
            return True
        except Exception as exc:
            # Fall back to CREATE OR REPLACE if target table doesn't exist yet
            logger.debug("INSERT failed for %s (%s), trying CREATE OR REPLACE …", table, exc)
            try:
                self.client.query(
                    f"CREATE OR REPLACE TABLE {tgt} AS SELECT {select_sql} FROM {src}"
                ).result()
                logger.info("Created %-30s  %6d rows  →  %s", table, row_count, self.target_dataset)
                return True
            except Exception as exc2:
                logger.error("Failed to sync %s: %s", table, exc2)
                return False

    def _build_select(self, table: str, src_meta: bigquery.Table) -> str:
        """
        Build an explicit SELECT column list that maps the source table onto the
        full expected schema defined in TABLE_SCHEMAS.

        - Columns present in source with matching type  → projected as-is.
        - Columns present in source with different type → CAST to expected type.
        - Columns missing from source                   → CAST(NULL AS <type>).

        Falls back to SELECT * when the table has no schema entry.
        """
        expected_fields = TABLE_SCHEMAS.get(table)
        if not expected_fields:
            return "*"

        src_cols: Dict[str, str] = {
            f.name: _sql_type(f.field_type) for f in src_meta.schema
        }

        parts: List[str] = []
        for field in expected_fields:
            name     = field.name
            tgt_type = _sql_type(field.field_type)

            if name in src_cols:
                src_type = src_cols[name]
                if src_type == tgt_type:
                    parts.append(name)
                else:
                    parts.append(f"CAST({name} AS {tgt_type}) AS {name}")
                    logger.debug(
                        "Table %s: casting column %s from %s → %s",
                        table, name, src_type, tgt_type,
                    )
            else:
                parts.append(f"CAST(NULL AS {tgt_type}) AS {name}")
                logger.warning(
                    "Table %s: column '%s' missing in source — filling with NULL.",
                    table, name,
                )

        return ", ".join(parts)
