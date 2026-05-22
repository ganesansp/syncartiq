"""bigquery_tools.py — ADK tool functions for reading order/product data from BigQuery."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from google.cloud import bigquery

import config
from tools.pii_tools import mask_email, mask_phone, mask_address_list, mask_name, mask_address_line

_client: bigquery.Client | None = None


def _bq() -> bigquery.Client:
    global _client
    if _client is None:
        _client = bigquery.Client(project=config.GCP_PROJECT_ID)
    return _client


def _tbl(name: str) -> str:
    return f"`{config.GCP_PROJECT_ID}.{config.BQ_DATASET}.{name}`"


# ── Public ADK tool functions ─────────────────────────────────────────────────

def get_order_history(app_user_id: str, limit: int = 20) -> str:
    """
    Fetch the last `limit` orders for a user (most recent first).
    Returns a JSON string with order summaries.
    PII: customer_email and customer_phone_number are masked.
    """
    sql = f"""
        SELECT
            o.order_id,
            o.order_number,
            o.order_date,
            o.order_status,
            o.payment_status,
            o.grand_total,
            o.currency_code,
            o.subtotal_amount,
            o.shipping_amount,
            o.discount_amount,
            o.payment_method_code,
            o.shipping_method_code,
            ARRAY_AGG(STRUCT(
                oi.order_item_id,
                oi.product_id,
                oi.sku,
                oi.product_name_snapshot,
                oi.brand_name_snapshot,
                oi.unit_price_inr,
                oi.quantity,
                oi.line_total_inr
            )) AS items
        FROM {_tbl("orders")} o
        LEFT JOIN {_tbl("order_items")} oi USING (order_id)
        WHERE o.app_user_id = @uid
        GROUP BY 1,2,3,4,5,6,7,8,9,10,11,12
        ORDER BY o.order_date DESC
        LIMIT @lim
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("uid", "STRING", app_user_id),
            bigquery.ScalarQueryParameter("lim", "INT64", limit),
        ]
    )
    rows = list(_bq().query(sql, job_config=job_config).result())

    orders = []
    for r in rows:
        order_date = r.order_date
        if hasattr(order_date, "isoformat"):
            order_date = order_date.isoformat()
        orders.append({
            "order_id": r.order_id,
            "order_number": r.order_number,
            "order_date": order_date,
            "order_status": r.order_status,
            "payment_status": r.payment_status,
            "grand_total": r.grand_total,
            "currency_code": r.currency_code,
            "items": [dict(i) for i in (r["items"] or [])],
        })
    return json.dumps(orders, default=str)


def get_replenishment_recommendations(app_user_id: str) -> str:
    """
    Identify products likely due for replenishment based on last purchase date
    and the product's avg_usage_days field.
    Returns JSON list of recommendations sorted by urgency.
    """
    sql = f"""
        WITH last_purchase AS (
            SELECT
                oi.product_id,
                oi.product_name_snapshot,
                oi.sku,
                MAX(o.order_date) AS last_ordered_at,
                SUM(oi.quantity) AS total_qty_purchased
            FROM {_tbl("orders")} o
            JOIN {_tbl("order_items")} oi USING (order_id)
            WHERE o.app_user_id = @uid
              AND o.order_status NOT IN ('cancelled', 'returned')
            GROUP BY 1, 2, 3
        )
        SELECT
            lp.product_id,
            lp.product_name_snapshot AS product_name,
            lp.sku,
            p.brand_name,
            p.price_inr,
            p.mrp_inr,
            p.product_image,
            IFNULL(p.avg_usage_days, 30) AS avg_usage_days,
            p.stock_status,
            p.average_rating,
            lp.last_ordered_at,
            lp.total_qty_purchased,
            DATE_DIFF(CURRENT_DATE(), DATE(lp.last_ordered_at), DAY) AS days_since_purchase,
            DATE_DIFF(CURRENT_DATE(), DATE(lp.last_ordered_at), DAY) - IFNULL(p.avg_usage_days, 30) AS urgency_score
        FROM last_purchase lp
        JOIN {_tbl("products")} p ON p.product_id = lp.product_id
        WHERE p.is_active = TRUE
          AND p.stock_status = 'in_stock'
        ORDER BY urgency_score DESC
        LIMIT 5
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("uid", "STRING", app_user_id),
        ]
    )
    rows = list(_bq().query(sql, job_config=job_config).result())

    recs = []
    for r in rows:
        days_since = r.days_since_purchase or 0
        avg_days = r.avg_usage_days or 30
        urgency_score = r.urgency_score if r.urgency_score is not None else (days_since - avg_days)
        last_ordered_at = r.last_ordered_at
        if hasattr(last_ordered_at, "isoformat"):
            last_ordered_at = last_ordered_at.isoformat()
        recs.append({
            "product_id": r.product_id,
            "product_name": r.product_name,
            "sku": r.sku,
            "brand_name": r.brand_name,
            "price_inr": r.price_inr,
            "mrp_inr": r.mrp_inr,
            "product_image": r.product_image,
            "avg_usage_days": avg_days,
            "days_since_purchase": days_since,
            "urgency_score": urgency_score,
            "status": "overdue" if urgency_score > 0 else "upcoming",
            "stock_status": r.stock_status,
            "average_rating": r.average_rating,
            "last_ordered_at": last_ordered_at,
        })
    return json.dumps(recs, default=str)


def get_shipping_addresses(app_user_id: str) -> str:
    """
    Return this user's saved shipping addresses ranked by how often each has
    been used in past orders (most-used first, default address as tiebreaker).
    Includes full_name and address_line_1 so the customer can identify them.
    Returns a JSON list.
    """
    sql = f"""
        SELECT
            ca.address_id,
            ca.full_name,
            ca.address_line_1,
            ca.city,
            ca.state,
            ca.postal_code,
            ca.country,
            ca.is_default,
            ca.address_type,
            COUNT(o.order_id) AS times_used
        FROM {_tbl("customer_addresses")} ca
        JOIN {_tbl("customer_profiles")} cp ON ca.customer_id = cp.customer_id
        LEFT JOIN {_tbl("orders")} o
            ON  o.shipping_address_id = ca.address_id
            AND o.app_user_id         = @uid
            AND o.order_status NOT IN ('cancelled', 'returned')
        WHERE cp.app_user_id = @uid
          AND ca.is_active   = TRUE
        GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9
        ORDER BY times_used DESC, ca.is_default DESC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter("uid", "STRING", app_user_id)]
    )
    rows = list(_bq().query(sql, job_config=job_config).result())
    return json.dumps([
        {
            "address_id":     r.address_id,
            "full_name":      mask_name(r.full_name or ""),
            "address_line_1": mask_address_line(r.address_line_1 or ""),
            "city":           r.city,
            "state":          r.state,
            "postal_code":    r.postal_code,
            "country":        r.country,
            "is_default":     r.is_default,
            "address_type":   r.address_type,
            "times_used":     r.times_used,
        }
        for r in rows
    ], default=str)


