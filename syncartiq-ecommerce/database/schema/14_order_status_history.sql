CREATE TABLE IF NOT EXISTS `{project}.{dataset}.order_status_history` (
  order_status_history_id STRING NOT NULL,
  order_id STRING NOT NULL,
  old_status STRING,
  new_status STRING NOT NULL,
  changed_at TIMESTAMP,
  changed_by STRING,
  remarks STRING
);
