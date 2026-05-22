from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ProductListItem(BaseModel):
    product_id: str
    product_code: Optional[str] = None
    sku: Optional[str] = None
    product_name: str
    product_slug: str
    short_description: Optional[str] = None
    product_image: Optional[str] = None
    brand_name: Optional[str] = None
    category_id: Optional[str] = None
    price_inr: Optional[float] = None
    mrp_inr: Optional[float] = None
    currency_code: str = "INR"
    stock_status: str = "in_stock"
    package_unit: Optional[str] = None
    package_value: Optional[float] = None
    unit_display_label: Optional[str] = None
    average_rating: float = 0.0
    review_count: int = 0
    is_featured: bool = False

    model_config = ConfigDict(from_attributes=True)


class ProductDetail(ProductListItem):
    product_description: Optional[str] = None
    brand_code: Optional[str] = None
    stock_value: int = 0
    is_active: bool = True
    is_searchable: bool = True
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ReviewResponse(BaseModel):
    review_id: str
    product_id: str
    app_user_id: Optional[str] = None
    reviewed_by: Optional[str] = None
    review_title: Optional[str] = None
    review_text: Optional[str] = None
    rating: Optional[float] = None
    sentiment: Optional[str] = None
    is_verified_buyer: bool = False
    is_approved: bool = False
    review_source: str = "platform"
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
