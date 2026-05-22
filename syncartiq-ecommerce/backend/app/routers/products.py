from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from google.cloud import bigquery

from app.dependencies import get_db
from app.schemas.product import ProductDetail, ProductListItem, ReviewResponse
from app.services.product_service import ProductService

router = APIRouter()


@router.get("")
def list_products(
    category_id: Optional[str] = Query(None),
    category_slug: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    stock_status: Optional[str] = Query(None),
    package_unit: Optional[str] = Query(None),
    sort: str = Query("newest", pattern="^(relevance|newest|price_asc|price_desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return ProductService(db).list_products(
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


@router.get("/{slug}", response_model=ProductDetail)
def get_product(slug: str, db: bigquery.Client = Depends(get_db)):
    return ProductService(db).get_by_slug(slug)


@router.get("/{product_id}/reviews")
def get_product_reviews(
    product_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return ProductService(db).get_reviews(product_id, page, page_size)
