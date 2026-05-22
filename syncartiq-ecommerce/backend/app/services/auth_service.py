from __future__ import annotations

import logging
from typing import Optional

from fastapi import HTTPException, status
from google.api_core.exceptions import BadRequest
from google.cloud import bigquery

from app.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthUserResponse, LoginResponse, RegisterRequest

logger = logging.getLogger(__name__)


def _safe_update_last_login(repo: UserRepository, user_id: str) -> None:
    """Update last_login_at, ignoring streaming-buffer conflicts."""
    try:
        repo.update_last_login(user_id)
    except BadRequest as exc:
        if "streaming buffer" in str(exc):
            logger.debug("Skipping update_last_login for %s — row still in streaming buffer", user_id)
        else:
            raise


def _safe_update_google_sub(repo: UserRepository, user_id: str, google_sub: str) -> None:
    """Link Google sub to existing account, ignoring streaming-buffer conflicts."""
    try:
        repo.update_google_sub(user_id, google_sub)
    except BadRequest as exc:
        if "streaming buffer" in str(exc):
            logger.debug("Skipping update_google_sub for %s — row still in streaming buffer", user_id)
        else:
            raise


def _make_login_response(user: dict) -> LoginResponse:
    expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    token = create_access_token(user["app_user_id"])
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=AuthUserResponse(**{k: v for k, v in user.items() if k in AuthUserResponse.model_fields}),
    )


class AuthService:
    def __init__(self, db: bigquery.Client):
        self.repo = UserRepository(db)

    def register(self, req: RegisterRequest) -> LoginResponse:
        existing = self.repo.find_by_email(req.email.lower())
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )
        user = self.repo.create(
            email=req.email,
            first_name=req.first_name,
            last_name=req.last_name,
            phone_number=req.phone_number,
            password_hash=hash_password(req.password),
            auth_provider="email",
            is_email_verified=False,
        )
        return _make_login_response(user)

    def login(self, email: str, password: str) -> LoginResponse:
        user = self.repo.find_by_email(email.lower())
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        if not user.get("password_hash"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This account uses Google sign-in. Please sign in with Google.",
            )
        if not verify_password(password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        if not user.get("is_active", True):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated.")
        _safe_update_last_login(self.repo, user["app_user_id"])
        return _make_login_response(user)

    def google_auth(self, google_payload: dict) -> LoginResponse:
        email = google_payload.get("email", "").lower()
        google_sub = google_payload.get("sub")
        name_parts = (google_payload.get("name") or "").split(" ", 1)
        first_name = name_parts[0] if name_parts else None
        last_name = name_parts[1] if len(name_parts) > 1 else None

        user = self.repo.find_by_email(email)
        if user:
            if not user.get("google_sub"):
                _safe_update_google_sub(self.repo, user["app_user_id"], google_sub)
                user["google_sub"] = google_sub
            _safe_update_last_login(self.repo, user["app_user_id"])
            return _make_login_response(user)

        user = self.repo.create(
            email=email,
            first_name=first_name,
            last_name=last_name,
            auth_provider="google",
            google_sub=google_sub,
            is_email_verified=True,
        )
        return _make_login_response(user)

    def get_me(self, user_id: str) -> AuthUserResponse:
        user = self.repo.find_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return AuthUserResponse(**{k: v for k, v in user.items() if k in AuthUserResponse.model_fields})

    def forgot_password(self, email: str) -> dict:
        return {"message": "If this email is registered, a reset link has been sent."}

    def reset_password(self, token: str, new_password: str) -> dict:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Password reset via email is not yet fully implemented.",
        )
