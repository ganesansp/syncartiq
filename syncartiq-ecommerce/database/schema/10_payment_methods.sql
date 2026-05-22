CREATE TABLE IF NOT EXISTS `{project}.{dataset}.payment_methods` (
  payment_method_code STRING NOT NULL,
  payment_method_name STRING NOT NULL,
  description STRING,
  is_active BOOL,
  sort_order INT64,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
