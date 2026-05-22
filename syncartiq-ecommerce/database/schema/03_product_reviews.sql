CREATE TABLE IF NOT EXISTS `{project}.{dataset}.product_reviews` (
  review_id STRING NOT NULL,
  product_id STRING NOT NULL,
  app_user_id STRING,
  reviewed_by STRING,
  review_title STRING,
  review_text STRING,
  rating FLOAT64,
  sentiment STRING,
  is_verified_buyer BOOL,
  is_approved BOOL,
  review_source STRING,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
