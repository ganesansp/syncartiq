from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.dependencies import get_db
from app.repositories.checkout_repository import CheckoutRepository
from app.schemas.checkout import PaymentMethodResponse, ShippingMethodResponse

router = APIRouter()


@router.get("/shipping-methods", response_model=List[ShippingMethodResponse])
def list_shipping_methods(db: bigquery.Client = Depends(get_db)):
    return CheckoutRepository(db).list_shipping_methods()


@router.get("/payment-methods", response_model=List[PaymentMethodResponse])
def list_payment_methods(db: bigquery.Client = Depends(get_db)):
    return CheckoutRepository(db).list_payment_methods()
