from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class OrderItemResponse(BaseModel):
    order_item_id: str
    order_id: str
    product_id: Optional[str] = None
    sku: Optional[str] = None
    product_name_snapshot: str
    brand_name_snapshot: Optional[str] = None
    product_image_snapshot: Optional[str] = None
    package_unit_snapshot: Optional[str] = None
    package_value_snapshot: Optional[float] = None
    unit_price_inr: float
    quantity: int
    line_total_inr: float
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class OrderStatusHistoryResponse(BaseModel):
    order_status_history_id: str
    order_id: str
    old_status: Optional[str] = None
    new_status: str
    changed_at: Optional[datetime] = None
    changed_by: Optional[str] = None
    remarks: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class OrderListItem(BaseModel):
    order_id: str
    order_number: str
    customer_id: Optional[str] = None
    order_date: Optional[datetime] = None
    order_status: str
    payment_status: str
    currency_code: str
    subtotal_amount: float
    tax_amount: float
    shipping_amount: float
    discount_amount: float
    grand_total: float
    customer_email: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class OrderDetail(OrderListItem):
    checkout_session_id: Optional[str] = None
    shipping_address_id: Optional[str] = None
    billing_address_id: Optional[str] = None
    shipping_method_code: Optional[str] = None
    payment_method_code: Optional[str] = None
    customer_phone_number: Optional[str] = None
    notes: Optional[str] = None
    items: List[OrderItemResponse] = []
    status_history: List[OrderStatusHistoryResponse] = []
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
