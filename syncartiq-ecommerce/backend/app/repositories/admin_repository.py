from __future__ import annotations

import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class AdminRepository(BaseRepository):

    # ─── Dashboard ─────────────────────────────────────────────────────────────

    def get_dashboard_stats(self) -> Dict[str, Any]:
        query = f"""
            SELECT
                (SELECT COUNT(*) FROM {self._table('products')} WHERE is_active = TRUE) AS product_count,
                (SELECT COUNT(*) FROM {self._table('orders')}) AS order_count,
                (SELECT COUNT(*) FROM {self._table('app_users')}) AS customer_count,
                (SELECT IFNULL(SUM(grand_total), 0)
                 FROM {self._table('orders')}
                 WHERE order_status NOT IN ('cancelled', 'returned')) AS total_revenue
        """
        rows = self._run_query(query)
        if rows:
            return rows[0]
        return {"product_count": 0, "order_count": 0, "customer_count": 0, "total_revenue": 0.0}

    def get_analytics(self) -> Dict[str, Any]:
        orders_tbl   = self._table("orders")
        items_tbl    = self._table("order_items")
        products_tbl = self._table("products")

        monthly_revenue = self._run_query(f"""
            SELECT
                FORMAT_DATE('%Y-%m', DATE(order_date)) AS month,
                ROUND(SUM(grand_total), 2)             AS revenue,
                COUNT(*)                               AS orders
            FROM {orders_tbl}
            WHERE order_status NOT IN ('cancelled', 'returned')
              AND order_date >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 365 DAY)
            GROUP BY month
            ORDER BY month
        """)

        order_status = self._run_query(f"""
            SELECT order_status AS status, COUNT(*) AS count
            FROM {orders_tbl}
            GROUP BY order_status
            ORDER BY count DESC
        """)

        top_products = self._run_query(f"""
            SELECT
                oi.product_name_snapshot AS name,
                SUM(oi.quantity)         AS units_sold,
                ROUND(SUM(oi.line_total_inr), 2) AS revenue
            FROM {items_tbl} oi
            JOIN {orders_tbl} o USING (order_id)
            WHERE o.order_status NOT IN ('cancelled', 'returned')
            GROUP BY oi.product_name_snapshot
            ORDER BY revenue DESC
            LIMIT 10
        """)

        categories_tbl = self._table("categories")
        category_revenue = self._run_query(f"""
            SELECT
                IFNULL(c.category_name, 'Other') AS category,
                ROUND(SUM(oi.line_total_inr), 2) AS revenue
            FROM {items_tbl} oi
            JOIN {orders_tbl}    o  USING (order_id)
            JOIN {products_tbl}  p  ON oi.product_id = p.product_id
            LEFT JOIN {categories_tbl} c ON p.category_id = c.category_id
            WHERE o.order_status NOT IN ('cancelled', 'returned')
            GROUP BY category
            ORDER BY revenue DESC
            LIMIT 8
        """)

        return {
            "monthly_revenue": list(monthly_revenue),
            "order_status":    list(order_status),
            "top_products":    list(top_products),
            "category_revenue": list(category_revenue),
        }

    # ─── Products ──────────────────────────────────────────────────────────────

    def list_products(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        offset = (page - 1) * page_size
        where_sql = "TRUE"
        params: List[bigquery.ScalarQueryParameter] = []

        if search:
            where_sql = (
                "(LOWER(product_name) LIKE @search "
                "OR LOWER(brand_name) LIKE @search "
                "OR LOWER(sku) LIKE @search)"
            )
            params.append(bigquery.ScalarQueryParameter("search", "STRING", f"%{search.lower()}%"))

        count_rows = self._run_query(
            f"SELECT COUNT(*) AS total FROM {self._table('products')} WHERE {where_sql}",
            params or None,
        )
        total = count_rows[0]["total"] if count_rows else 0

        list_params = list(params) + [
            bigquery.ScalarQueryParameter("page_size", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]
        rows = self._run_query(
            f"""
            SELECT product_id, product_name, product_slug, sku, brand_name, category_id,
                   price_inr, mrp_inr, stock_status, stock_value, is_active, is_featured,
                   average_rating, review_count, created_at
            FROM {self._table('products')}
            WHERE {where_sql}
            ORDER BY created_at DESC
            LIMIT @page_size OFFSET @offset
            """,
            list_params,
        )
        return rows, int(total)

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        rows = self._run_query(
            f"SELECT * FROM {self._table('products')} WHERE product_id = @product_id LIMIT 1",
            [bigquery.ScalarQueryParameter("product_id", "STRING", product_id)],
        )
        return rows[0] if rows else None

    def create_product(self, data: Dict[str, Any]) -> Dict[str, Any]:
        product_id = str(uuid.uuid4())
        now = self._now_iso()
        row = {
            "product_id": product_id,
            "product_name": data["product_name"],
            "product_slug": data.get("product_slug") or self._slugify(data["product_name"]),
            "product_code": data.get("product_code"),
            "sku": data.get("sku"),
            "product_description": data.get("product_description"),
            "short_description": data.get("short_description"),
            "product_image": data.get("product_image"),
            "brand_name": data.get("brand_name"),
            "brand_code": data.get("brand_code"),
            "category_id": data.get("category_id"),
            "price_inr": float(data["price_inr"]),
            "mrp_inr": float(data["mrp_inr"]) if data.get("mrp_inr") is not None else None,
            "currency_code": data.get("currency_code", "INR"),
            "stock_status": data.get("stock_status", "in_stock"),
            "stock_value": int(data["stock_value"]) if data.get("stock_value") is not None else None,
            "package_unit": data.get("package_unit"),
            "package_value": float(data["package_value"]) if data.get("package_value") is not None else None,
            "unit_display_label": data.get("unit_display_label"),
            "average_rating": 0.0,
            "review_count": 0,
            "is_active": bool(data.get("is_active", True)),
            "is_featured": bool(data.get("is_featured", False)),
            "is_searchable": True,
            "created_at": now,
            "updated_at": now,
        }
        self._dml_insert(
            "products",
            row,
            {
                "price_inr": "FLOAT64",
                "mrp_inr": "FLOAT64",
                "stock_value": "INT64",
                "package_value": "FLOAT64",
                "average_rating": "FLOAT64",
                "review_count": "INT64",
                "is_active": "BOOL",
                "is_featured": "BOOL",
                "is_searchable": "BOOL",
                "created_at": "TIMESTAMP",
                "updated_at": "TIMESTAMP",
            },
        )
        return {**row, "product_id": product_id}

    def update_product(self, product_id: str, updates: Dict[str, Any]) -> None:
        allowed: Dict[str, str] = {
            "product_name": "STRING",
            "product_slug": "STRING",
            "product_code": "STRING",
            "sku": "STRING",
            "product_description": "STRING",
            "short_description": "STRING",
            "product_image": "STRING",
            "brand_name": "STRING",
            "brand_code": "STRING",
            "category_id": "STRING",
            "price_inr": "FLOAT64",
            "mrp_inr": "FLOAT64",
            "currency_code": "STRING",
            "stock_status": "STRING",
            "stock_value": "INT64",
            "package_unit": "STRING",
            "package_value": "FLOAT64",
            "unit_display_label": "STRING",
            "is_active": "BOOL",
            "is_featured": "BOOL",
            "is_searchable": "BOOL",
        }
        set_clauses: List[str] = []
        params: List[bigquery.ScalarQueryParameter] = []

        for field, bq_type in allowed.items():
            if field in updates and updates[field] is not None:
                set_clauses.append(f"{field} = @{field}")
                params.append(bigquery.ScalarQueryParameter(field, bq_type, updates[field]))

        if not set_clauses:
            return

        set_clauses.append("updated_at = @updated_at")
        params.extend([
            bigquery.ScalarQueryParameter("updated_at", "TIMESTAMP", self._now_iso()),
            bigquery.ScalarQueryParameter("product_id", "STRING", product_id),
        ])
        self._run_dml(
            f"UPDATE {self._table('products')} SET {', '.join(set_clauses)} WHERE product_id = @product_id",
            params,
        )

    def delete_product(self, product_id: str) -> None:
        self._run_dml(
            f"""
            UPDATE {self._table('products')}
            SET is_active = FALSE, updated_at = @now
            WHERE product_id = @product_id
            """,
            [
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("product_id", "STRING", product_id),
            ],
        )

    # ─── Orders ────────────────────────────────────────────────────────────────

    def list_orders(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        offset = (page - 1) * page_size
        where_sql = "TRUE"
        params: List[bigquery.ScalarQueryParameter] = []

        if status:
            where_sql = "order_status = @status"
            params.append(bigquery.ScalarQueryParameter("status", "STRING", status))

        count_rows = self._run_query(
            f"SELECT COUNT(*) AS total FROM {self._table('orders')} WHERE {where_sql}",
            params or None,
        )
        total = count_rows[0]["total"] if count_rows else 0

        list_params = list(params) + [
            bigquery.ScalarQueryParameter("page_size", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]
        rows = self._run_query(
            f"""
            SELECT order_id, order_number, customer_id, app_user_id, customer_email,
                   order_date, order_status, payment_status, payment_method_code,
                   shipping_method_code, subtotal_amount, tax_amount, shipping_amount,
                   discount_amount, grand_total, created_at
            FROM {self._table('orders')}
            WHERE {where_sql}
            ORDER BY created_at DESC
            LIMIT @page_size OFFSET @offset
            """,
            list_params,
        )
        return rows, int(total)

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        rows = self._run_query(
            f"SELECT * FROM {self._table('orders')} WHERE order_id = @order_id LIMIT 1",
            [bigquery.ScalarQueryParameter("order_id", "STRING", order_id)],
        )
        if not rows:
            return None
        order = rows[0]
        params = [bigquery.ScalarQueryParameter("order_id", "STRING", order_id)]
        order["items"] = self._run_query(
            f"SELECT * FROM {self._table('order_items')} WHERE order_id = @order_id ORDER BY created_at ASC",
            params,
        )
        order["status_history"] = self._run_query(
            f"SELECT * FROM {self._table('order_status_history')} WHERE order_id = @order_id ORDER BY changed_at ASC",
            params,
        )
        return order

    def update_order_status(
        self,
        order_id: str,
        new_status: str,
        old_status: str,
        remarks: Optional[str] = None,
    ) -> None:
        now = self._now_iso()
        self._run_dml(
            f"""
            UPDATE {self._table('orders')}
            SET order_status = @new_status, updated_at = @now
            WHERE order_id = @order_id
            """,
            [
                bigquery.ScalarQueryParameter("new_status", "STRING", new_status),
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", now),
                bigquery.ScalarQueryParameter("order_id", "STRING", order_id),
            ],
        )
        self._dml_insert(
            "order_status_history",
            {
                "order_status_history_id": str(uuid.uuid4()),
                "order_id": order_id,
                "old_status": old_status,
                "new_status": new_status,
                "changed_at": now,
                "changed_by": "admin",
                "remarks": remarks,
            },
            {"changed_at": "TIMESTAMP"},
        )

    # ─── Customers ─────────────────────────────────────────────────────────────

    def list_customers(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        offset = (page - 1) * page_size
        where_sql = "TRUE"
        params: List[bigquery.ScalarQueryParameter] = []

        if search:
            where_sql = (
                "(LOWER(email) LIKE @search "
                "OR LOWER(first_name) LIKE @search "
                "OR LOWER(last_name) LIKE @search)"
            )
            params.append(bigquery.ScalarQueryParameter("search", "STRING", f"%{search.lower()}%"))

        count_rows = self._run_query(
            f"SELECT COUNT(*) AS total FROM {self._table('app_users')} WHERE {where_sql}",
            params or None,
        )
        total = count_rows[0]["total"] if count_rows else 0

        list_params = list(params) + [
            bigquery.ScalarQueryParameter("page_size", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]
        rows = self._run_query(
            f"""
            SELECT app_user_id, email, first_name, last_name, phone_number,
                   auth_provider, is_active, is_email_verified, created_at, last_login_at
            FROM {self._table('app_users')}
            WHERE {where_sql}
            ORDER BY created_at DESC
            LIMIT @page_size OFFSET @offset
            """,
            list_params,
        )
        return rows, int(total)

    def get_customer(self, app_user_id: str) -> Optional[Dict[str, Any]]:
        rows = self._run_query(
            f"SELECT * FROM {self._table('app_users')} WHERE app_user_id = @app_user_id LIMIT 1",
            [bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id)],
        )
        return rows[0] if rows else None

    def create_customer_user(
        self,
        email: str,
        password_hash: str,
        first_name: Optional[str],
        last_name: Optional[str],
        phone_number: Optional[str],
    ) -> Dict[str, Any]:
        app_user_id = str(uuid.uuid4())
        now = self._now_iso()
        row: Dict[str, Any] = {
            "app_user_id": app_user_id,
            "email": email,
            "email_normalized": email.lower().strip(),
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "password_hash": password_hash,
            "auth_provider": "email",
            "google_sub": None,
            "is_email_verified": True,
            "is_active": True,
            "is_guest": False,
            "last_login_at": now,
            "created_at": now,
            "updated_at": now,
        }
        self._dml_insert(
            "app_users",
            row,
            {
                "is_email_verified": "BOOL",
                "is_active": "BOOL",
                "is_guest": "BOOL",
                "last_login_at": "TIMESTAMP",
                "created_at": "TIMESTAMP",
                "updated_at": "TIMESTAMP",
            },
        )
        return row

    def create_customer_profile(
        self,
        app_user_id: str,
        email: str,
        first_name: Optional[str],
        last_name: Optional[str],
        phone_number: Optional[str],
    ) -> None:
        customer_id = str(uuid.uuid4())
        now = self._now_iso()
        self._insert_rows(
            "customer_profiles",
            [
                {
                    "customer_id": customer_id,
                    "app_user_id": app_user_id,
                    "customer_code": f"CUST-{customer_id[:8].upper()}",
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "phone_number": phone_number,
                    "date_of_birth": None,
                    "default_shipping_address_id": None,
                    "default_billing_address_id": None,
                    "default_shipping_method_code": None,
                    "default_payment_method_code": None,
                    "marketing_opt_in": False,
                    "loyalty_status": "standard",
                    "created_at": now,
                    "updated_at": now,
                }
            ],
        )

    @staticmethod
    def _slugify(text: str) -> str:
        slug = text.lower().strip()
        slug = re.sub(r"[^\w\s-]", "", slug)
        slug = re.sub(r"[\s_-]+", "-", slug)
        return slug.strip("-")
