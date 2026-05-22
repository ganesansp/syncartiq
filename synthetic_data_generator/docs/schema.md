# Schema Reference

All tables write to the `syncartiq_ecommerce` BigQuery dataset. Column names and types match the DDL files in `syncartiq-ecommerce/database/schema/`.

---

## Tables Populated by This Platform

### Reference Tables (catalog pipeline)

#### `payment_methods`
| Column | Type | Notes |
|---|---|---|
| `payment_method_code` | STRING | PK |
| `payment_method_name` | STRING | |
| `description` | STRING | |
| `is_active` | BOOL | |
| `sort_order` | INT64 | |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

Seeded values: `UPI`, `CREDIT_CARD`, `DEBIT_CARD`, `NET_BANKING`, `COD`, `WALLET`

#### `shipping_methods`
| Column | Type | Notes |
|---|---|---|
| `shipping_method_code` | STRING | PK |
| `shipping_method_name` | STRING | |
| `description` | STRING | |
| `estimated_delivery_text` | STRING | |
| `base_charge` | FLOAT64 | INR |
| `is_active` | BOOL | |
| `sort_order` | INT64 | |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

Seeded values: `STANDARD` (₹50), `EXPRESS` (₹100), `SAME_DAY` (₹150)

---

### Catalog Tables

#### `categories`
| Column | Type | Notes |
|---|---|---|
| `category_id` | STRING | PK — `CAT-{hex8}` |
| `category_code` | STRING | `CAT-{SLUG}` |
| `category_name` | STRING | |
| `category_slug` | STRING | URL-safe slug |
| `parent_category_id` | STRING | NULL for root categories |
| `is_leaf` | BOOL | Only leaf categories hold products |
| `level` | INT64 | 1 = root, 2 = leaf |
| `path` | STRING | e.g. `Food & Grocery > Grains & Pulses` |
| `description` | STRING | |
| `image_url` | STRING | |
| `is_active` | BOOL | Always `true` |
| `sort_order` | INT64 | |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

5 root categories, 22 leaf categories — 27 total.

#### `products`
| Column | Type | Notes |
|---|---|---|
| `product_id` | STRING | PK — `PRD-{hex10}` |
| `product_code` | STRING | `PC-{hex8}` |
| `sku` | STRING | `SKU-{brand_code}-{hex6}` |
| `product_name` | STRING | `{Brand} {ProductType} {Size}` |
| `product_slug` | STRING | Slugified name + hex suffix |
| `product_description` | STRING | |
| `short_description` | STRING | |
| `product_image` | STRING | Placeholder URL |
| `brand_name` | STRING | |
| `brand_code` | STRING | Uppercase alphanumeric brand code |
| `category_id` | STRING | FK → categories |
| `price_inr` | FLOAT64 | Selling price |
| `mrp_inr` | FLOAT64 | 5–25% above `price_inr` |
| `currency_code` | STRING | Always `INR` |
| `stock_status` | STRING | See enum below |
| `stock_value` | INT64 | 0–500 |
| `package_unit` | STRING | `Weight`, `Volume`, or `Count` |
| `package_value` | FLOAT64 | Numeric part of the size string |
| `unit_display_label` | STRING | e.g. `500g`, `1L`, `24 count` |
| `average_rating` | FLOAT64 | Computed from reviews before load |
| `review_count` | INT64 | Computed from reviews before load |
| `is_active` | BOOL | Always `true` |
| `is_searchable` | BOOL | Always `true` |
| `is_featured` | BOOL | ~10% of products |
| `meta_title` | STRING | Same as product_name |
| `meta_description` | STRING | Same as short_description |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

#### `product_reviews`
| Column | Type | Notes |
|---|---|---|
| `review_id` | STRING | PK — `REV-{hex10}` |
| `product_id` | STRING | FK → products |
| `app_user_id` | STRING | FK → app_users (nullable) |
| `reviewed_by` | STRING | Display name |
| `review_title` | STRING | |
| `review_text` | STRING | |
| `rating` | FLOAT64 | 3.0–5.0 |
| `sentiment` | STRING | `positive` or `neutral` |
| `is_verified_buyer` | BOOL | ~40% true |
| `is_approved` | BOOL | Always `true` |
| `review_source` | STRING | Always `web` |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

---

### User & Order Tables

#### `app_users`
| Column | Type | Notes |
|---|---|---|
| `app_user_id` | STRING | PK — `USR-{hex10}` |
| `email` | STRING | Unique |
| `email_normalized` | STRING | Lowercase |
| `first_name` | STRING | |
| `last_name` | STRING | |
| `phone_number` | STRING | Indian mobile: `+91{10 digits}` |
| `password_hash` | STRING | bcrypt hash (seed users only) |
| `auth_provider` | STRING | Always `email` |
| `google_sub` | STRING | NULL for synthetic users |
| `is_email_verified` | BOOL | Always `true` |
| `is_active` | BOOL | Always `true` |
| `is_guest` | BOOL | Always `false` |
| `last_login_at` | TIMESTAMP | |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

#### `customer_profiles`
| Column | Type | Notes |
|---|---|---|
| `customer_id` | STRING | PK — `CUST-{hex10}` |
| `app_user_id` | STRING | FK → app_users |
| `customer_code` | STRING | `CC-{hex8}` |
| `email` | STRING | |
| `first_name` | STRING | |
| `last_name` | STRING | |
| `phone_number` | STRING | |
| `date_of_birth` | DATE | NULL |
| `default_shipping_address_id` | STRING | FK → customer_addresses |
| `default_billing_address_id` | STRING | FK → customer_addresses |
| `marketing_opt_in` | BOOL | ~60% true (seed users: always true) |
| `loyalty_status` | STRING | `bronze`, `silver`, `gold`, `platinum` (seed users: `gold`) |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

