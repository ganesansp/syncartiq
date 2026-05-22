"""Utility helpers: config loading, dataclass serialisation, logging setup."""

import json
import logging
import os
from dataclasses import fields as dc_fields
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

# Load .env from the project root if python-dotenv is available
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).resolve().parent.parent / ".env"
    if _env_path.exists():
        load_dotenv(_env_path)
except ImportError:
    pass


def load_config(path: str = "config/config.json") -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    _validate_config(cfg)
    return cfg


def load_models_config(path: str = "config/models_config.json") -> Dict[str, Any]:
    """Load the models configuration (dataset IDs + production_model setting)."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save_models_config(cfg: Dict[str, Any], path: str = "config/models_config.json") -> None:
    """Persist updated models configuration back to disk."""
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)


def _validate_config(cfg: Dict[str, Any]) -> None:
    required = [
        "num_products", "num_customers",
        "min_orders_per_customer", "max_orders_per_customer",
        "min_reviews", "max_reviews", "order_years", "seed",
    ]
    missing = [k for k in required if k not in cfg]
    if missing:
        raise ValueError(f"Config missing keys: {missing}")
    if "ctgan" not in cfg and "tvae" not in cfg:
        raise ValueError("Config must contain at least a 'ctgan' or 'tvae' section.")


def dataclass_to_bq_row(obj: Any) -> Dict[str, Any]:
    from datetime import date as _date
    row: Dict[str, Any] = {}
    for f in dc_fields(obj):
        value = getattr(obj, f.name)
        if isinstance(value, datetime):
            row[f.name] = value.strftime("%Y-%m-%dT%H:%M:%S")
        elif isinstance(value, _date):
            row[f.name] = value.strftime("%Y-%m-%d")
        else:
            row[f.name] = value
    return row


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        level=level,
    )
    return logging.getLogger("synthetic_data_generator")


def get_seed_users() -> list:
    """
    Parse SEED_USERS from the environment (loaded from .env).

    Expected format (JSON array):
        SEED_USERS=[{"email":"a@b.com","password":"P@ss1","first_name":"Alice","last_name":"Demo"}]

    Returns an empty list if the variable is unset or empty.
    Each dict must have at least "email" and "password".
    """
    raw = os.getenv("SEED_USERS", "").strip()
    if not raw or raw in ("[]", ""):
        return []
    try:
        users = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"SEED_USERS is not valid JSON: {exc}") from exc
    for u in users:
        if "email" not in u or "password" not in u:
            raise ValueError(f"Each SEED_USERS entry must have 'email' and 'password': {u}")
    return users


def get_project_id() -> str:
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GCLOUD_PROJECT")
    if not project_id:
        raise RuntimeError(
            "GCP project ID not found. Set the GOOGLE_CLOUD_PROJECT environment variable."
        )
    return project_id
