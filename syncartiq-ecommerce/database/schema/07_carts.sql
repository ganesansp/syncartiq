CREATE TABLE IF NOT EXISTS `{project}.{dataset}.carts` (
  cart_id STRING NOT NULL,
  app_user_id STRING,
  customer_id STRING,
  cart_status STRING,
  currency_code STRING,
  subtotal_amount FLOAT64,
  tax_amount FLOAT64,
  shipping_amount FLOAT64,
  discount_amount FLOAT64,
  grand_total FLOAT64,
  item_count INT64,
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  expires_at TIMESTAMP
);
