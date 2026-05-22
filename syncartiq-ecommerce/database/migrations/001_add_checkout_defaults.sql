-- Migration 001: Add default_shipping_method_code and default_payment_method_code
-- to customer_profiles to support one-tap checkout via AI assistant.
ALTER TABLE `{project}.{dataset}.customer_profiles`
  ADD COLUMN IF NOT EXISTS default_shipping_method_code STRING,
  ADD COLUMN IF NOT EXISTS default_payment_method_code STRING;
