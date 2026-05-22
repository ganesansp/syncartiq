from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.repositories.order_repository import OrderRepository

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, db: bigquery.Client):
        self.repo = OrderRepository(db)

    def list_orders(self, user_id: str, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        orders, total = self.repo.list_orders(user_id, page, page_size)
        total_pages = max(1, (total + page_size - 1) // page_size)
        return {
            "items": orders,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    def get_order(self, order_id: str, user_id: str) -> dict:
        order = self.repo.find_order_by_id(order_id, user_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
        return order
