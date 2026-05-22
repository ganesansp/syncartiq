from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):

    TABLE = "app_users"

    def find_by_id(self, app_user_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE app_user_id = @app_user_id
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id)],
        )
        return rows[0] if rows else None

    def find_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE email_normalized = @email_normalized
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("email_normalized", "STRING", email.lower().strip())],
        )
        return rows[0] if rows else None

    def find_by_google_sub(self, google_sub: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE google_sub = @google_sub
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("google_sub", "STRING", google_sub)],
        )
        return rows[0] if rows else None

    def create(
        self,
        email: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone_number: Optional[str] = None,
        password_hash: Optional[str] = None,
        auth_provider: str = "email",
        google_sub: Optional[str] = None,
        is_email_verified: bool = False,
    ) -> Dict[str, Any]:
        app_user_id = str(uuid.uuid4())
        now = self._now_iso()
        row = {
            "app_user_id": app_user_id,
            "email": email,
            "email_normalized": email.lower().strip(),
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "password_hash": password_hash,
            "auth_provider": auth_provider,
            "google_sub": google_sub,
            "is_email_verified": is_email_verified,
            "is_active": True,
            "is_guest": False,
            "last_login_at": now,
            "created_at": now,
            "updated_at": now,
        }
        self._insert_rows(self.TABLE, [row])
        return row

    def update_last_login(self, app_user_id: str) -> None:
        query = f"""
            UPDATE {self._table(self.TABLE)}
            SET last_login_at = @now, updated_at = @now
            WHERE app_user_id = @app_user_id
        """
        now = self._now_iso()
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", now),
                bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id),
            ],
        )

    def update_password(self, app_user_id: str, password_hash: str) -> None:
        query = f"""
            UPDATE {self._table(self.TABLE)}
            SET password_hash = @password_hash, updated_at = @now
            WHERE app_user_id = @app_user_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("password_hash", "STRING", password_hash),
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id),
            ],
        )

    def update_google_sub(self, app_user_id: str, google_sub: str) -> None:
        query = f"""
            UPDATE {self._table(self.TABLE)}
            SET google_sub = @google_sub, auth_provider = 'google', updated_at = @now
            WHERE app_user_id = @app_user_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("google_sub", "STRING", google_sub),
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("app_user_id", "STRING", app_user_id),
            ],
        )
