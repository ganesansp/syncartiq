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
  quantity INT64 NOT NULL,
  line_total_inr FLOAT64 NOT NULL,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
