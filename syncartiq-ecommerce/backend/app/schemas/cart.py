from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AddCartItemRequest(BaseModel):
    product_id: str
    quantity: int = Field(default=1, ge=1, le=100)
    sku: Optional[str] = None


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=100)


class CartItemResponse(BaseModel):
    cart_item_id: str
    cart_id: str
    product_id: str
    sku: Optional[str] = None
    product_name_snapshot: Optional[str] = None
    product_image_snapshot: Optional[str] = None
    unit_price_inr: float
    quantity: int
    line_total_inr: float
    stock_status_snapshot: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CartResponse(BaseModel):
    cart_id: str
    app_user_id: Optional[str] = None
    customer_id: Optional[str] = None
    cart_status: str
    currency_code: str
    subtotal_amount: float
    tax_amount: float
    shipping_amount: float
    discount_amount: float
    grand_total: float
    item_count: int
    items: List[CartItemResponse] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
