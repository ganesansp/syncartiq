from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository

logger = logging.getLogger(__name__)


class ProductService:
    def __init__(self, db: bigquery.Client):
        self.repo = ProductRepository(db)
        self.review_repo = ReviewRepository(db)

    def list_products(
        self,
        category_id: Optional[str] = None,
        category_slug: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        stock_status: Optional[str] = None,
        package_unit: Optional[str] = None,
        sort: str = "newest",
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        items, total = self.repo.list_with_filters(
            category_id=category_id,
            category_slug=category_slug,
            brand=brand,
            min_price=min_price,
            max_price=max_price,
            stock_status=stock_status,
            package_unit=package_unit,
            sort=sort,
            page=page,
            page_size=page_size,
        )
        total_pages = max(1, (total + page_size - 1) // page_size)
        return {"items": items, "total": total, "page": page, "page_size": page_size, "total_pages": total_pages}

    def get_by_slug(self, slug: str) -> dict:
        product = self.repo.find_by_slug(slug)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product '{slug}' not found.")
        return product

    def get_reviews(self, product_id: str, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        reviews, total = self.review_repo.list_by_product(product_id, page, page_size)
        return {"items": reviews, "total": total, "page": page, "page_size": page_size}
