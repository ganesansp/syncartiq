from __future__ import annotations

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.dependencies import get_current_user, get_db
from app.schemas.checkout import (
    CheckoutSessionResponse,
    PlaceOrderRequest,
    SetBillingAddressRequest,
    SetPaymentMethodRequest,
    SetShippingAddressRequest,
    SetShippingMethodRequest,
)
from app.services.checkout_service import CheckoutService

router = APIRouter()


@router.post("/session", response_model=CheckoutSessionResponse, status_code=201)
def create_session(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return CheckoutService(db).create_session(user_id)


@router.get("/session/{session_id}", response_model=CheckoutSessionResponse)
def get_session(
    session_id: str,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).get_session(session_id, user_id)


@router.put("/session/{session_id}/shipping-address", response_model=CheckoutSessionResponse)
def set_shipping_address(
    session_id: str,
    req: SetShippingAddressRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).set_shipping_address(session_id, user_id, req.address_id)


@router.put("/session/{session_id}/billing-address", response_model=CheckoutSessionResponse)
def set_billing_address(
    session_id: str,
    req: SetBillingAddressRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).set_billing_address(session_id, user_id, req.address_id)


@router.put("/session/{session_id}/shipping-method", response_model=CheckoutSessionResponse)
def set_shipping_method(
    session_id: str,
    req: SetShippingMethodRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).set_shipping_method(session_id, user_id, req.shipping_method_code)


@router.put("/session/{session_id}/payment-method", response_model=CheckoutSessionResponse)
def set_payment_method(
    session_id: str,
    req: SetPaymentMethodRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).set_payment_method(session_id, user_id, req.payment_method_code)


@router.post("/session/{session_id}/place-order")
def place_order(
    session_id: str,
    req: PlaceOrderRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CheckoutService(db).place_order(session_id, user_id, req.notes)
