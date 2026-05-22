from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import HTTPException, status
from google.cloud import bigquery

from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import AddressCreate, AddressUpdate

logger = logging.getLogger(__name__)


class CustomerService:
    def __init__(self, db: bigquery.Client):
        self.repo = CustomerRepository(db)

    def get_or_create_profile(self, user_id: str, email: Optional[str] = None) -> dict:
        profile = self.repo.find_by_user_id(user_id)
        if profile:
            return profile
        return self.repo.create(user_id, email=email)

    def get_profile(self, user_id: str) -> dict:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
        return profile

    def update_profile(self, user_id: str, data: dict) -> dict:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
        updates = {k: v for k, v in data.items() if v is not None}
        self.repo.update(profile["customer_id"], updates)
        return self.repo.find_by_user_id(user_id)

    def list_addresses(self, user_id: str) -> List[dict]:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            return []
        return self.repo.list_addresses(profile["customer_id"])

    def add_address(self, user_id: str, data: AddressCreate) -> dict:
        profile = self.get_or_create_profile(user_id)
        return self.repo.create_address(profile["customer_id"], data.model_dump())

    def update_address(self, user_id: str, address_id: str, data: AddressUpdate) -> dict:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
        address = self.repo.find_address_by_id(address_id, profile["customer_id"])
        if not address:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found.")
        updates = {k: v for k, v in data.model_dump().items() if v is not None}
        self.repo.update_address(address_id, profile["customer_id"], updates)
        return self.repo.find_address_by_id(address_id, profile["customer_id"])

    def delete_address(self, user_id: str, address_id: str) -> None:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
        address = self.repo.find_address_by_id(address_id, profile["customer_id"])
        if not address:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found.")
        self.repo.delete_address(address_id, profile["customer_id"])

    def get_address(self, user_id: str, address_id: str) -> dict:
        profile = self.repo.find_by_user_id(user_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
        address = self.repo.find_address_by_id(address_id, profile["customer_id"])
        if not address:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found.")
        return address
