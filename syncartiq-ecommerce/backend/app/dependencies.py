from __future__ import annotations

import logging
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError

from app.config import settings
from app.core.bigquery_client import get_bigquery_client
from app.core.security import decode_access_token
from google.cloud import bigquery

logger = logging.getLogger(__name__)

bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> bigquery.Client:
    """FastAPI dependency that returns the shared BigQuery client."""
    return get_bigquery_client()


def _extract_user_id_from_token(
    credentials: Optional[HTTPAuthorizationCredentials],
) -> Optional[str]:
    """Extract app_user_id from Bearer token, or return None."""
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        user_id: Optional[str] = payload.get("sub")
        return user_id
    except JWTError:
        return None


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> Optional[str]:
    """Return the current user's app_user_id or None (for optional auth routes)."""
    return _extract_user_id_from_token(credentials)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> str:
    """Return the current user's app_user_id.

    Raises HTTP 401 if no valid token is provided.
    """
    user_id = _extract_user_id_from_token(credentials)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id
