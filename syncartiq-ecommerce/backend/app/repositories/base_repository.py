from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from google.cloud import bigquery

from app.config import settings

logger = logging.getLogger(__name__)


class BaseRepository:
    """Base class providing common BigQuery helpers."""

    def __init__(self, client: bigquery.Client) -> None:
        self.client = client
        self.project = settings.BIGQUERY_PROJECT_ID or client.project
        self.dataset = settings.BQ_DATASET

    def _table(self, table_name: str) -> str:
        """Return fully-qualified table identifier."""
        return f"`{self.project}.{self.dataset}.{table_name}`"

    def _run_query(
        self,
        query: str,
        params: Optional[List[bigquery.ScalarQueryParameter]] = None,
    ) -> List[Dict[str, Any]]:
        """Execute a parameterized SELECT query and return rows as list of dicts."""
        job_config = bigquery.QueryJobConfig()
        if params:
            job_config.query_parameters = params

        try:
            job = self.client.query(query, job_config=job_config)
            result = job.result()
            return [self._normalize_row(dict(row)) for row in result]
        except Exception as exc:
            logger.error("BigQuery query error: %s\nQuery: %s", exc, query)
            raise

    def _run_dml(
        self,
        query: str,
        params: Optional[List[bigquery.ScalarQueryParameter]] = None,
    ) -> None:
        """Execute a parameterized DML statement (UPDATE / DELETE)."""
        job_config = bigquery.QueryJobConfig()
        if params:
            job_config.query_parameters = params

        try:
            job = self.client.query(query, job_config=job_config)
            job.result()
        except Exception as exc:
            logger.error("BigQuery DML error: %s\nQuery: %s", exc, query)
            raise

    def _insert_rows(self, table_name: str, rows: List[Dict[str, Any]]) -> None:
        """Insert rows using streaming insert (insert_rows_json)."""
        table_ref = f"{self.project}.{self.dataset}.{table_name}"
        errors = self.client.insert_rows_json(table_ref, rows)
        if errors:
            logger.error("BigQuery insert errors for %s: %s", table_name, errors)
            raise RuntimeError(f"BigQuery insert failed: {errors}")

    def _dml_insert(
        self,
        table_name: str,
        row: Dict[str, Any],
        type_overrides: Optional[Dict[str, str]] = None,
    ) -> None:
        """Insert a single row via DML INSERT statement.

        Unlike streaming insert, DML inserts are immediately visible to subsequent
        UPDATE/DELETE statements (no streaming buffer restriction).

        Args:
            table_name: Unqualified table name.
            row: Column→value mapping. None values become SQL NULL literals.
            type_overrides: Optional column→BigQuery type overrides for columns
                whose Python type alone is ambiguous (e.g. TIMESTAMP stored as str).
        """
        if type_overrides is None:
            type_overrides = {}

        columns = list(row.keys())
        value_parts: List[str] = []
        params: List[bigquery.ScalarQueryParameter] = []

        for col in columns:
            val = row[col]
            if val is None:
                value_parts.append("NULL")
            else:
                param_name = f"p_{col}"
                bq_type = type_overrides.get(col) or self._infer_bq_type(val)
                value_parts.append(f"@{param_name}")
                params.append(bigquery.ScalarQueryParameter(param_name, bq_type, val))

        cols_str = ", ".join(columns)
        vals_str = ", ".join(value_parts)
        query = f"INSERT INTO {self._table(table_name)} ({cols_str}) VALUES ({vals_str})"
        self._run_dml(query, params if params else None)

    @staticmethod
    def _infer_bq_type(val: Any) -> str:
        """Infer a BigQuery scalar type from a Python value."""
        if isinstance(val, bool):
            return "BOOL"
        if isinstance(val, int):
            return "INT64"
        if isinstance(val, float):
            return "FLOAT64"
        if isinstance(val, datetime):
            return "TIMESTAMP"
        return "STRING"

    @staticmethod
    def _now_iso() -> str:
        """Return current UTC time as ISO 8601 string for BigQuery TIMESTAMP columns."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")

    @staticmethod
    def _normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize a BigQuery result row so that datetime values are standard
        Python datetime objects with UTC timezone.

        BigQuery returns timestamps as datetime objects whose tzinfo str()
        representation produces '... UTC' (space, not +00:00), which Pydantic v2
        rejects with 'invalid timezone sign'. We replace them with proper
        timezone-aware datetimes.
        """
        for k, v in row.items():
            if isinstance(v, datetime):
                if v.tzinfo is None:
                    row[k] = v.replace(tzinfo=timezone.utc)
                else:
                    row[k] = v.astimezone(timezone.utc)
        return row

    @staticmethod
    def _row_to_dict(row: Any) -> Dict[str, Any]:
        """Convert a BigQuery Row to a plain dict."""
        return BaseRepository._normalize_row(dict(row))
