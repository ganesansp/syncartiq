from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.core.security import hash_password
from app.repositories.admin_repository import AdminRepository
from app.repositories.user_repository import UserRepository


class AdminService:
    def __init__(self, db: bigquery.Client):
        self.repo = AdminRepository(db)
        self.user_repo = UserRepository(db)

    # ─── Dashboard ───────────────────────────────────────────────────────────

    def get_dashboard_stats(self) -> Dict[str, Any]:
        return self.repo.get_dashboard_stats()

    def get_analytics(self) -> Dict[str, Any]:
        return self.repo.get_analytics()

    # ─── Products ────────────────────────────────────────────────────────────

    def list_products(self, page: int, page_size: int, search: Optional[str]) -> Dict[str, Any]:
        items, total = self.repo.list_products(page, page_size, search)
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
        }

    def get_product(self, product_id: str) -> Dict[str, Any]:
        product = self.repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return product

    def create_product(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return self.repo.create_product(data)

    def update_product(self, product_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        if not self.repo.get_product(product_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        self.repo.update_product(product_id, updates)
        return self.repo.get_product(product_id)  # type: ignore[return-value]

    def delete_product(self, product_id: str) -> None:
        if not self.repo.get_product(product_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        self.repo.delete_product(product_id)

    # ─── Orders ──────────────────────────────────────────────────────────────

    def list_orders(self, page: int, page_size: int, status_filter: Optional[str]) -> Dict[str, Any]:
        items, total = self.repo.list_orders(page, page_size, status_filter)
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
        }

    def get_order(self, order_id: str) -> Dict[str, Any]:
        order = self.repo.get_order(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
        return order

    def update_order_status(self, order_id: str, new_status: str, remarks: Optional[str]) -> Dict[str, Any]:
        order = self.repo.get_order(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
        old_status = order["order_status"]
        if old_status != new_status:
            self.repo.update_order_status(order_id, new_status, old_status, remarks)
        return self.repo.get_order(order_id)  # type: ignore[return-value]

    # ─── Customers ───────────────────────────────────────────────────────────

    def list_customers(self, page: int, page_size: int, search: Optional[str]) -> Dict[str, Any]:
        items, total = self.repo.list_customers(page, page_size, search)
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
        }

    def get_customer(self, app_user_id: str) -> Dict[str, Any]:
        customer = self.repo.get_customer(app_user_id)
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
        return customer

    def create_customer(
        self,
        email: str,
        password: str,
        first_name: Optional[str],
        last_name: Optional[str],
        phone_number: Optional[str],
    ) -> Dict[str, Any]:
        if self.user_repo.find_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered.")
        password_hash = hash_password(password)
        user = self.repo.create_customer_user(email, password_hash, first_name, last_name, phone_number)
        self.repo.create_customer_profile(user["app_user_id"], email, first_name, last_name, phone_number)
        return user
