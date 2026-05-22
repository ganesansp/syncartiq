from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class CategoryResponse(BaseModel):
    category_id: str
    category_code: Optional[str] = None
    category_name: str
    category_slug: str
    parent_category_id: Optional[str] = None
    is_leaf: bool = True
    level: int = 1
    path: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0
    children: List["CategoryResponse"] = []
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


CategoryResponse.model_rebuild()
