from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class SetShippingAddressRequest(BaseModel):
    address_id: str


class SetBillingAddressRequest(BaseModel):
    address_id: str


class SetShippingMethodRequest(BaseModel):
    shipping_method_code: str


class SetPaymentMethodRequest(BaseModel):
    payment_method_code: str
    # Card details (optional, only for card payments)
    card_holder_name: Optional[str] = None
    last_four_digits: Optional[str] = None
    # UPI details
    upi_id: Optional[str] = None


class PlaceOrderRequest(BaseModel):
    notes: Optional[str] = None


class CheckoutSessionResponse(BaseModel):
    checkout_session_id: str
    cart_id: str
    app_user_id: Optional[str] = None
    customer_id: Optional[str] = None
    checkout_status: str
    shipping_address_id: Optional[str] = None
    billing_address_id: Optional[str] = None
    shipping_method_code: Optional[str] = None
    shipping_method_name: Optional[str] = None
    payment_method_code: Optional[str] = None
    payment_method_name: Optional[str] = None
    subtotal_amount: float
    tax_amount: float
    shipping_amount: float
    discount_amount: float
    grand_total: float
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ShippingMethodResponse(BaseModel):
    shipping_method_code: str
    shipping_method_name: str
    description: Optional[str] = None
    estimated_delivery_text: Optional[str] = None
    base_charge: float = 0.0
    is_active: bool = True
    sort_order: int = 0

    model_config = ConfigDict(from_attributes=True)


class PaymentMethodResponse(BaseModel):
    payment_method_code: str
    payment_method_name: str
    description: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0

    model_config = ConfigDict(from_attributes=True)
