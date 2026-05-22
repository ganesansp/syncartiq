"""
DataValidator
Validates referential integrity and business rules across all generated tables.
"""

import logging
from typing import Dict, List, Set

from models.schemas import (
    AppUser, Category, CustomerAddress, CustomerProfile,
    Order, OrderItem, Product, ProductReview,
)

logger = logging.getLogger(__name__)


class DataValidator:

    def __init__(self) -> None:
        self.errors: List[str] = []

    # ──────────────────────────────────────────
    # Catalog
    # ──────────────────────────────────────────

    def validate_catalog(
        self,
        categories: List[Category],
        products:   List[Product],
        reviews:    List[ProductReview],
    ) -> bool:
        self.errors = []

        leaf_ids    = {c.category_id for c in categories if c.is_leaf}
        all_cat_ids = {c.category_id for c in categories}
        product_ids = {p.product_id  for p in products}

        for p in products:
            if p.category_id not in leaf_ids:
                self.errors.append(
                    f"Product {p.product_id!r} → non-leaf category {p.category_id!r}."
                )

        for p in products:
            expected = _stock_status(p.stock_value)
            if p.stock_status != expected:
                self.errors.append(
                    f"Product {p.product_id!r}: stock_status={p.stock_status!r} "
                    f"but stock_value={p.stock_value} → expected {expected!r}."
                )

        for r in reviews:
            if r.product_id not in product_ids:
                self.errors.append(
                    f"Review {r.review_id!r} → unknown product {r.product_id!r}."
                )
            if r.sentiment == "negative":
                self.errors.append(
                    f"Review {r.review_id!r} has sentiment='negative' (not allowed)."
                )

        for c in categories:
            if c.parent_category_id and c.parent_category_id not in all_cat_ids:
                self.errors.append(
                    f"Category {c.category_id!r} → unknown parent {c.parent_category_id!r}."
                )

        _detect_cycles(categories, self.errors)
        self._log("CATALOG", len(categories), len(products), len(reviews))
        return not self.errors

    # ──────────────────────────────────────────
    # Orders
    # ──────────────────────────────────────────

    def validate_orders(
        self,
        app_users:   List[AppUser],
        profiles:    List[CustomerProfile],
        addresses:   List[CustomerAddress],
        orders:      List[Order],
        order_items: List[OrderItem],
        product_ids: Set[str],
    ) -> bool:
        self.errors = []

        user_ids  = {u.app_user_id  for u in app_users}
        cust_ids  = {p.customer_id  for p in profiles}
        addr_ids  = {a.address_id   for a in addresses}
        order_ids = {o.order_id     for o in orders}

        for o in orders:
            if o.app_user_id not in user_ids:
                self.errors.append(f"Order {o.order_id!r} → unknown app_user {o.app_user_id!r}.")
            if o.shipping_address_id and o.shipping_address_id not in addr_ids:
                self.errors.append(f"Order {o.order_id!r} → invalid shipping_address_id.")
            if o.billing_address_id and o.billing_address_id not in addr_ids:
                self.errors.append(f"Order {o.order_id!r} → invalid billing_address_id.")

        for item in order_items:
            if item.order_id not in order_ids:
                self.errors.append(f"Item {item.order_item_id!r} → unknown order {item.order_id!r}.")
            if item.product_id and item.product_id not in product_ids:
                self.errors.append(f"Item {item.order_item_id!r} → unknown product {item.product_id!r}.")
            expected_line = round(item.quantity * item.unit_price_inr, 2)
            if abs(item.line_total_inr - expected_line) > 0.02:
                self.errors.append(
                    f"Item {item.order_item_id!r}: line_total={item.line_total_inr} "
                    f"!= qty×price={expected_line}."
                )

        items_by_order: Dict[str, List[OrderItem]] = {}
        for item in order_items:
            items_by_order.setdefault(item.order_id, []).append(item)

        for o in orders:
            subtotal = round(sum(i.line_total_inr for i in items_by_order.get(o.order_id, [])), 2)
            if abs(o.subtotal_amount - subtotal) > 0.02:
                self.errors.append(
                    f"Order {o.order_id!r}: subtotal={o.subtotal_amount} != sum(items)={subtotal}."
                )
            expected_total = round(o.subtotal_amount + o.tax_amount + o.shipping_amount, 2)
            if abs(o.grand_total - expected_total) > 0.02:
                self.errors.append(
                    f"Order {o.order_id!r}: grand_total={o.grand_total} != sub+tax+ship={expected_total}."
                )

        for u in app_users:
            if not u.email or u.email.count("@") != 1:
                self.errors.append(f"AppUser {u.app_user_id!r} has invalid email: {u.email!r}.")

        self._log("ORDERS", len(app_users), len(orders), len(order_items))
        return not self.errors

    def _log(self, ctx: str, *counts: int) -> None:
        if self.errors:
            for e in self.errors:
                logger.error("[%s] %s", ctx, e)
            logger.error("[%s] FAILED — %d error(s).", ctx, len(self.errors))
        else:
            logger.info("[%s] PASSED — %s", ctx, " / ".join(str(c) for c in counts))


def _stock_status(v: int) -> str:
    if v == 0:   return "out_of_stock"
    if v <= 20:  return "low_stock"
    return "in_stock"


def _detect_cycles(cats: List[Category], errors: List[str]) -> None:
    m = {c.category_id: c for c in cats}

    def has_cycle(cid: str, seen: set) -> bool:
        if cid in seen:
            return True
        seen.add(cid)
        c = m.get(cid)
        return bool(c and c.parent_category_id and has_cycle(c.parent_category_id, seen))

    for c in cats:
        if has_cycle(c.category_id, set()):
            errors.append(f"Cycle detected at category {c.category_id!r}.")
