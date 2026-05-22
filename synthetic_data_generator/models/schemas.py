"""
Dataclasses and BigQuery schemas matching the syncartiq_ecommerce dataset
(14 tables). The GAN platform writes directly to this dataset.
"""

from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

from google.cloud import bigquery


# ─────────────────────────────────────────────────
# Dataclasses
# ─────────────────────────────────────────────────

@dataclass
class Category:
    category_id:        str
    category_code:      str
    category_name:      str
    category_slug:      str
    parent_category_id: Optional[str]
    is_leaf:            bool
    level:              int
    path:               str
    description:        Optional[str]
    image_url:          Optional[str]
    is_active:          bool
    sort_order:         int
    created_at:         datetime
    updated_at:         datetime


@dataclass
class Product:
    product_id:          str
    product_code:        str
    sku:                 str
    product_name:        str
    product_slug:        str
    product_description: Optional[str]
    short_description:   Optional[str]
    product_image:       Optional[str]
    brand_name:          Optional[str]
    brand_code:          Optional[str]
    category_id:         str
    price_inr:           float
    mrp_inr:             float
    currency_code:       str
    stock_status:        str
    stock_value:         int
    package_unit:        str
    package_value:       float
    unit_display_label:  str
    avg_usage_days:      int          # master data: avg days between repurchases (set by catalog pipeline)
    average_rating:      float
    review_count:        int
    is_active:           bool
    is_searchable:       bool
    is_featured:         bool
    meta_title:          Optional[str]
    meta_description:    Optional[str]
    created_at:          datetime
    updated_at:          datetime


@dataclass
class ProductReview:
    review_id:         str
    product_id:        str
    app_user_id:       Optional[str]
    reviewed_by:       str
    review_title:      Optional[str]
    review_text:       Optional[str]
    rating:            float
    sentiment:         str
    is_verified_buyer: bool
    is_approved:       bool
    review_source:     str
    created_at:        datetime
    updated_at:        datetime


@dataclass
class AppUser:
    app_user_id:       str
    email:             str
    email_normalized:  str
    first_name:        Optional[str]
    last_name:         Optional[str]
    phone_number:      Optional[str]
    password_hash:     Optional[str]
    auth_provider:     str
    google_sub:        Optional[str]
    is_email_verified: bool
    is_active:         bool
    is_guest:          bool
    last_login_at:     Optional[datetime]
    created_at:        datetime
    updated_at:        datetime


@dataclass
class CustomerProfile:
    customer_id:                str
    app_user_id:                str
    customer_code:              str
    email:                      Optional[str]
    first_name:                 Optional[str]
    last_name:                  Optional[str]
    phone_number:               Optional[str]
    date_of_birth:              Optional[str]   # DATE stored as "YYYY-MM-DD"
    default_shipping_address_id: Optional[str]
    default_billing_address_id:  Optional[str]
    marketing_opt_in:           bool
    loyalty_status:             str
    created_at:                 datetime
    updated_at:                 datetime


@dataclass
class CustomerAddress:
    address_id:     str
    customer_id:    str
    address_type:   str
    full_name:      str
    phone_number:   Optional[str]
    company_name:   Optional[str]
    address_line_1: str
    address_line_2: Optional[str]
    landmark:       Optional[str]
    city:           str
    state:          str
    postal_code:    str
    country:        str
    is_default:     bool
    is_active:      bool
    created_at:     datetime
    updated_at:     datetime


@dataclass
class PaymentMethod:
    payment_method_code: str
    payment_method_name: str
    description:         Optional[str]
    is_active:           bool
    sort_order:          int
    created_at:          datetime
    updated_at:          datetime


@dataclass
class ShippingMethod:
    shipping_method_code:     str
    shipping_method_name:     str
    description:              Optional[str]
    estimated_delivery_text:  Optional[str]
    base_charge:              float
    is_active:                bool
    sort_order:               int
    created_at:               datetime
    updated_at:               datetime


@dataclass
class Order:
    order_id:              str
    order_number:          str
    customer_id:           Optional[str]
    app_user_id:           str
    checkout_session_id:   Optional[str]
    order_date:            datetime
    order_status:          str
    shipping_address_id:   Optional[str]
    billing_address_id:    Optional[str]
    shipping_method_code:  str
    payment_method_code:   str
    payment_status:        str
    currency_code:         str
    subtotal_amount:       float
    tax_amount:            float
    shipping_amount:       float
    discount_amount:       float
    grand_total:           float
    customer_email:        Optional[str]
    customer_phone_number: Optional[str]
    notes:                 Optional[str]
    created_at:            datetime
    updated_at:            datetime


@dataclass
class OrderItem:
    order_item_id:           str
    order_id:                str
    product_id:              Optional[str]
    sku:                     Optional[str]
    product_name_snapshot:   str
    brand_name_snapshot:     Optional[str]
    product_image_snapshot:  Optional[str]
    package_unit_snapshot:   Optional[str]
    package_value_snapshot:  Optional[float]
    unit_price_inr:          float
    quantity:                int
    line_total_inr:          float
    created_at:              datetime
    updated_at:              datetime


