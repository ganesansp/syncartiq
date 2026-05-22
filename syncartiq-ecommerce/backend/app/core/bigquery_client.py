from __future__ import annotations

import functools
import logging
from typing import Optional

from google.cloud import bigquery

from app.config import settings

logger = logging.getLogger(__name__)

_client: Optional[bigquery.Client] = None


@functools.lru_cache(maxsize=1)
def get_bigquery_client() -> bigquery.Client:
    """Return a cached BigQuery client instance.

    Uses Application Default Credentials (ADC) or the service account
    pointed to by GOOGLE_APPLICATION_CREDENTIALS env var.
    """
    global _client
    if _client is None:
        project = settings.BIGQUERY_PROJECT_ID or None
        _client = bigquery.Client(project=project)
        logger.info(
            "BigQuery client initialized for project=%s",
            _client.project,
        )
    return _client


def check_bigquery_connection() -> bool:
    """Verify BigQuery connectivity by listing datasets.

    Returns True on success, False on failure.
    """
    try:
        client = get_bigquery_client()
        list(client.list_datasets(max_results=1))
        return True
    except Exception as exc:
        logger.error("BigQuery connectivity check failed: %s", exc)
        return False
