from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from google.cloud import bigquery

from app.repositories.base_repository import BaseRepository


class CustomerRepository(BaseRepository):

    TABLE = "customer_profiles"
    ADDRESS_TABLE = "customer_addresses"

    # ---------------------------------------------------------------
    # Customer Profile
    # ---------------------------------------------------------------

    def find_by_id(self, customer_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.TABLE)}
            WHERE customer_id = @customer_id
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id)],
        )
        return rows[0] if rows else None

    def find_profile_by_user(self, app_user_id: str) -> Optional[Dict[str, Any]]:
        return self.find_by_user_id(app_user_id)

    def find_by_user_id(self, app_user_id: str) -> Optional[Dict[str, Any]]:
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

    def create(
        self,
        app_user_id: str,
        email: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone_number: Optional[str] = None,
    ) -> Dict[str, Any]:
        customer_id = str(uuid.uuid4())
        customer_code = f"CUST-{customer_id[:8].upper()}"
        now = self._now_iso()
        row = {
            "customer_id": customer_id,
            "app_user_id": app_user_id,
            "customer_code": customer_code,
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "date_of_birth": None,
            "default_shipping_address_id": None,
            "default_billing_address_id": None,
            "default_shipping_method_code": None,
            "default_payment_method_code": None,
            "marketing_opt_in": False,
            "loyalty_status": "standard",
            "created_at": now,
            "updated_at": now,
        }
        self._insert_rows(self.TABLE, [row])
        return row

    def update(self, customer_id: str, updates: Dict[str, Any]) -> None:
        if not updates:
            return
        set_clauses = []
        params: List[bigquery.ScalarQueryParameter] = []

        allowed_fields = {
            "first_name": "STRING",
            "last_name": "STRING",
            "phone_number": "STRING",
            "date_of_birth": "DATE",
            "marketing_opt_in": "BOOL",
            "default_shipping_address_id": "STRING",
            "default_billing_address_id": "STRING",
            "default_shipping_method_code": "STRING",
            "default_payment_method_code": "STRING",
        }

        for field, bq_type in allowed_fields.items():
            if field in updates:
                set_clauses.append(f"{field} = @{field}")
                params.append(bigquery.ScalarQueryParameter(field, bq_type, updates[field]))

        if not set_clauses:
            return

        set_clauses.append("updated_at = @updated_at")
        params.append(bigquery.ScalarQueryParameter("updated_at", "TIMESTAMP", self._now_iso()))
        params.append(bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id))

        query = f"""
            UPDATE {self._table(self.TABLE)}
            SET {', '.join(set_clauses)}
            WHERE customer_id = @customer_id
        """
        self._run_dml(query, params)

    # ---------------------------------------------------------------
    # Addresses
    # ---------------------------------------------------------------

    def list_addresses(self, customer_id: str) -> List[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.ADDRESS_TABLE)}
            WHERE customer_id = @customer_id AND is_active = TRUE
            ORDER BY is_default DESC, created_at DESC
        """
        return self._run_query(
            query,
            [bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id)],
        )

    def find_address_by_id(self, address_id: str, customer_id: str) -> Optional[Dict[str, Any]]:
        query = f"""
            SELECT * FROM {self._table(self.ADDRESS_TABLE)}
            WHERE address_id = @address_id AND customer_id = @customer_id AND is_active = TRUE
            LIMIT 1
        """
        rows = self._run_query(
            query,
            [
                bigquery.ScalarQueryParameter("address_id", "STRING", address_id),
                bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id),
            ],
        )
        return rows[0] if rows else None

    def create_address(self, customer_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        address_id = str(uuid.uuid4())
        now = self._now_iso()

        # If is_default, unset others first
        if data.get("is_default"):
            self._unset_default_addresses(customer_id)

        row = {
            "address_id": address_id,
            "customer_id": customer_id,
            "address_type": data.get("address_type", "shipping"),
            "full_name": data["full_name"],
            "phone_number": data.get("phone_number"),
            "company_name": data.get("company_name"),
            "address_line_1": data["address_line_1"],
            "address_line_2": data.get("address_line_2"),
            "landmark": data.get("landmark"),
            "city": data["city"],
            "state": data["state"],
            "postal_code": data["postal_code"],
            "country": data.get("country", "India"),
            "is_default": data.get("is_default", False),
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        self._insert_rows(self.ADDRESS_TABLE, [row])
        return row

    def update_address(self, address_id: str, customer_id: str, updates: Dict[str, Any]) -> None:
        if not updates:
            return

        if updates.get("is_default"):
            self._unset_default_addresses(customer_id)

        set_clauses = []
        params: List[bigquery.ScalarQueryParameter] = []

        allowed_fields = {
            "address_type": "STRING",
            "full_name": "STRING",
            "phone_number": "STRING",
            "company_name": "STRING",
            "address_line_1": "STRING",
            "address_line_2": "STRING",
            "landmark": "STRING",
            "city": "STRING",
            "state": "STRING",
            "postal_code": "STRING",
            "country": "STRING",
            "is_default": "BOOL",
        }

        for field, bq_type in allowed_fields.items():
            if field in updates and updates[field] is not None:
                set_clauses.append(f"{field} = @{field}")
                params.append(bigquery.ScalarQueryParameter(field, bq_type, updates[field]))

        if not set_clauses:
            return

        set_clauses.append("updated_at = @updated_at")
        params.extend([
            bigquery.ScalarQueryParameter("updated_at", "TIMESTAMP", self._now_iso()),
            bigquery.ScalarQueryParameter("address_id", "STRING", address_id),
            bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id),
        ])

        query = f"""
            UPDATE {self._table(self.ADDRESS_TABLE)}
            SET {', '.join(set_clauses)}
            WHERE address_id = @address_id AND customer_id = @customer_id
        """
        self._run_dml(query, params)

    def delete_address(self, address_id: str, customer_id: str) -> None:
        query = f"""
            UPDATE {self._table(self.ADDRESS_TABLE)}
            SET is_active = FALSE, updated_at = @now
            WHERE address_id = @address_id AND customer_id = @customer_id
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("address_id", "STRING", address_id),
                bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id),
            ],
        )

    def _unset_default_addresses(self, customer_id: str) -> None:
        query = f"""
            UPDATE {self._table(self.ADDRESS_TABLE)}
            SET is_default = FALSE, updated_at = @now
            WHERE customer_id = @customer_id AND is_default = TRUE
        """
        self._run_dml(
            query,
            [
                bigquery.ScalarQueryParameter("now", "TIMESTAMP", self._now_iso()),
                bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id),
            ],
        )
