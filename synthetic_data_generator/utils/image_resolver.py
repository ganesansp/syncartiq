"""
image_resolver.py
-----------------
Downloads Amazon product images from config/amazon_product_images.csv
and uploads them to GCS for stable public URLs.

Public API
----------
  load_csv_products() -> list[dict]
      Returns all rows from the CSV as {"product_name": str, "amazon_image_url": str}.

  get_image_url(product_name, amazon_url) -> str
      Downloads the Amazon image, uploads to GCS, returns the GCS public URL.
      Falls back to the original Amazon URL if GCS is unavailable.
"""

from __future__ import annotations

import csv
import hashlib
import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_CSV_PATH    = Path(__file__).parent.parent / "config" / "amazon_product_images.csv"
_GCS_BUCKET  = os.getenv("GCS_IMAGE_BUCKET", "syncartiq-product-images")
_GCS_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT", "syncartiq")
_TIMEOUT     = 10

_AMAZON_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.amazon.in/",
}


def load_csv_products() -> list[dict]:
    """
    Read config/amazon_product_images.csv.

    The CSV has a title row ("amazon_product_images") before the header row,
    so we skip the first line before passing to DictReader.

    Returns list of {"product_name": str, "amazon_image_url": str}.
    """
    products = []
    with open(_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("product_name") or "").strip()
            url  = (row.get("image_url")    or "").strip()
            if name and url.startswith("http"):
                products.append({"product_name": name, "amazon_image_url": url})
    logger.info("Loaded %d products from amazon_product_images.csv", len(products))
    return products


def _download(url: str) -> Optional[bytes]:
    try:
        import requests as req
        resp = req.get(url, headers=_AMAZON_HEADERS, timeout=_TIMEOUT, allow_redirects=True)
        if resp.ok and len(resp.content) > 2_000:
            return resp.content
    except Exception as exc:
        logger.debug("Download failed for %s: %s", url, exc)
    return None


def _upload_to_gcs(image_bytes: bytes) -> Optional[str]:
    try:
        from google.cloud import storage
        from google.api_core.exceptions import Conflict, NotFound

        sha  = hashlib.sha256(image_bytes).hexdigest()[:24]
        name = f"products/{sha}.jpg"

        client = storage.Client(project=_GCS_PROJECT)
        try:
            bucket = client.get_bucket(_GCS_BUCKET)
        except NotFound:
            try:
                bucket = client.create_bucket(_GCS_BUCKET, project=_GCS_PROJECT, location="US")
                logger.info("Created GCS bucket gs://%s", _GCS_BUCKET)
            except Conflict:
                bucket = client.bucket(_GCS_BUCKET)

        blob = bucket.blob(name)
        if blob.exists():
            blob.make_public()
            return blob.public_url

        blob.upload_from_string(image_bytes, content_type="image/jpeg")
        blob.make_public()
        logger.debug("Uploaded to GCS: %s", blob.public_url)
        return blob.public_url
    except Exception as exc:
        logger.warning("GCS upload failed: %s", exc)
        return None


def get_image_url(product_name: str, amazon_url: str) -> str:
    """
    Download the Amazon image for a product and upload it to GCS.
    Returns the GCS public URL, or the original Amazon URL if GCS is unavailable.
    """
    image_bytes = _download(amazon_url)
    if not image_bytes:
        logger.warning("Could not download image for '%s' — using Amazon URL directly", product_name[:60])
        return amazon_url

    gcs_url = _upload_to_gcs(image_bytes)
    if gcs_url:
        logger.info("    image=gcs  %s", product_name[:60])
        return gcs_url

    logger.debug("GCS unavailable for '%s' — using Amazon URL directly", product_name[:60])
    return amazon_url
