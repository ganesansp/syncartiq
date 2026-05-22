"""ecommerce_api_tools.py — ADK tool functions that call the ecommerce backend REST API."""

from __future__ import annotations

import json
from typing import Any

import httpx

import config
from tools.pii_tools import mask_address_list

# Shared client — reused across calls to avoid per-call TLS/connection overhead.
# Timeout breakdown:
#   connect=5s  — local backend should accept connections immediately
#   read=30s    — first request after a cold start (BQ auth, FastAPI init) can be slow
_TIMEOUT = httpx.Timeout(connect=5.0, read=30.0, write=10.0, pool=5.0)
_client: httpx.Client | None = None


def _get_client() -> httpx.Client:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.Client(timeout=_TIMEOUT)
    return _client


def _base() -> str:
    return config.ECOMMERCE_API_URL.rstrip("/")


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ── Cart ──────────────────────────────────────────────────────────────────────

def get_cart(token: str) -> str:
    """Fetch the user's active cart. Returns JSON cart object."""
    client = _get_client()
    r = client.get(f"{_base()}/cart", headers=_headers(token))
    r.raise_for_status()
    return r.text


def add_to_cart(token: str, product_id: str, sku: str, quantity: int = 1) -> str:
    """Add a product to the user's cart. Returns updated cart JSON."""
    client = _get_client()
    r = client.post(
        f"{_base()}/cart/items",
        headers=_headers(token),
        json={"product_id": product_id, "sku": sku, "quantity": quantity},
    )
    r.raise_for_status()
    return r.text


def remove_from_cart(token: str, cart_item_id: str) -> str:
    """Remove an item from the cart. Returns updated cart JSON."""
    client = _get_client()
    r = client.delete(
        f"{_base()}/cart/items/{cart_item_id}",
        headers=_headers(token),
    )
    r.raise_for_status()
    return r.text


def update_cart_item_quantity(token: str, cart_item_id: str, quantity: int) -> str:
    """Update item quantity in cart. Returns updated cart JSON."""
    client = _get_client()
    r = client.patch(
        f"{_base()}/cart/items/{cart_item_id}",
        headers=_headers(token),
        json={"quantity": quantity},
    )
    r.raise_for_status()
    return r.text


# ── Checkout ──────────────────────────────────────────────────────────────────

def initiate_checkout(token: str) -> str:
    """Start a checkout session from the active cart. Returns checkout session JSON."""
    client = _get_client()
    r = client.post(f"{_base()}/checkout/session", headers=_headers(token))
    r.raise_for_status()
    return r.text


def get_checkout_session(token: str, checkout_session_id: str) -> str:
    """Fetch a checkout session by ID. Returns JSON with grand_total, payment_method_code, etc."""
    client = _get_client()
    r = client.get(f"{_base()}/checkout/session/{checkout_session_id}", headers=_headers(token))
    r.raise_for_status()
    return r.text


def set_shipping_address(token: str, checkout_session_id: str, address_id: str) -> str:
    """Set shipping address on a checkout session. Returns updated checkout JSON."""
    client = _get_client()
    r = client.put(
        f"{_base()}/checkout/session/{checkout_session_id}/shipping-address",
        headers=_headers(token),
        json={"address_id": address_id},
    )
    r.raise_for_status()
    return r.text


def set_shipping_method(token: str, checkout_session_id: str, shipping_method_code: str) -> str:
    """Set shipping method on a checkout session. Returns updated checkout JSON."""
    client = _get_client()
    r = client.put(
        f"{_base()}/checkout/session/{checkout_session_id}/shipping-method",
        headers=_headers(token),
        json={"shipping_method_code": shipping_method_code},
    )
    r.raise_for_status()
    return r.text


def set_billing_address(token: str, checkout_session_id: str, address_id: str) -> str:
    """Set billing address on a checkout session. Returns updated checkout JSON."""
    client = _get_client()
    r = client.put(
        f"{_base()}/checkout/session/{checkout_session_id}/billing-address",
        headers=_headers(token),
        json={"address_id": address_id},
    )
    r.raise_for_status()
    return r.text


