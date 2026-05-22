from __future__ import annotations

import logging
import random
import string
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.config import settings
from app.repositories.cart_repository import CartRepository
from app.repositories.checkout_repository import CheckoutRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.services.customer_service import CustomerService

logger = logging.getLogger(__name__)


def _generate_order_number() -> str:
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD-{date_str}-{suffix}"


class CheckoutService:
    def __init__(self, db: bigquery.Client):
        self.checkout_repo = CheckoutRepository(db)
        self.cart_repo = CartRepository(db)
        self.customer_repo = CustomerRepository(db)
        self.order_repo = OrderRepository(db)
        self.customer_svc = CustomerService(db)

    def _get_session_or_404(self, session_id: str, user_id: str) -> dict:
        session = self.checkout_repo.find_session(session_id)
        if not session or session["app_user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkout session not found.")
        if session["checkout_status"] == "completed":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This checkout session is already completed.")
        return session

    def create_session(self, user_id: str) -> dict:
        cart = self.cart_repo.find_active_cart(user_id)
        if not cart:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active cart found.")
        items = self.cart_repo.get_cart_items(cart["cart_id"])
        if not items:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty.")

        profile = self.customer_repo.find_profile_by_user(user_id)
        customer_id = profile["customer_id"] if profile else None

        subtotal = sum(i["line_total_inr"] for i in items)
        tax = round(subtotal * settings.TAX_RATE, 2)
        grand_total = round(subtotal + tax, 2)
        now = datetime.now(timezone.utc).isoformat()
        session_id = str(uuid.uuid4())

        session_row = {
            "checkout_session_id": session_id,
            "cart_id": cart["cart_id"],
            "app_user_id": user_id,
            "customer_id": customer_id,
            "checkout_status": "initiated",
            "shipping_address_id": None,
            "billing_address_id": None,
            "shipping_method_code": None,
            "shipping_method_name": None,
            "payment_method_code": None,
            "payment_method_name": None,
            "subtotal_amount": round(subtotal, 2),
            "tax_amount": tax,
            "shipping_amount": 0.0,
            "discount_amount": 0.0,
            "grand_total": grand_total,
            "started_at": now,
            "completed_at": None,
            "created_at": now,
            "updated_at": now,
        }
        self.checkout_repo.create_session(session_row)
        return session_row

    def get_session(self, session_id: str, user_id: str) -> dict:
        session = self.checkout_repo.find_session(session_id)
        if not session or session["app_user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkout session not found.")
        return session

    def set_shipping_address(self, session_id: str, user_id: str, address_id: str) -> dict:
        session = self._get_session_or_404(session_id, user_id)
        # Verify address belongs to user
        self.customer_svc.get_address(user_id, address_id)
        now = datetime.now(timezone.utc).isoformat()
        # Default billing to shipping unless the customer has explicitly set one already
        updates = {"shipping_address_id": address_id, "updated_at": now}
        if not session.get("billing_address_id"):
            updates["billing_address_id"] = address_id
        self.checkout_repo.update_session(session_id, updates)
        return self.checkout_repo.find_session(session_id)

    def set_billing_address(self, session_id: str, user_id: str, address_id: str) -> dict:
        session = self._get_session_or_404(session_id, user_id)
        self.customer_svc.get_address(user_id, address_id)
        now = datetime.now(timezone.utc).isoformat()
        self.checkout_repo.update_session(session_id, {"billing_address_id": address_id, "updated_at": now})
        return self.checkout_repo.find_session(session_id)

    def set_shipping_method(self, session_id: str, user_id: str, method_code: str) -> dict:
        session = self._get_session_or_404(session_id, user_id)
        method = self.checkout_repo.find_shipping_method(method_code)
        if not method:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid shipping method.")
        shipping_charge = method.get("base_charge", 0.0)
        grand_total = round(session["subtotal_amount"] + session["tax_amount"] + shipping_charge, 2)
        now = datetime.now(timezone.utc).isoformat()
        self.checkout_repo.update_session(session_id, {
            "shipping_method_code": method_code,
            "shipping_method_name": method.get("shipping_method_name"),
            "shipping_amount": shipping_charge,
            "grand_total": grand_total,
            "updated_at": now,
        })
        return self.checkout_repo.find_session(session_id)

    def set_payment_method(self, session_id: str, user_id: str, method_code: str) -> dict:
        session = self._get_session_or_404(session_id, user_id)
        method = self.checkout_repo.find_payment_method(method_code)
        if not method:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment method.")
        now = datetime.now(timezone.utc).isoformat()
        self.checkout_repo.update_session(session_id, {
            "payment_method_code": method_code,
            "payment_method_name": method.get("payment_method_name"),
            "updated_at": now,
        })
        return self.checkout_repo.find_session(session_id)

    def place_order(self, session_id: str, user_id: str, notes: str = None) -> dict:
        session = self._get_session_or_404(session_id, user_id)

        # If billing address was never explicitly set, default it to shipping address
        if not session.get("billing_address_id") and session.get("shipping_address_id"):
            now = datetime.now(timezone.utc).isoformat()
            self.checkout_repo.update_session(
                session_id,
                {"billing_address_id": session["shipping_address_id"], "updated_at": now},
            )
            session["billing_address_id"] = session["shipping_address_id"]

        # Validate session is ready
        missing = []
        if not session.get("shipping_address_id"):
            missing.append("shipping address")
        if not session.get("shipping_method_code"):
            missing.append("shipping method")
        if not session.get("billing_address_id"):
            missing.append("billing address")
        if not session.get("payment_method_code"):
            missing.append("payment method")
        if missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing required checkout fields: {', '.join(missing)}",
            )

        cart_items = self.cart_repo.get_cart_items(session["cart_id"])
        if not cart_items:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty.")

        # Determine payment status
        method_code = session.get("payment_method_code", "")
        payment_status = "pending" if method_code == "COD" else "mock_authorized"

        now = datetime.now(timezone.utc).isoformat()
        order_id = str(uuid.uuid4())
        order_number = _generate_order_number()

        profile = self.customer_repo.find_profile_by_user(user_id)
        customer_id = profile["customer_id"] if profile else None

        order_row = {
            "order_id": order_id,
            "order_number": order_number,
            "customer_id": customer_id,
            "app_user_id": user_id,
            "checkout_session_id": session_id,
            "order_date": now,
            "order_status": "confirmed",
            "shipping_address_id": session["shipping_address_id"],
            "billing_address_id": session["billing_address_id"],
            "shipping_method_code": session.get("shipping_method_code"),
            "payment_method_code": session.get("payment_method_code"),
            "payment_status": payment_status,
            "currency_code": "INR",
            "subtotal_amount": session["subtotal_amount"],
            "tax_amount": session["tax_amount"],
            "shipping_amount": session["shipping_amount"],
            "discount_amount": session["discount_amount"],
            "grand_total": session["grand_total"],
            "customer_email": profile.get("email") if profile else None,
            "customer_phone_number": profile.get("phone_number") if profile else None,
            "notes": notes,
            "created_at": now,
            "updated_at": now,
        }
        self.order_repo.create_order(order_row)

        # Create order items
        for item in cart_items:
            order_item_id = str(uuid.uuid4())
            order_item_row = {
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": item.get("product_id"),
                "sku": item.get("sku"),
                "product_name_snapshot": item.get("product_name_snapshot", ""),
                "brand_name_snapshot": None,
                "product_image_snapshot": item.get("product_image_snapshot"),
                "package_unit_snapshot": None,
                "package_value_snapshot": None,
                "unit_price_inr": item["unit_price_inr"],
                "quantity": item["quantity"],
                "line_total_inr": item["line_total_inr"],
                "created_at": now,
                "updated_at": now,
            }
            self.order_repo.create_order_item(order_item_row)

        # Status history entry
        history_id = str(uuid.uuid4())
        self.order_repo.create_status_history({
            "order_status_history_id": history_id,
            "order_id": order_id,
            "old_status": None,
            "new_status": "confirmed",
            "changed_at": now,
            "changed_by": "system",
            "remarks": "Order placed successfully.",
        })

        # Mark cart as checked out
        self.cart_repo.mark_cart_checked_out(session["cart_id"])
        # Mark session as completed
        self.checkout_repo.update_session(session_id, {"checkout_status": "completed", "completed_at": now, "updated_at": now})

        return self.order_repo.find_order_by_id(order_id, user_id)