def get_product_details(product_ids: list[str]) -> str:
    """Fetch product details for a list of product_ids. Returns JSON list."""
    if not product_ids:
        return json.dumps([])
    placeholders = ", ".join(f"'{pid}'" for pid in product_ids[:20])
    sql = f"""
        SELECT
            product_id, product_name, sku, brand_name, category_id,
            price_inr, mrp_inr, product_image, stock_status,
            average_rating, review_count, avg_usage_days,
            package_unit, package_value, unit_display_label
        FROM {_tbl("products")}
        WHERE product_id IN ({placeholders})
          AND is_active = TRUE
    """
    rows = list(_bq().query(sql).result())
    return json.dumps([dict(r) for r in rows], default=str)


def get_most_reviewed_products(query: str, limit: int = 5) -> str:
    """
    Returns active products matching `query` that have the most positive reviews
    (average_rating >= 4.0), ranked by review_count descending then rating descending.
    Use this when the user asks for top-rated or most-reviewed products for a specific item.
    """
    sql = f"""
        SELECT
            p.product_id, p.product_name, p.sku, p.brand_name,
            p.price_inr, p.mrp_inr, p.product_image,
            p.average_rating, p.review_count
        FROM {_tbl("products")} p
        WHERE p.is_active = TRUE
          AND (LOWER(p.product_name) LIKE LOWER(@q)
               OR LOWER(p.brand_name) LIKE LOWER(@q))
          AND p.average_rating >= 4.0
          AND p.review_count > 0
        ORDER BY p.review_count DESC, p.average_rating DESC
        LIMIT @lim
    """
    rows = list(
        _bq().query(sql, job_config=bigquery.QueryJobConfig(query_parameters=[
            bigquery.ScalarQueryParameter("q", "STRING", f"%{query}%"),
            bigquery.ScalarQueryParameter("lim", "INT64", limit),
        ])).result()
    )
    return json.dumps([dict(r) for r in rows], default=str)


def get_trending_products(limit: int = 5) -> str:
    """
    Returns the most-ordered active products across all customers in the last 30 days.
    Useful for answering 'what's trending' or 'what are others buying' queries.
    """
    sql = f"""
        SELECT
            p.product_id, p.product_name, p.sku, p.brand_name,
            p.price_inr, p.mrp_inr, p.product_image,
            p.average_rating, p.review_count,
            COUNT(DISTINCT o.order_id) AS recent_order_count
        FROM {_tbl("order_items")} oi
        JOIN {_tbl("orders")} o USING (order_id)
        JOIN {_tbl("products")} p ON oi.product_id = p.product_id
        WHERE o.order_date >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
          AND o.order_status NOT IN ('cancelled', 'refunded')
          AND p.is_active = TRUE
        GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9
        ORDER BY recent_order_count DESC
        LIMIT @lim
    """
    rows = list(
        _bq().query(sql, job_config=bigquery.QueryJobConfig(query_parameters=[
            bigquery.ScalarQueryParameter("lim", "INT64", limit),
        ])).result()
    )
    return json.dumps([dict(r) for r in rows], default=str)


def search_products(query: str, category_name: str = "", limit: int = 10) -> str:
    """
    Full-text search on product_name and brand_name.
    Optionally filter by category name. Returns JSON list.
    """
    cat_filter = ""
    params: list[bigquery.ScalarQueryParameter] = [
        bigquery.ScalarQueryParameter("q", "STRING", f"%{query}%"),
        bigquery.ScalarQueryParameter("lim", "INT64", limit),
    ]
    if category_name:
        cat_filter = "AND c.category_name = @cat"
        params.append(bigquery.ScalarQueryParameter("cat", "STRING", category_name))

    sql = f"""
        SELECT
            p.product_id, p.product_name, p.sku, p.brand_name,
            p.price_inr, p.mrp_inr, p.product_image, p.stock_status,
            p.average_rating, p.review_count, p.avg_usage_days,
            c.category_name
        FROM {_tbl("products")} p
        LEFT JOIN {_tbl("categories")} c USING (category_id)
        WHERE p.is_active = TRUE
          AND (LOWER(p.product_name) LIKE LOWER(@q)
               OR LOWER(p.brand_name) LIKE LOWER(@q))
          {cat_filter}
        ORDER BY p.average_rating DESC
        LIMIT @lim
    """
    rows = list(
        _bq().query(sql, job_config=bigquery.QueryJobConfig(query_parameters=params)).result()
    )
    return json.dumps([dict(r) for r in rows], default=str)
