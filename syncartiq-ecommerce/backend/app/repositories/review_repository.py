from __future__ import annotations

from typing import Any, Dict, List, Tuple

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class ReviewRepository(BaseRepository):

    TABLE = "product_reviews"

    def list_by_product(
        self,
        product_id: str,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        offset = (page - 1) * page_size

        count_query = f"""
            SELECT COUNT(*) as total FROM {self._table(self.TABLE)}
            WHERE product_id = @product_id AND is_approved = TRUE
        """
        count_rows = self._run_query(
            count_query,
            [bigquery.ScalarQueryParameter("product_id", "STRING", product_id)],
        )
        total = count_rows[0]["total"] if count_rows else 0

        data_query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE product_id = @product_id AND is_approved = TRUE
            ORDER BY created_at DESC
            LIMIT @limit OFFSET @offset
        """
        rows = self._run_query(
            data_query,
            [
                bigquery.ScalarQueryParameter("product_id", "STRING", product_id),
                bigquery.ScalarQueryParameter("limit", "INT64", page_size),
                bigquery.ScalarQueryParameter("offset", "INT64", offset),
            ],
        )
        return rows, int(total)
