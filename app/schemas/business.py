"""
Pydantic schemas for Business model.
"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Dict, Any


class BusinessBase(BaseModel):
    """Base business schema."""
    name: str
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None


class BusinessCreate(BusinessBase):
    """Schema for creating a business."""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    google_place_id: Optional[str] = None
    facebook_page_id: Optional[str] = None
    zomato_restaurant_id: Optional[str] = None


class BusinessUpdate(BaseModel):
    """Schema for updating a business."""
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class BusinessResponse(BusinessBase):
    """Schema for business response."""
    id: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    google_place_id: Optional[str] = None
    facebook_page_id: Optional[str] = None
    zomato_restaurant_id: Optional[str] = None
    average_rating: float
    total_reviews: int
    extra_data: Optional[Dict[str, Any]] = None
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_synced_at: Optional[datetime] = None

    class Config:
        from_attributes = True