#### `customer_addresses`
| Column | Type | Notes |
|---|---|---|
| `address_id` | STRING | PK — `ADDR-{hex10}` |
| `customer_id` | STRING | FK → customer_profiles |
| `address_type` | STRING | `shipping` or `billing` |
| `full_name` | STRING | `{first_name} {last_name}` |
| `phone_number` | STRING | |
| `company_name` | STRING | NULL |
| `address_line_1` | STRING | `No. {N}, {N} {StreetType}` |
| `address_line_2` | STRING | NULL |
| `landmark` | STRING | NULL |
| `city` | STRING | Indian city from tier pool |
| `state` | STRING | |
| `postal_code` | STRING | 6-digit Indian postal code |
| `country` | STRING | Always `India` |
| `is_default` | BOOL | `true` for first address |
| `is_active` | BOOL | Always `true` |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

Each customer gets **3–5 addresses** — always at least one `shipping` and one `billing`.

#### `orders`
| Column | Type | Notes |
|---|---|---|
| `order_id` | STRING | PK — `ORD-{hex12}` |
| `order_number` | STRING | `SYN{8-digit sequence}` |
| `customer_id` | STRING | FK → customer_profiles |
| `app_user_id` | STRING | FK → app_users |
| `checkout_session_id` | STRING | NULL |
| `order_date` | TIMESTAMP | Within past `order_years` |
| `order_status` | STRING | See enum below |
| `shipping_address_id` | STRING | FK → customer_addresses |
| `billing_address_id` | STRING | FK → customer_addresses |
| `shipping_method_code` | STRING | FK → shipping_methods |
| `payment_method_code` | STRING | FK → payment_methods |
| `payment_status` | STRING | See enum below |
| `currency_code` | STRING | Always `INR` |
| `subtotal_amount` | FLOAT64 | Sum of line totals |
| `tax_amount` | FLOAT64 | `subtotal × 0.18` (18% GST) |
| `shipping_amount` | FLOAT64 | Based on method + subtotal threshold |
| `discount_amount` | FLOAT64 | Always `0.0` |
| `grand_total` | FLOAT64 | `subtotal + tax + shipping` |
| `customer_email` | STRING | Denormalised from app_users |
| `customer_phone_number` | STRING | Denormalised from app_users |
| `notes` | STRING | NULL |
| `created_at` | TIMESTAMP | Same as order_date |
| `updated_at` | TIMESTAMP | Same as order_date |

#### `order_items`
| Column | Type | Notes |
|---|---|---|
| `order_item_id` | STRING | PK — `ITEM-{hex12}` |
| `order_id` | STRING | FK → orders |
| `product_id` | STRING | FK → products |
| `sku` | STRING | Snapshot of product SKU at order time |
| `product_name_snapshot` | STRING | Product name at order time |
| `brand_name_snapshot` | STRING | |
| `product_image_snapshot` | STRING | |
| `package_unit_snapshot` | STRING | |
| `package_value_snapshot` | FLOAT64 | |
| `unit_price_inr` | FLOAT64 | Price at order time |
| `quantity` | INT64 | 1–6 |
| `line_total_inr` | FLOAT64 | `quantity × unit_price_inr` |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

3–5 items per order; no duplicate products within the same order.

#### `order_status_history`
| Column | Type | Notes |
|---|---|---|
| `order_status_history_id` | STRING | PK — `OSH-{hex12}` |
| `order_id` | STRING | FK → orders |
| `old_status` | STRING | NULL for first entry |
| `new_status` | STRING | |
| `changed_at` | TIMESTAMP | Spaced evenly from order_date |
| `changed_by` | STRING | Always `system` |
| `remarks` | STRING | NULL |

---

## Enum Values

### `stock_status`
| Value | Condition |
|---|---|
| `in_stock` | stock_value > 20 |
| `low_stock` | 1 ≤ stock_value ≤ 20 |
| `out_of_stock` | stock_value = 0 |

### `order_status`
| Value | Status progression |
|---|---|
| `delivered` | processing → shipped → delivered |
| `cancelled` | processing → cancelled |
| `returned` | processing → shipped → delivered → returned |
| `partially_returned` | processing → shipped → delivered → partially_returned |

### `payment_status`
| Value | When |
|---|---|
| `paid` | order_status is delivered / shipped / processing |
| `refunded` | order_status is cancelled / returned |

### `sentiment`
| Value | Rating range |
|---|---|
| `positive` | 4.0 – 5.0 |
| `neutral` | 3.0 – 3.9 |

> `negative` sentiment is never generated — clamped to `neutral` during postprocessing.

---

## Validation Checks

The `DataValidator` runs before every BigQuery load and aborts the pipeline on any failure.

**Catalog:**
- Every product references a valid leaf category
- `stock_status` matches derived status from `stock_value`
- Every review references a valid product
- No `negative` sentiment reviews
- No orphan or cyclic parent references in the category tree

**Orders:**
- Every order references a valid `app_user_id`
- `shipping_address_id` and `billing_address_id` exist in `customer_addresses`
- Every order item references a valid `order_id` and `product_id`
- `line_total ≈ quantity × unit_price_inr` (±₹0.02 tolerance)
- `subtotal ≈ Σ line_totals` (±₹0.02)
- `grand_total ≈ subtotal + tax + shipping` (±₹0.02)
- All user emails are well-formed
