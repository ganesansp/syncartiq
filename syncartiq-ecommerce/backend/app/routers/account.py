from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.dependencies import get_current_user, get_db
from app.schemas.customer import (
    AddressCreate,
    AddressResponse,
    AddressUpdate,
    CheckoutDefaultsResponse,
    CheckoutDefaultsUpdate,
    CustomerProfileResponse,
    CustomerProfileUpdate,
)
from app.services.customer_service import CustomerService

router = APIRouter()


@router.get("/profile", response_model=CustomerProfileResponse)
def get_profile(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return CustomerService(db).get_or_create_profile(user_id)


@router.put("/profile", response_model=CustomerProfileResponse)
def update_profile(
    req: CustomerProfileUpdate,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CustomerService(db).update_profile(user_id, req.model_dump(exclude_none=True))


@router.get("/addresses", response_model=List[AddressResponse])
def list_addresses(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return CustomerService(db).list_addresses(user_id)


@router.post("/addresses", response_model=AddressResponse, status_code=201)
def add_address(
    req: AddressCreate,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CustomerService(db).add_address(user_id, req)


@router.put("/addresses/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: str,
    req: AddressUpdate,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CustomerService(db).update_address(user_id, address_id, req)


@router.delete("/addresses/{address_id}", status_code=204)
def delete_address(
    address_id: str,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    CustomerService(db).delete_address(user_id, address_id)


@router.get("/checkout-defaults", response_model=CheckoutDefaultsResponse)
def get_checkout_defaults(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    profile = CustomerService(db).get_or_create_profile(user_id)
    return {
        "default_shipping_address_id": profile.get("default_shipping_address_id"),
        "default_billing_address_id": profile.get("default_billing_address_id"),
        "default_shipping_method_code": profile.get("default_shipping_method_code"),
        "default_payment_method_code": profile.get("default_payment_method_code"),
    }


@router.put("/checkout-defaults", response_model=CheckoutDefaultsResponse)
def update_checkout_defaults(
    req: CheckoutDefaultsUpdate,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    updates = req.model_dump(exclude_none=True)
    profile = CustomerService(db).update_profile(user_id, updates)
    return {
        "default_shipping_address_id": profile.get("default_shipping_address_id"),
        "default_billing_address_id": profile.get("default_billing_address_id"),
        "default_shipping_method_code": profile.get("default_shipping_method_code"),
        "default_payment_method_code": profile.get("default_payment_method_code"),
    }
