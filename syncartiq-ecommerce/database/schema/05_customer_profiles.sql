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
  default_shipping_method_code STRING,
  default_payment_method_code STRING,
  marketing_opt_in BOOL,
  loyalty_status STRING,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
