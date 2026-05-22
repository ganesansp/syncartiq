from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query
from google.cloud import bigquery

from app.dependencies import get_db
from app.services.search_service import SearchService

router = APIRouter()


@router.get("")
def search(
    q: str = Query("", description="Search query"),
    category_id: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    sort: str = Query("relevance", pattern="^(relevance|newest|price_asc|price_desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return SearchService(db).search(
        q=q,
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        page=page,
        page_size=page_size,
    )
