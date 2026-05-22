from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CustomerProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None
    marketing_opt_in: Optional[bool] = None


class CustomerProfileResponse(BaseModel):
    customer_id: str
    app_user_id: str
    customer_code: Optional[str] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None
    default_shipping_address_id: Optional[str] = None
    default_billing_address_id: Optional[str] = None
    default_shipping_method_code: Optional[str] = None
    default_payment_method_code: Optional[str] = None
    marketing_opt_in: bool = False
    loyalty_status: str = "standard"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CheckoutDefaultsUpdate(BaseModel):
    default_shipping_address_id: Optional[str] = None
    default_billing_address_id: Optional[str] = None
    default_shipping_method_code: Optional[str] = None
    default_payment_method_code: Optional[str] = None


class CheckoutDefaultsResponse(BaseModel):
    default_shipping_address_id: Optional[str] = None
    default_billing_address_id: Optional[str] = None
    default_shipping_method_code: Optional[str] = None
    default_payment_method_code: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class AddressCreate(BaseModel):
    address_type: str = "shipping"
    full_name: str
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    address_line_1: str
    address_line_2: Optional[str] = None
    landmark: Optional[str] = None
    city: str
    state: str
    postal_code: str
    country: str = "India"
    is_default: bool = False


class AddressUpdate(BaseModel):
    address_type: Optional[str] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    address_line_1: Optional[str] = None
    address_line_2: Optional[str] = None
    landmark: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    is_default: Optional[bool] = None


class AddressResponse(BaseModel):
    address_id: str
    customer_id: str
    address_type: str
    full_name: str
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    address_line_1: str
    address_line_2: Optional[str] = None
    landmark: Optional[str] = None
    city: str
    state: str
    postal_code: str
    country: str
    is_default: bool
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
