from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict

# Response schemas for products, orders, and customers are imported from the
# existing ecommerce schemas (product.py, order.py, user.py) in the router.


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    product_count: int
    order_count: int
    customer_count: int
    total_revenue: float

    model_config = ConfigDict(from_attributes=True)


# ─── Products (request bodies only) ──────────────────────────────────────────

class AdminProductCreate(BaseModel):
    product_name: str
    product_slug: Optional[str] = None
    product_code: Optional[str] = None
    sku: Optional[str] = None
    product_description: Optional[str] = None
    short_description: Optional[str] = None
    product_image: Optional[str] = None
    brand_name: Optional[str] = None
    brand_code: Optional[str] = None
    category_id: Optional[str] = None
    price_inr: float
    mrp_inr: Optional[float] = None
    stock_status: str = "in_stock"
    stock_value: Optional[int] = None
    package_unit: Optional[str] = None
    package_value: Optional[float] = None
    unit_display_label: Optional[str] = None
    is_active: bool = True
    is_featured: bool = False


class AdminProductUpdate(BaseModel):
    product_name: Optional[str] = None
    product_slug: Optional[str] = None
    product_code: Optional[str] = None
    sku: Optional[str] = None
    product_description: Optional[str] = None
    short_description: Optional[str] = None
    product_image: Optional[str] = None
    brand_name: Optional[str] = None
    brand_code: Optional[str] = None
    category_id: Optional[str] = None
    price_inr: Optional[float] = None
    mrp_inr: Optional[float] = None
    stock_status: Optional[str] = None
    stock_value: Optional[int] = None
    package_unit: Optional[str] = None
    package_value: Optional[float] = None
    unit_display_label: Optional[str] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None


# ─── Orders (request bodies only) ────────────────────────────────────────────

class AdminOrderStatusUpdate(BaseModel):
    new_status: str
    remarks: Optional[str] = None


# Customer creation reuses UserCreate from schemas/user.py in the router.
