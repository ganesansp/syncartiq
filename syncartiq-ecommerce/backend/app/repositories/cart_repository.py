from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class CartRepository(BaseRepository):

    CART_TABLE = "carts"
    ITEM_TABLE = "cart_items"

    def find_active_cart(self, app_user_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.CART_TABLE)}
            WHERE app_user_id = @app_user_id
              AND cart_status = 'active'
            ORDER BY created_at DESC
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id)],
        )
        return rows[0] if rows else None

    def find_cart_by_id(self, cart_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.CART_TABLE)}
            WHERE cart_id = @cart_id
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id)],
        )
        return rows[0] if rows else None

    _CART_TIMESTAMP_FIELDS = {"created_at", "updated_at", "expires_at"}

    def create_cart(self, app_user_id: str, customer_id: Optional[str] = None) -> Dict[str, Any]:
        cart_id = str(uuid.uuid4())
        now_dt = datetime.now(timezone.utc)
        expires_dt = now_dt + timedelta(days=30)
        now = self._now_iso()
        expires_at = expires_dt.strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")

        row = {
            "cart_id": cart_id,
            "app_user_id": app_user_id,
            "customer_id": customer_id,
            "cart_status": "active",
            "currency_code": "INR",
            "subtotal_amount": 0.0,
            "tax_amount": 0.0,
            "shipping_amount": 0.0,
            "discount_amount": 0.0,
            "grand_total": 0.0,
            "item_count": 0,
            "created_at": now,
            "updated_at": now,
            "expires_at": expires_at,
        }
        self._dml_insert(self.CART_TABLE, row, {f: "TIMESTAMP" for f in self._CART_TIMESTAMP_FIELDS})
        return row

    def get_cart_items(self, cart_id: str) -> List[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.ITEM_TABLE)}
            WHERE cart_id = @cart_id
            ORDER BY created_at ASC
        """
        return self._run_query(
            query,
            [bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id)],
        )

    def find_cart_item(self, cart_id: str, product_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.ITEM_TABLE)}
            WHERE cart_id = @cart_id AND product_id = @product_id
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [
                bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id),
                bigquery.ScalarQueryParameter("product_id", "STRING", product_id),
            ],
        )
        return rows[0] if rows else None

    def find_cart_item_by_id(self, cart_item_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.ITEM_TABLE)}
            WHERE cart_item_id = @cart_item_id
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("cart_item_id", "STRING", cart_item_id)],
        )
        return rows[0] if rows else None

    def add_cart_item(
        self,
        cart_id: str,
        product_id: str,
        sku: Optional[str],
        product_name_snapshot: str,
        product_image_snapshot: Optional[str],
        unit_price_inr: float,
        quantity: int,
        stock_status_snapshot: Optional[str],
    ) -> Dict[str, Any]:
        cart_item_id = str(uuid.uuid4())
        now = self._now_iso()
        line_total = round(unit_price_inr * quantity, 2)
        row = {
            "cart_item_id": cart_item_id,
            "cart_id": cart_id,
            "product_id": product_id,
            "sku": sku,
            "product_name_snapshot": product_name_snapshot,
            "product_image_snapshot": product_image_snapshot,
            "unit_price_inr": unit_price_inr,
            "quantity": quantity,
            "line_total_inr": line_total,
            "stock_status_snapshot": stock_status_snapshot,
            "created_at": now,
            "updated_at": now,
        }
        self._dml_insert(self.ITEM_TABLE, row, {"created_at": "TIMESTAMP", "updated_at": "TIMESTAMP"})
        return row

    def update_cart_item_quantity(self, cart_item_id: str, quantity: int, unit_price: float) -> None:
        line_total = round(unit_price * quantity, 2)
        query = f"""
            UPDATE {self._table(self.ITEM_TABLE)}
            SET quantity = @quantity, line_total_inr = @line_total, updated_at = @now
            WHERE cart_item_id = @cart_item_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("quantity", "INT64", quantity),
                bigquery.ScalarQueryParameter("line_total", "FLOAT64", line_total),
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("cart_item_id", "STRING", cart_item_id),
            ],
        )

    def delete_cart_item(self, cart_item_id: str) -> None:
        query = f"""
            DELETE FROM {self._table(self.ITEM_TABLE)}
            WHERE cart_item_id = @cart_item_id
        """
        self._run_dml(
            query,
            [bigquery.ScalarQueryParameter("cart_item_id", "STRING", cart_item_id)],
        )

    def delete_all_cart_items(self, cart_id: str) -> None:
        query = f"""
            DELETE FROM {self._table(self.ITEM_TABLE)}
            WHERE cart_id = @cart_id
        """
        self._run_dml(
            query,
            [bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id)],
        )

    def update_cart_totals(
        self,
        cart_id: str,
        subtotal: float,
        tax: float,
        shipping: float,
        discount: float,
        grand_total: float,
        item_count: int,
    ) -> None:
        query = f"""
            UPDATE {self._table(self.CART_TABLE)}
            SET subtotal_amount = @subtotal,
                tax_amount = @tax,
                shipping_amount = @shipping,
                discount_amount = @discount,
                grand_total = @grand_total,
                item_count = @item_count,
                updated_at = @now
            WHERE cart_id = @cart_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("subtotal", "FLOAT64", subtotal),
                bigquery.ScalarQueryParameter("tax", "FLOAT64", tax),
                bigquery.ScalarQueryParameter("shipping", "FLOAT64", shipping),
                bigquery.ScalarQueryParameter("discount", "FLOAT64", discount),
                bigquery.ScalarQueryParameter("grand_total", "FLOAT64", grand_total),
                bigquery.ScalarQueryParameter("item_count", "INT64", item_count),
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id),
            ],
        )

    def mark_cart_checked_out(self, cart_id: str) -> None:
        query = f"""
            UPDATE {self._table(self.CART_TABLE)}
            SET cart_status = 'checked_out', updated_at = @now
            WHERE cart_id = @cart_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("cart_id", "STRING", cart_id),
            ],
        )
