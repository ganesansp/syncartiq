from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.dependencies import get_db
from app.schemas.category import CategoryResponse
from app.services.category_service import CategoryService

router = APIRouter()


@router.get("", response_model=List[CategoryResponse])
def list_categories(db: bigquery.Client = Depends(get_db)):
    return CategoryService(db).list_categories()


@router.get("/{slug}", response_model=CategoryResponse)
def get_category(slug: str, db: bigquery.Client = Depends(get_db)):
    return CategoryService(db).get_by_slug(slug)
