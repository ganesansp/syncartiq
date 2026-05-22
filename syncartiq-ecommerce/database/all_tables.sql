-- All Tables for syncartiq_ecommerce BigQuery Dataset
-- Replace {project} and {dataset} with actual values before running
-- Or use init_schema.py which handles substitution automatically

-- ============================================================
-- 01. categories
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.categories` (
  category_id STRING NOT NULL,
  category_code STRING,
  category_name STRING NOT NULL,
  category_slug STRING NOT NULL,
  parent_category_id STRING,
  is_leaf BOOL DEFAULT TRUE,
  level INT64 DEFAULT 1,
  path STRING,
  description STRING,
  image_url STRING,
  is_active BOOL DEFAULT TRUE,
  sort_order INT64 DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 02. products
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.products` (
  product_id STRING NOT NULL,
  product_code STRING,
  sku STRING,
  product_name STRING NOT NULL,
  product_slug STRING NOT NULL,
  product_description STRING,
  short_description STRING,
  product_image STRING,
  brand_name STRING,
  brand_code STRING,
  category_id STRING,
  price_inr FLOAT64,
  mrp_inr FLOAT64,
  currency_code STRING DEFAULT 'INR',
  stock_status STRING DEFAULT 'in_stock',
  stock_value INT64 DEFAULT 0,
  package_unit STRING,
  package_value FLOAT64,
  unit_display_label STRING,
  avg_usage_days INT64 DEFAULT 30,
  average_rating FLOAT64 DEFAULT 0.0,
  review_count INT64 DEFAULT 0,
  is_active BOOL DEFAULT TRUE,
  is_searchable BOOL DEFAULT TRUE,
  is_featured BOOL DEFAULT FALSE,
  meta_title STRING,
  meta_description STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 03. product_reviews
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.product_reviews` (
  review_id STRING NOT NULL,
  product_id STRING NOT NULL,
  app_user_id STRING,
  reviewed_by STRING,
  review_title STRING,
  review_text STRING,
  rating FLOAT64,
  sentiment STRING,
  is_verified_buyer BOOL DEFAULT FALSE,
  is_approved BOOL DEFAULT FALSE,
  review_source STRING DEFAULT 'platform',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 04. app_users
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.app_users` (
  app_user_id STRING NOT NULL,
  email STRING NOT NULL,
  email_normalized STRING NOT NULL,
  first_name STRING,
  last_name STRING,
  phone_number STRING,
  password_hash STRING,
  auth_provider STRING DEFAULT 'email',
  google_sub STRING,
  is_email_verified BOOL DEFAULT FALSE,
  is_active BOOL DEFAULT TRUE,
  is_guest BOOL DEFAULT FALSE,
  last_login_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 05. customer_profiles
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.customer_profiles` (
  customer_id STRING NOT NULL,
  app_user_id STRING NOT NULL,
  customer_code STRING,
  email STRING,
  first_name STRING,
  last_name STRING,
  phone_number STRING,
  date_of_birth DATE,
  default_shipping_address_id STRING,
  default_billing_address_id STRING,
  marketing_opt_in BOOL DEFAULT FALSE,
  loyalty_status STRING DEFAULT 'standard',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 06. customer_addresses
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.customer_addresses` (
  address_id STRING NOT NULL,
  customer_id STRING NOT NULL,
  address_type STRING DEFAULT 'shipping',
  full_name STRING NOT NULL,
  phone_number STRING,
  company_name STRING,
  address_line_1 STRING NOT NULL,
  address_line_2 STRING,
  landmark STRING,
  city STRING NOT NULL,
  state STRING NOT NULL,
  postal_code STRING NOT NULL,
  country STRING DEFAULT 'India',
  is_default BOOL DEFAULT FALSE,
  is_active BOOL DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 07. carts
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.carts` (
  cart_id STRING NOT NULL,
  app_user_id STRING,
  customer_id STRING,
  cart_status STRING DEFAULT 'active',
  currency_code STRING DEFAULT 'INR',
  subtotal_amount FLOAT64 DEFAULT 0.0,
  tax_amount FLOAT64 DEFAULT 0.0,
  shipping_amount FLOAT64 DEFAULT 0.0,
  discount_amount FLOAT64 DEFAULT 0.0,
  grand_total FLOAT64 DEFAULT 0.0,
  item_count INT64 DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  expires_at TIMESTAMP
);

-- ============================================================
-- 08. cart_items
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.cart_items` (
  cart_item_id STRING NOT NULL,
  cart_id STRING NOT NULL,
  product_id STRING NOT NULL,
  sku STRING,
  product_name_snapshot STRING,
  product_image_snapshot STRING,
  unit_price_inr FLOAT64 NOT NULL,
  quantity INT64 NOT NULL DEFAULT 1,
  line_total_inr FLOAT64 NOT NULL,
  stock_status_snapshot STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 09. checkout_sessions
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.checkout_sessions` (
  checkout_session_id STRING NOT NULL,
  cart_id STRING NOT NULL,
  app_user_id STRING,
  customer_id STRING,
  checkout_status STRING DEFAULT 'initiated',
  shipping_address_id STRING,
  billing_address_id STRING,
  shipping_method_code STRING,
  shipping_method_name STRING,
  payment_method_code STRING,
  payment_method_name STRING,
  subtotal_amount FLOAT64 DEFAULT 0.0,
  tax_amount FLOAT64 DEFAULT 0.0,
  shipping_amount FLOAT64 DEFAULT 0.0,
  discount_amount FLOAT64 DEFAULT 0.0,
  grand_total FLOAT64 DEFAULT 0.0,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  completed_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 10. payment_methods
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.payment_methods` (
  payment_method_code STRING NOT NULL,
  payment_method_name STRING NOT NULL,
  description STRING,
  is_active BOOL DEFAULT TRUE,
  sort_order INT64 DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 11. shipping_methods
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.shipping_methods` (
  shipping_method_code STRING NOT NULL,
  shipping_method_name STRING NOT NULL,
  description STRING,
  estimated_delivery_text STRING,
  base_charge FLOAT64 DEFAULT 0.0,
  is_active BOOL DEFAULT TRUE,
  sort_order INT64 DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 12. orders
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.orders` (
  order_id STRING NOT NULL,
  order_number STRING NOT NULL,
  customer_id STRING,
  app_user_id STRING NOT NULL,
  checkout_session_id STRING,
  order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  order_status STRING DEFAULT 'pending',
  shipping_address_id STRING,
  billing_address_id STRING,
  shipping_method_code STRING,
  payment_method_code STRING,
  payment_status STRING DEFAULT 'pending',
  currency_code STRING DEFAULT 'INR',
  subtotal_amount FLOAT64 DEFAULT 0.0,
  tax_amount FLOAT64 DEFAULT 0.0,
  shipping_amount FLOAT64 DEFAULT 0.0,
  discount_amount FLOAT64 DEFAULT 0.0,
  grand_total FLOAT64 DEFAULT 0.0,
  customer_email STRING,
  customer_phone_number STRING,
  notes STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 13. order_items
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.order_items` (
  order_item_id STRING NOT NULL,
  order_id STRING NOT NULL,
  product_id STRING,
  sku STRING,
  product_name_snapshot STRING NOT NULL,
  brand_name_snapshot STRING,
  product_image_snapshot STRING,
  package_unit_snapshot STRING,
  package_value_snapshot FLOAT64,
  unit_price_inr FLOAT64 NOT NULL,
  quantity INT64 NOT NULL DEFAULT 1,
  line_total_inr FLOAT64 NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 14. order_status_history
-- ============================================================
CREATE TABLE IF NOT EXISTS `{project}.{dataset}.order_status_history` (
  order_status_history_id STRING NOT NULL,
  order_id STRING NOT NULL,
  old_status STRING,
  new_status STRING NOT NULL,
  changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  changed_by STRING,
  remarks STRING
);
