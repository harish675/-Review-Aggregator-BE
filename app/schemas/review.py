"""
Pydantic schemas for Review model.
"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from app.models.review import ReviewPlatform


class ReviewBase(BaseModel):
    """Base review schema."""
    rating: float
    comment: Optional[str] = None
    reviewer_name: Optional[str] = None


class ReviewCreate(ReviewBase):
    """Schema for creating a review."""
    business_id: int
    platform: ReviewPlatform
    platform_review_id: Optional[str] = None
    platform_url: Optional[str] = None
    review_date: datetime


class ReviewUpdate(BaseModel):
    """Schema for updating a review."""
    rating: Optional[float] = None
    comment: Optional[str] = None
    is_visible: Optional[bool] = None


class ReviewResponse(ReviewBase):
    """Schema for review response."""
    id: int
    platform: ReviewPlatform
    platform_review_id: Optional[str] = None
    platform_url: Optional[str] = None
    is_visible: bool
    is_responded: bool
    business_id: int
    review_date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

