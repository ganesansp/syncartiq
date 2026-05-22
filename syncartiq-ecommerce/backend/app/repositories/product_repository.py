from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository):

    TABLE = "products"

    def find_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE product_slug = @slug AND is_active = TRUE
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("slug", "STRING", slug)],
        )
        return rows[0] if rows else None

    def find_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE product_id = @product_id AND is_active = TRUE
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("product_id", "STRING", product_id)],
        )
        return rows[0] if rows else None

    def list_with_filters(
        self,
        category_id: Optional[str] = None,
        category_slug: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        stock_status: Optional[str] = None,
        package_unit: Optional[str] = None,
        sort: str = "relevance",
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        where_clauses = ["is_active = TRUE"]
        params: List[bigquery.ScalarQueryParameter] = []

        if category_slug:
            where_clauses.append(f"category_id IN (SELECT category_id FROM {self._table('categories')} WHERE category_slug = @category_slug)")
            params.append(bigquery.ScalarQueryParameter("category_slug", "STRING", category_slug))
        elif category_id:
            where_clauses.append("category_id = @category_id")
            params.append(bigquery.ScalarQueryParameter("category_id", "STRING", category_id))

        if brand:
            where_clauses.append("LOWER(brand_name) = LOWER(@brand)")
            params.append(bigquery.ScalarQueryParameter("brand", "STRING", brand))

        if min_price is not None:
            where_clauses.append("price_inr >= @min_price")
            params.append(bigquery.ScalarQueryParameter("min_price", "FLOAT64", min_price))

        if max_price is not None:
            where_clauses.append("price_inr <= @max_price")
            params.append(bigquery.ScalarQueryParameter("max_price", "FLOAT64", max_price))

        if stock_status:
            where_clauses.append("stock_status = @stock_status")
            params.append(bigquery.ScalarQueryParameter("stock_status", "STRING", stock_status))

        if package_unit:
            where_clauses.append("LOWER(package_unit) = LOWER(@package_unit)")
            params.append(bigquery.ScalarQueryParameter("package_unit", "STRING", package_unit))

        where_sql = " AND ".join(where_clauses)

        order_map = {
            "relevance": "is_featured DESC, average_rating DESC",
            "newest": "created_at DESC",
            "price_asc": "price_inr ASC",
            "price_desc": "price_inr DESC",
        }
        order_sql = order_map.get(sort, "is_featured DESC, average_rating DESC")

        offset = (page - 1) * page_size

        count_query = f"""
            SELECT COUNT(*) as total FROM {self._table(self.TABLE)}
            WHERE {where_sql}
        """
        count_rows = self._run_query(count_query, params)
        total = count_rows[0]["total"] if count_rows else 0

        params_with_pagination = list(params) + [
            bigquery.ScalarQueryParameter("limit", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]

        data_query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE {where_sql}
            ORDER BY {order_sql}
            LIMIT @limit OFFSET @offset
        """
        rows = self._run_query(data_query, params_with_pagination)
        return rows, int(total)

    def search(
        self,
        q: str,
        category_id: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort: str = "relevance",
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        where_clauses = ["is_active = TRUE", "is_searchable = TRUE"]
        params: List[bigquery.ScalarQueryParameter] = []

        if q:
            where_clauses.append(
                "(LOWER(product_name) LIKE @q_pattern "
                "OR LOWER(brand_name) LIKE @q_pattern "
                "OR LOWER(product_description) LIKE @q_pattern "
                "OR LOWER(short_description) LIKE @q_pattern)"
            )
            params.append(
                bigquery.ScalarQueryParameter("q_pattern", "STRING", f"%{q.lower()}%")
            )

        if category_id:
            where_clauses.append("category_id = @category_id")
            params.append(bigquery.ScalarQueryParameter("category_id", "STRING", category_id))

        if brand:
            where_clauses.append("LOWER(brand_name) = LOWER(@brand)")
            params.append(bigquery.ScalarQueryParameter("brand", "STRING", brand))

        if min_price is not None:
            where_clauses.append("price_inr >= @min_price")
            params.append(bigquery.ScalarQueryParameter("min_price", "FLOAT64", min_price))

        if max_price is not None:
            where_clauses.append("price_inr <= @max_price")
            params.append(bigquery.ScalarQueryParameter("max_price", "FLOAT64", max_price))

        where_sql = " AND ".join(where_clauses)

        order_map = {
            "relevance": "is_featured DESC, average_rating DESC",
            "newest": "created_at DESC",
            "price_asc": "price_inr ASC",
            "price_desc": "price_inr DESC",
        }
        order_sql = order_map.get(sort, "is_featured DESC, average_rating DESC")

        offset = (page - 1) * page_size

        count_query = f"""
            SELECT COUNT(*) as total FROM {self._table(self.TABLE)}
            WHERE {where_sql}
        """
        count_rows = self._run_query(count_query, params)
        total = count_rows[0]["total"] if count_rows else 0

        params_with_pagination = list(params) + [
            bigquery.ScalarQueryParameter("limit", "INT64", page_size),
            bigquery.ScalarQueryParameter("offset", "INT64", offset),
        ]

        data_query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE {where_sql}
            ORDER BY {order_sql}
            LIMIT @limit OFFSET @offset
        """
        rows = self._run_query(data_query, params_with_pagination)
        return rows, int(total)