@dataclass
class OrderStatusHistory:
    order_status_history_id: str
    order_id:                str
    old_status:              Optional[str]
    new_status:              str
    changed_at:              datetime
    changed_by:              Optional[str]
    remarks:                 Optional[str]


# ─────────────────────────────────────────────────
# BigQuery Schemas  (match the 14 SQL DDL files)
# ─────────────────────────────────────────────────

CATEGORY_SCHEMA = [
    bigquery.SchemaField("category_id",        "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("category_code",      "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("category_name",      "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("category_slug",      "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("parent_category_id", "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_leaf",            "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("level",              "INT64",     mode="NULLABLE"),
    bigquery.SchemaField("path",               "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("description",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("image_url",          "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_active",          "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("sort_order",         "INT64",     mode="NULLABLE"),
    bigquery.SchemaField("created_at",         "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",         "TIMESTAMP", mode="NULLABLE"),
]

PRODUCT_SCHEMA = [
    bigquery.SchemaField("product_id",          "STRING",   mode="REQUIRED"),
    bigquery.SchemaField("product_code",        "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("sku",                 "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("product_name",        "STRING",   mode="REQUIRED"),
    bigquery.SchemaField("product_slug",        "STRING",   mode="REQUIRED"),
    bigquery.SchemaField("product_description", "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("short_description",   "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("product_image",       "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("brand_name",          "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("brand_code",          "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("category_id",         "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("price_inr",           "FLOAT64",  mode="NULLABLE"),
    bigquery.SchemaField("mrp_inr",             "FLOAT64",  mode="NULLABLE"),
    bigquery.SchemaField("currency_code",       "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("stock_status",        "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("stock_value",         "INT64",    mode="NULLABLE"),
    bigquery.SchemaField("package_unit",        "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("package_value",       "FLOAT64",  mode="NULLABLE"),
    bigquery.SchemaField("unit_display_label",  "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("avg_usage_days",      "INT64",    mode="NULLABLE"),
    bigquery.SchemaField("average_rating",      "FLOAT64",  mode="NULLABLE"),
    bigquery.SchemaField("review_count",        "INT64",    mode="NULLABLE"),
    bigquery.SchemaField("is_active",           "BOOL",     mode="NULLABLE"),
    bigquery.SchemaField("is_searchable",       "BOOL",     mode="NULLABLE"),
    bigquery.SchemaField("is_featured",         "BOOL",     mode="NULLABLE"),
    bigquery.SchemaField("meta_title",          "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("meta_description",    "STRING",   mode="NULLABLE"),
    bigquery.SchemaField("created_at",          "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",          "TIMESTAMP", mode="NULLABLE"),
]

PRODUCT_REVIEW_SCHEMA = [
    bigquery.SchemaField("review_id",         "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("product_id",        "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("app_user_id",       "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("reviewed_by",       "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("review_title",      "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("review_text",       "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("rating",            "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("sentiment",         "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_verified_buyer", "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("is_approved",       "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("review_source",     "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("created_at",        "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",        "TIMESTAMP", mode="NULLABLE"),
]

APP_USER_SCHEMA = [
    bigquery.SchemaField("app_user_id",       "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("email",             "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("email_normalized",  "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("first_name",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("last_name",         "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("phone_number",      "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("password_hash",     "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("auth_provider",     "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("google_sub",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_email_verified", "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("is_active",         "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("is_guest",          "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("last_login_at",     "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("created_at",        "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",        "TIMESTAMP", mode="NULLABLE"),
]

CUSTOMER_PROFILE_SCHEMA = [
    bigquery.SchemaField("customer_id",                  "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("app_user_id",                  "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("customer_code",                "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("email",                        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("first_name",                   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("last_name",                    "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("phone_number",                 "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("date_of_birth",                "DATE",      mode="NULLABLE"),
    bigquery.SchemaField("default_shipping_address_id",    "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("default_billing_address_id",    "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("default_shipping_method_code",  "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("default_payment_method_code",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("marketing_opt_in",              "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("loyalty_status",               "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("created_at",                   "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",                   "TIMESTAMP", mode="NULLABLE"),
]

CUSTOMER_ADDRESS_SCHEMA = [
    bigquery.SchemaField("address_id",     "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("customer_id",    "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("address_type",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("full_name",      "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("phone_number",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("company_name",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("address_line_1", "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("address_line_2", "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("landmark",       "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("city",           "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("state",          "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("postal_code",    "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("country",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_default",     "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("is_active",      "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("created_at",     "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",     "TIMESTAMP", mode="NULLABLE"),
]

PAYMENT_METHOD_SCHEMA = [
    bigquery.SchemaField("payment_method_code", "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("payment_method_name", "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("description",         "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("is_active",           "BOOL",      mode="NULLABLE"),
    bigquery.SchemaField("sort_order",          "INT64",     mode="NULLABLE"),
    bigquery.SchemaField("created_at",          "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",          "TIMESTAMP", mode="NULLABLE"),
]

SHIPPING_METHOD_SCHEMA = [
    bigquery.SchemaField("shipping_method_code",    "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("shipping_method_name",    "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("description",             "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("estimated_delivery_text", "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("base_charge",             "FLOAT64", mode="NULLABLE"),
    bigquery.SchemaField("is_active",               "BOOL",    mode="NULLABLE"),
    bigquery.SchemaField("sort_order",              "INT64",   mode="NULLABLE"),
    bigquery.SchemaField("created_at",              "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",              "TIMESTAMP", mode="NULLABLE"),
]

ORDER_SCHEMA = [
    bigquery.SchemaField("order_id",              "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("order_number",          "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("customer_id",           "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("app_user_id",           "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("checkout_session_id",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("order_date",            "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("order_status",          "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("shipping_address_id",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("billing_address_id",    "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("shipping_method_code",  "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("payment_method_code",   "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("payment_status",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("currency_code",         "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("subtotal_amount",       "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("tax_amount",            "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("shipping_amount",       "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("discount_amount",       "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("grand_total",           "FLOAT64",   mode="NULLABLE"),
    bigquery.SchemaField("customer_email",        "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("customer_phone_number", "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("notes",                 "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("created_at",            "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",            "TIMESTAMP", mode="NULLABLE"),
]

ORDER_ITEM_SCHEMA = [
    bigquery.SchemaField("order_item_id",          "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("order_id",               "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("product_id",             "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("sku",                    "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("product_name_snapshot",  "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("brand_name_snapshot",    "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("product_image_snapshot", "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("package_unit_snapshot",  "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("package_value_snapshot", "FLOAT64", mode="NULLABLE"),
    bigquery.SchemaField("unit_price_inr",         "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("quantity",               "INT64",   mode="REQUIRED"),
    bigquery.SchemaField("line_total_inr",         "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("created_at",             "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",             "TIMESTAMP", mode="NULLABLE"),
]

ORDER_STATUS_HISTORY_SCHEMA = [
    bigquery.SchemaField("order_status_history_id", "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("order_id",                "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("old_status",              "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("new_status",              "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("changed_at",              "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("changed_by",              "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("remarks",                 "STRING",    mode="NULLABLE"),
]

# Cart tables: created by init_schema.py; GAN platform does not populate them.
CART_SCHEMA = [
    bigquery.SchemaField("cart_id",     "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("app_user_id", "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("session_id",  "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("created_at",  "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",  "TIMESTAMP", mode="NULLABLE"),
]

CART_ITEM_SCHEMA = [
    bigquery.SchemaField("cart_item_id", "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("cart_id",      "STRING",  mode="REQUIRED"),
    bigquery.SchemaField("product_id",   "STRING",  mode="NULLABLE"),
    bigquery.SchemaField("quantity",     "INT64",   mode="NULLABLE"),
    bigquery.SchemaField("created_at",   "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",   "TIMESTAMP", mode="NULLABLE"),
]

CHECKOUT_SESSION_SCHEMA = [
    bigquery.SchemaField("checkout_session_id", "STRING",    mode="REQUIRED"),
    bigquery.SchemaField("app_user_id",         "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("cart_id",             "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("status",              "STRING",    mode="NULLABLE"),
    bigquery.SchemaField("created_at",          "TIMESTAMP", mode="NULLABLE"),
    bigquery.SchemaField("updated_at",          "TIMESTAMP", mode="NULLABLE"),
]

# ─────────────────────────────────────────────────
# Table registry used by BigQueryLoader
# ─────────────────────────────────────────────────

TABLE_SCHEMAS = {
    # Reference tables
    "payment_methods":      PAYMENT_METHOD_SCHEMA,
    "shipping_methods":     SHIPPING_METHOD_SCHEMA,
    # Catalog
    "categories":           CATEGORY_SCHEMA,
    "products":             PRODUCT_SCHEMA,
    "product_reviews":      PRODUCT_REVIEW_SCHEMA,
    # Users + customers
    "app_users":            APP_USER_SCHEMA,
    "customer_profiles":    CUSTOMER_PROFILE_SCHEMA,
    "customer_addresses":   CUSTOMER_ADDRESS_SCHEMA,
    # Orders
    "orders":               ORDER_SCHEMA,
    "order_items":          ORDER_ITEM_SCHEMA,
    "order_status_history": ORDER_STATUS_HISTORY_SCHEMA,
    # Cart (schema only — GAN does not seed these)
    "carts":                CART_SCHEMA,
    "cart_items":           CART_ITEM_SCHEMA,
    "checkout_sessions":    CHECKOUT_SESSION_SCHEMA,
}