def set_payment_method(token: str, checkout_session_id: str, payment_method_code: str) -> str:
    """Set payment method on a checkout session. Returns updated checkout JSON."""
    client = _get_client()
    r = client.put(
        f"{_base()}/checkout/session/{checkout_session_id}/payment-method",
        headers=_headers(token),
        json={"payment_method_code": payment_method_code},
    )
    r.raise_for_status()
    return r.text


def place_order(token: str, checkout_session_id: str, notes: str = "") -> str:
    """Complete checkout and place the order. Returns order confirmation JSON."""
    client = _get_client()
    r = client.post(
        f"{_base()}/checkout/session/{checkout_session_id}/place-order",
        headers=_headers(token),
        json={"notes": notes},
    )
    r.raise_for_status()
    return r.text


# ── Reference data ────────────────────────────────────────────────────────────

def get_saved_addresses(token: str) -> str:
    """Get user's saved addresses (city/state/postal only — PII masked). Returns JSON list."""
    client = _get_client()
    r = client.get(f"{_base()}/account/addresses", headers=_headers(token))
    r.raise_for_status()
    addresses = r.json()
    masked = mask_address_list(addresses if isinstance(addresses, list) else [])
    return json.dumps(masked)


def get_shipping_methods(token: str) -> str:
    """Get available shipping methods. Returns JSON list."""
    client = _get_client()
    r = client.get(f"{_base()}/shipping-methods", headers=_headers(token))
    r.raise_for_status()
    return r.text


def get_payment_methods(token: str) -> str:
    """Get available payment methods. Returns JSON list."""
    client = _get_client()
    r = client.get(f"{_base()}/payment-methods", headers=_headers(token))
    r.raise_for_status()
    return r.text


def get_checkout_defaults(token: str) -> str:
    """Get the user's saved checkout defaults and whether fast checkout is available.

    Returns a plain-English summary followed by the raw values so the agent knows
    exactly what to do without having to evaluate null fields itself.
    """
    client = _get_client()
    r = client.get(f"{_base()}/account/checkout-defaults", headers=_headers(token))
    r.raise_for_status()
    d = r.json()

    shipping_addr  = d.get("default_shipping_address_id")
    billing_addr   = d.get("default_billing_address_id")
    shipping_meth  = d.get("default_shipping_method_code")
    payment_meth   = d.get("default_payment_method_code")

    all_set = all([shipping_addr, billing_addr, shipping_meth, payment_meth])

    if all_set:
        summary = (
            "FAST CHECKOUT IS AVAILABLE — all four defaults are set. "
            "Do NOT ask the user for address, shipping method, or payment method. "
            "Show a confirmation summary and wait for 'confirm'."
        )
    else:
        missing = [
            name for name, val in [
                ("default_shipping_address_id", shipping_addr),
                ("default_billing_address_id",  billing_addr),
                ("default_shipping_method_code", shipping_meth),
                ("default_payment_method_code",  payment_meth),
            ] if not val
        ]
        summary = (
            f"GUIDED CHECKOUT REQUIRED — the following defaults are not set: {', '.join(missing)}. "
            "Delegate to shipping_agent and/or payment_agent to collect the missing information."
        )

    return json.dumps({
        "fast_checkout_available": all_set,
        "summary": summary,
        "default_shipping_address_id":  shipping_addr,
        "default_billing_address_id":   billing_addr,
        "default_shipping_method_code": shipping_meth,
        "default_payment_method_code":  payment_meth,
    })


def get_order_details(token: str, order_id: str) -> str:
    """Get full details for a specific order. Returns JSON order object."""
    client = _get_client()
    r = client.get(f"{_base()}/orders/{order_id}", headers=_headers(token))
    r.raise_for_status()
    return r.text
