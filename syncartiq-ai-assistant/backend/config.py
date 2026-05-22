"""config.py — Central configuration loaded from environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()

# Google Cloud / BigQuery
GCP_PROJECT_ID: str = os.environ["GOOGLE_CLOUD_PROJECT"]
BQ_DATASET: str = os.getenv("BQ_DATASET", "syncartiq_ecommerce")

# Ecommerce backend API
ECOMMERCE_API_URL: str = os.getenv("ECOMMERCE_API_URL", "http://localhost:8000/api/v1")

# ADK / Gemini model
ADK_MODEL: str = os.getenv("ADK_MODEL", "gemini-2.0-flash")

# JWT — same secret as ecommerce backend for token validation
JWT_SECRET: str = os.environ["JWT_SECRET"]
JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")

# CORS origins allowed (comma-separated)
CORS_ORIGINS: list[str] = os.getenv(
    "CORS_ORIGINS", "http://localhost:3000"
).split(",")
