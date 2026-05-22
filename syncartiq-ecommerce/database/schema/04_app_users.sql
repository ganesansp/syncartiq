CREATE TABLE IF NOT EXISTS `{project}.{dataset}.app_users` (
  app_user_id STRING NOT NULL,
  email STRING NOT NULL,
  email_normalized STRING NOT NULL,
  first_name STRING,
  last_name STRING,
  phone_number STRING,
  password_hash STRING,
  auth_provider STRING,
  google_sub STRING,
  is_email_verified BOOL,
  is_active BOOL,
  is_guest BOOL,
  last_login_at TIMESTAMP,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
