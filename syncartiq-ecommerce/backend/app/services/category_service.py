from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.repositories.category_repository import CategoryRepository

logger = logging.getLogger(__name__)


class CategoryService:
    def __init__(self, db: bigquery.Client):
        self.repo = CategoryRepository(db)

    def list_categories(self) -> List[dict]:
        return self.repo.list_active()

    def get_by_slug(self, slug: str) -> dict:
        category = self.repo.find_by_slug(slug)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category '{slug}' not found.",
            )
        return category
