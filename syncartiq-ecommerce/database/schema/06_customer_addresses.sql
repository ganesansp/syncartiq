CREATE TABLE IF NOT EXISTS `{project}.{dataset}.customer_addresses` (
  address_id STRING NOT NULL,
  customer_id STRING NOT NULL,
  address_type STRING,
  full_name STRING NOT NULL,
  phone_number STRING,
  company_name STRING,
  address_line_1 STRING NOT NULL,
  address_line_2 STRING,
  landmark STRING,
  city STRING NOT NULL,
  state STRING NOT NULL,
  postal_code STRING NOT NULL,
  country STRING,
  is_default BOOL,
  is_active BOOL,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
