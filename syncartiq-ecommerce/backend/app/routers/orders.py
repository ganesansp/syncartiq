from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, Query
from google.cloud import bigquery

from app.dependencies import get_current_user, get_db
from app.schemas.order import OrderDetail
from app.services.order_service import OrderService

router = APIRouter()


@router.get("")
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return OrderService(db).list_orders(user_id, page, page_size)


@router.get("/{order_id}", response_model=OrderDetail)
def get_order(
    order_id: str,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return OrderService(db).get_order(order_id, user_id)
