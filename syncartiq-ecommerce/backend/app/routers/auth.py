from __future__ import annotations

from fastapi import APIRouter, Depends
from google.cloud import bigquery

from app.core.oauth import verify_google_token
from app.dependencies import get_current_user, get_db
from app.schemas.auth import (
    AuthUserResponse,
    ForgotPasswordRequest,
    GoogleAuthRequest,
    LoginRequest,
    LoginResponse,
    ResetPasswordRequest,
    RegisterRequest,
)
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=LoginResponse, status_code=201)
def register(req: RegisterRequest, db: bigquery.Client = Depends(get_db)):
    return AuthService(db).register(req)


@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest, db: bigquery.Client = Depends(get_db)):
    return AuthService(db).login(req.email, req.password)


@router.post("/google", response_model=LoginResponse)
def google_auth(req: GoogleAuthRequest, db: bigquery.Client = Depends(get_db)):
    payload = verify_google_token(req.id_token)
    return AuthService(db).google_auth(payload)


@router.post("/logout")
def logout():
    # JWT is stateless; client should discard the token
    return {"message": "Logged out successfully."}


@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: bigquery.Client = Depends(get_db)):
    return AuthService(db).forgot_password(req.email)


@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: bigquery.Client = Depends(get_db)):
    return AuthService(db).reset_password(req.token, req.new_password)


@router.get("/me", response_model=AuthUserResponse)
def get_me(user_id: str = Depends(get_current_user), db: bigquery.Client = Depends(get_db)):
    return AuthService(db).get_me(user_id)
