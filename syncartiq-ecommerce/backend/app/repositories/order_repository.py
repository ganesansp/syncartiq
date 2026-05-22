from __future__ import annotations

import logging
from typing import List, Optional, Tuple

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository

logger = logging.getLogger(__name__)


class OrderRepository(BaseRepository):
    def __init__(self, client: bigquery.Client):
        super().__init__(client)

    _ORDER_TIMESTAMP_FIELDS = {"order_date", "created_at", "updated_at"}

    def create_order(self, row: dict) -> None:
        self._dml_insert("orders", row, {f: "TIMESTAMP" for f in self._ORDER_TIMESTAMP_FIELDS})

    def create_order_item(self, row: dict) -> None:
        self._dml_insert("order_items", row, {"created_at": "TIMESTAMP", "updated_at": "TIMESTAMP"})

    def create_status_history(self, row: dict) -> None:
        self._dml_insert("order_status_history", row, {"changed_at": "TIMESTAMP"})

    def list_orders(self, user_id: str, page: int = 1, page_size: int = 10) -> Tuple[List[dict], int]:
        offset = (page - 1) * page_size
        count_query = f"""
            SELECT COUNT(*) as total FROM {self._table("orders")}
            WHERE app_user_id = @user_id
        """
        params = [bigquery.ScalarQueryParameter("user_id", "STRING", user_id)]
        count_rows = self._run_query(count_query, params)
        total = count_rows[0]["total"] if count_rows else 0

        query = f"""
            SELECT
                order_id, order_number, customer_id, order_date, order_status,
                payment_status, currency_code, subtotal_amount, tax_amount,
                shipping_amount, discount_amount, grand_total, customer_email, created_at
            FROM {self._table("orders")}
            WHERE app_user_id = @user_id
            ORDER BY created_at DESC
            LIMIT @page_size OFFSET @offset
        """
        list_params = [
            bigquery.ScalarQueryParameter("user_id", "STRING", user_id),
            bigquery.ScalarQueryParameter("page_size", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]
        rows = self._run_query(query, list_params)
        return rows, total

    def find_order_by_id(self, order_id: str, user_id: str) -> Optional[dict]:
        query = f"""
            SELECT * FROM {self._table("orders")}
            WHERE order_id = @order_id AND app_user_id = @user_id
            LIMIT 1
        """
        params = [
            bigquery.ScalarQueryParameter("order_id", "STRING", order_id),
            bigquery.ScalarQueryParameter("user_id", "STRING", user_id),
        ]
        rows = self._run_query(query, params)
        if not rows:
            return None
        order = rows[0]

        items_params = [bigquery.ScalarQueryParameter("order_id", "STRING", order_id)]

        items_query = f"""
            SELECT * FROM {self._table("order_items")}
            WHERE order_id = @order_id
            ORDER BY created_at ASC
        """
        order["items"] = self._run_query(items_query, items_params)

        history_query = f"""
            SELECT * FROM {self._table("order_status_history")}
            WHERE order_id = @order_id
            ORDER BY changed_at ASC
        """
        order["status_history"] = self._run_query(history_query, items_params)

        return order
