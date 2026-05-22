from __future__ import annotations

import logging
from typing import Dict

from fastapi import HTTPException, status
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.config import settings

logger = logging.getLogger(__name__)


def verify_google_token(google_id_token: str) -> Dict[str, str]:
    """Verify a Google OAuth ID token and return user info.

    Args:
        google_id_token: The ID token string from Google OAuth flow.

    Returns:
        Dict with keys: sub, email, name, given_name, family_name, picture.

    Raises:
        HTTPException 401: If token verification fails.
    """
    if not settings.GOOGLE_CLIENT_ID:
        logger.error("GOOGLE_CLIENT_ID is not configured in backend .env")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google OAuth is not configured on the server",
        )

    try:
        request = google_requests.Request()
        id_info = id_token.verify_oauth2_token(
            google_id_token,
            request,
            settings.GOOGLE_CLIENT_ID,
        )
        logger.debug("Google token verified for email=%s", id_info.get("email"))
    except ValueError as exc:
        logger.warning("Google token verification failed — reason: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid Google ID token: {exc}",
        ) from exc

    if id_info.get("aud") != settings.GOOGLE_CLIENT_ID:
        logger.warning(
            "Token aud mismatch: got %s, expected %s",
            id_info.get("aud"),
            settings.GOOGLE_CLIENT_ID,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token audience mismatch",
        )

    return {
        "sub": id_info.get("sub", ""),
        "email": id_info.get("email", ""),
        "name": id_info.get("name", ""),
        "given_name": id_info.get("given_name", ""),
        "family_name": id_info.get("family_name", ""),
        "picture": id_info.get("picture", ""),
        "email_verified": str(id_info.get("email_verified", False)),
    }
