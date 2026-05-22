from __future__ import annotations

import logging
from typing import List, Optional

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository

logger = logging.getLogger(__name__)


class CheckoutRepository(BaseRepository):
    def __init__(self, client: bigquery.Client):
        super().__init__(client)

    _SESSION_TIMESTAMP_FIELDS = {"started_at", "completed_at", "created_at", "updated_at"}

    def create_session(self, row: dict) -> None:
        self._dml_insert("checkout_sessions", row, {f: "TIMESTAMP" for f in self._SESSION_TIMESTAMP_FIELDS})

    def find_session(self, session_id: str) -> Optional[dict]:
        query = f"""
            SELECT * FROM {self._table("checkout_sessions")}
            WHERE checkout_session_id = @session_id
            LIMIT 1
        """
        params = [bigquery.ScalarQueryParameter("session_id", "STRING", session_id)]
        rows = self._run_query(query, params)
        return rows[0] if rows else None

    def update_session(self, session_id: str, updates: dict) -> None:
        if not updates:
            return
        # Build parameterized SET clauses
        set_parts = []
        params = [bigquery.ScalarQueryParameter("session_id", "STRING", session_id)]
        for k, v in updates.items():
            param_name = f"p_{k}"
            set_parts.append(f"{k} = @{param_name}")
            if isinstance(v, float):
                params.append(bigquery.ScalarQueryParameter(param_name, "FLOAT64", v))
            elif isinstance(v, bool):
                params.append(bigquery.ScalarQueryParameter(param_name, "BOOL", v))
            else:
                params.append(bigquery.ScalarQueryParameter(param_name, "STRING", str(v) if v is not None else None))
        query = f"""
            UPDATE {self._table("checkout_sessions")}
            SET {', '.join(set_parts)}
            WHERE checkout_session_id = @session_id
        """
        self._run_dml(query, params)

    def find_shipping_method(self, code: str) -> Optional[dict]:
        query = f"""
            SELECT * FROM {self._table("shipping_methods")}
            WHERE shipping_method_code = @code AND is_active = TRUE
            LIMIT 1
        """
        params = [bigquery.ScalarQueryParameter("code", "STRING", code)]
        rows = self._run_query(query, params)
        return rows[0] if rows else None

    def list_shipping_methods(self) -> List[dict]:
        query = f"""
            SELECT * FROM {self._table("shipping_methods")}
            WHERE is_active = TRUE
            ORDER BY sort_order ASC
        """
        return self._run_query(query, [])

    def find_payment_method(self, code: str) -> Optional[dict]:
        query = f"""
            SELECT * FROM {self._table("payment_methods")}
            WHERE payment_method_code = @code AND is_active = TRUE
            LIMIT 1
        """
        params = [bigquery.ScalarQueryParameter("code", "STRING", code)]
        rows = self._run_query(query, params)
        return rows[0] if rows else None

    def list_payment_methods(self) -> List[dict]:
        query = f"""
            SELECT * FROM {self._table("payment_methods")}
            WHERE is_active = TRUE
            ORDER BY sort_order ASC
        """
        return self._run_query(query, [])
