from __future__ import annotations

import logging
from typing import Optional

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.config import settings
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository

logger = logging.getLogger(__name__)

TAX_RATE = settings.TAX_RATE


def _build_response(cart: dict, items: list) -> dict:
    subtotal = sum(i["line_total_inr"] for i in items)
    tax = round(subtotal * TAX_RATE, 2)
    grand_total = round(subtotal + tax + cart.get("shipping_amount", 0.0), 2)
    return {
        **cart,
        "subtotal_amount": round(subtotal, 2),
        "tax_amount": tax,
        "grand_total": grand_total,
        "item_count": len(items),
        "items": items,
    }


class CartService:
    def __init__(self, db: bigquery.Client):
        self.repo = CartRepository(db)
        self.product_repo = ProductRepository(db)

    def get_or_create_cart(self, user_id: str) -> dict:
        cart = self.repo.find_active_cart(user_id)
        if not cart:
            cart = self.repo.create_cart(user_id)
        items = self.repo.get_cart_items(cart["cart_id"])
        return _build_response(cart, items)

    def add_item(self, user_id: str, product_id: str, quantity: int) -> dict:
        cart = self.get_or_create_cart(user_id)
        product = self.product_repo.find_by_id(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        if product.get("stock_status") == "out_of_stock":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is out of stock.")

        price = float(product.get("price_inr") or 0.0)
        existing = self.repo.find_cart_item(cart["cart_id"], product_id)
        if existing:
            new_qty = existing["quantity"] + quantity
            self.repo.update_cart_item_quantity(existing["cart_item_id"], new_qty, price)
        else:
            self.repo.add_cart_item(
                cart_id=cart["cart_id"],
                product_id=product_id,
                sku=product.get("sku"),
                product_name_snapshot=product.get("product_name", ""),
                product_image_snapshot=product.get("product_image"),
                unit_price_inr=price,
                quantity=quantity,
                stock_status_snapshot=product.get("stock_status"),
            )

        fresh_cart = self.repo.find_active_cart(user_id)
        items = self.repo.get_cart_items(fresh_cart["cart_id"])
        response = _build_response(fresh_cart, items)
        self.repo.update_cart_totals(
            cart_id=fresh_cart["cart_id"],
            subtotal=response["subtotal_amount"],
            tax=response["tax_amount"],
            shipping=response.get("shipping_amount", 0.0),
            discount=response.get("discount_amount", 0.0),
            grand_total=response["grand_total"],
            item_count=response["item_count"],
        )
        return response

    def update_item(self, user_id: str, cart_item_id: str, quantity: int) -> dict:
        cart = self.get_or_create_cart(user_id)
        item = self.repo.find_cart_item_by_id(cart_item_id)
        if not item or item["cart_id"] != cart["cart_id"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")
        self.repo.update_cart_item_quantity(cart_item_id, quantity, item["unit_price_inr"])
        return self._refresh(user_id, cart["cart_id"])

    def remove_item(self, user_id: str, cart_item_id: str) -> dict:
        cart = self.get_or_create_cart(user_id)
        item = self.repo.find_cart_item_by_id(cart_item_id)
        if not item or item["cart_id"] != cart["cart_id"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")
        self.repo.delete_cart_item(cart_item_id)
        return self._refresh(user_id, cart["cart_id"])

    def clear_cart(self, user_id: str) -> dict:
        cart = self.get_or_create_cart(user_id)
        self.repo.delete_all_cart_items(cart["cart_id"])
        return self._refresh(user_id, cart["cart_id"])

    def _refresh(self, user_id: str, cart_id: str) -> dict:
        cart = self.repo.find_cart_by_id(cart_id)
        items = self.repo.get_cart_items(cart_id)
        response = _build_response(cart, items)
        self.repo.update_cart_totals(
            cart_id=cart_id,
            subtotal=response["subtotal_amount"],
            tax=response["tax_amount"],
            shipping=response.get("shipping_amount", 0.0),
            discount=response.get("discount_amount", 0.0),
            grand_total=response["grand_total"],
            item_count=response["item_count"],
        )
        return response
