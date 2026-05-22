from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from google.cloud import bigquery

from app.repositories.product_repository import ProductRepository

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self, db: bigquery.Client):
        self.repo = ProductRepository(db)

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
    ) -> Dict[str, Any]:
        items, total = self.repo.search(
            q=q,
            category_id=category_id,
            brand=brand,
            min_price=min_price,
            max_price=max_price,
            sort=sort,
            page=page,
            page_size=page_size,
        )
        total_pages = max(1, (total + page_size - 1) // page_size)
        return {"query": q, "items": items, "total": total, "page": page, "page_size": page_size, "total_pages": total_pages}
