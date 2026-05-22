"""session_manager.py — ADK InMemorySessionService wrapper with JWT validation."""

from __future__ import annotations

from typing import Optional

from jose import JWTError, jwt
from google.adk.sessions import InMemorySessionService

import config

_session_service = InMemorySessionService()

APP_NAME = "syncartiq_assistant"


def validate_token(token: str) -> dict:
    """
    Validate a JWT from the ecommerce backend.
    Returns the decoded payload or raises ValueError.
    """
    try:
        payload = jwt.decode(
            token,
            config.JWT_SECRET,
            algorithms=[config.JWT_ALGORITHM],
        )
        return payload
    except JWTError as exc:
        raise ValueError(f"Invalid token: {exc}") from exc


def get_user_id_from_token(token: str) -> str:
    """Extract app_user_id (stored as 'sub') from JWT."""
    payload = validate_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise ValueError("Token missing 'sub' claim")
    return user_id


async def get_or_create_session(user_id: str, session_id: Optional[str] = None):
    """
    Return an existing ADK session or create a new one.
    session_id defaults to user_id (one active session per user).
    """
    sid = session_id or user_id
    session = await _session_service.get_session(
        app_name=APP_NAME, user_id=user_id, session_id=sid
    )
    if session is None:
        session = await _session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=sid
        )
    return session


async def delete_session(user_id: str, session_id: Optional[str] = None) -> bool:
    sid = session_id or user_id
    try:
        await _session_service.delete_session(
            app_name=APP_NAME, user_id=user_id, session_id=sid
        )
        return True
    except Exception:
        return False


def get_session_service() -> InMemorySessionService:
    return _session_service
