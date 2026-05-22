CREATE TABLE IF NOT EXISTS `{project}.{dataset}.categories` (
  category_id STRING NOT NULL,
  category_code STRING,
  category_name STRING NOT NULL,
  category_slug STRING NOT NULL,
  parent_category_id STRING,
  is_leaf BOOL,
  level INT64,
  path STRING,
  description STRING,
  image_url STRING,
  is_active BOOL,
  sort_order INT64,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
