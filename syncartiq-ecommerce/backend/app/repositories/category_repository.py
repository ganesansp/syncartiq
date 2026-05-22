from __future__ import annotations

from typing import Any, Dict, List, Optional

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository):

    TABLE = "categories"

    def list_active(self) -> List[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE is_active = TRUE
            QUALIFY ROW_NUMBER() OVER (PARTITION BY category_slug ORDER BY category_id) = 1
            ORDER BY level ASC, sort_order ASC, category_name ASC
        """
        return self._run_query(query)

    def find_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE category_slug = @slug AND is_active = TRUE
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("slug", "STRING", slug)],
        )
        return rows[0] if rows else None

    def find_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE category_id = @category_id AND is_active = TRUE
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("category_id", "STRING", category_id)],
        )
        return rows[0] if rows else None
