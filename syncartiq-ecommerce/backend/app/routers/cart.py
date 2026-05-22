from __future__ import annotations

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.dependencies import get_current_user, get_db
from app.schemas.cart import AddCartItemRequest, CartResponse, UpdateCartItemRequest
from app.services.cart_service import CartService

router = APIRouter()


@router.get("", response_model=CartResponse)
def get_cart(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return CartService(db).get_or_create_cart(user_id)


@router.post("/items", response_model=CartResponse, status_code=200)
def add_item(
    req: AddCartItemRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CartService(db).add_item(user_id, req.product_id, req.quantity)


@router.put("/items/{cart_item_id}", response_model=CartResponse)
def update_item(
    cart_item_id: str,
    req: UpdateCartItemRequest,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CartService(db).update_item(user_id, cart_item_id, req.quantity)


@router.delete("/items/{cart_item_id}", response_model=CartResponse)
def remove_item(
    cart_item_id: str,
    user_id: str = Depends(get_current_user),
    db: bigquery.Client = Depends(get_db),
):
    return CartService(db).remove_item(user_id, cart_item_id)


@router.delete("", response_model=CartResponse)
def clear_cart(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return CartService(db).clear_cart(user_id)
