CREATE TABLE IF NOT EXISTS `{project}.{dataset}.shipping_methods` (
  shipping_method_code STRING NOT NULL,
  shipping_method_name STRING NOT NULL,
  description STRING,
  estimated_delivery_text STRING,
  base_charge FLOAT64,
  is_active BOOL,
  sort_order INT64,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
