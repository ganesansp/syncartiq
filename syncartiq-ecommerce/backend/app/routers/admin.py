from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query
from google.cloud import bigquery

from app.dependencies import get_db
from app.schemas.admin import AdminOrderStatusUpdate, AdminProductCreate, AdminProductUpdate, DashboardStats
from app.schemas.product import ProductDetail, ProductListItem
from app.schemas.order import OrderDetail, OrderListItem
from app.schemas.user import UserCreate, UserResponse
from app.services.admin_service import AdminService

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(db: bigquery.Client = Depends(get_db)):
    return AdminService(db).get_dashboard_stats()


@router.get("/analytics")
def get_analytics(db: bigquery.Client = Depends(get_db)) -> Dict[str, Any]:
    return AdminService(db).get_analytics()


# ─── Products ────────────────────────────────────────────────────────────────

@router.get("/products")
def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return AdminService(db).list_products(page, page_size, search)


@router.post("/products", response_model=ProductDetail, status_code=201)
def create_product(body: AdminProductCreate, db: bigquery.Client = Depends(get_db)):
    return AdminService(db).create_product(body.model_dump())


@router.get("/products/{product_id}", response_model=ProductDetail)
def get_product(product_id: str, db: bigquery.Client = Depends(get_db)):
    return AdminService(db).get_product(product_id)


@router.put("/products/{product_id}", response_model=ProductDetail)
def update_product(
    product_id: str,
    body: AdminProductUpdate,
    db: bigquery.Client = Depends(get_db),
):
    return AdminService(db).update_product(product_id, body.model_dump(exclude_none=True))


@router.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: str, db: bigquery.Client = Depends(get_db)):
    AdminService(db).delete_product(product_id)


# ─── Orders ──────────────────────────────────────────────────────────────────

@router.get("/orders")
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return AdminService(db).list_orders(page, page_size, status)


@router.get("/orders/{order_id}", response_model=OrderDetail)
def get_order(order_id: str, db: bigquery.Client = Depends(get_db)):
    return AdminService(db).get_order(order_id)


@router.put("/orders/{order_id}/status", response_model=OrderDetail)
def update_order_status(
    order_id: str,
    body: AdminOrderStatusUpdate,
    db: bigquery.Client = Depends(get_db),
):
    return AdminService(db).update_order_status(order_id, body.new_status, body.remarks)


# ─── Customers ───────────────────────────────────────────────────────────────

@router.get("/customers")
def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    db: bigquery.Client = Depends(get_db),
) -> Dict[str, Any]:
    return AdminService(db).list_customers(page, page_size, search)


@router.post("/customers", response_model=UserResponse, status_code=201)
def create_customer(body: UserCreate, db: bigquery.Client = Depends(get_db)):
    return AdminService(db).create_customer(
        email=body.email,
        password=body.password,
        first_name=body.first_name,
        last_name=body.last_name,
        phone_number=body.phone_number,
    )


@router.get("/customers/{app_user_id}", response_model=UserResponse)
def get_customer(app_user_id: str, db: bigquery.Client = Depends(get_db)):
    return AdminService(db).get_customer(app_user_id)
