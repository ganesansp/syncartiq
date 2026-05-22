CREATE TABLE IF NOT EXISTS `{project}.{dataset}.cart_items` (
  cart_item_id STRING NOT NULL,
  cart_id STRING NOT NULL,
  product_id STRING NOT NULL,
  sku STRING,
  product_name_snapshot STRING,
  product_image_snapshot STRING,
  unit_price_inr FLOAT64 NOT NULL,
  quantity INT64 NOT NULL,
  line_total_inr FLOAT64 NOT NULL,
  stock_status_snapshot STRING,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
