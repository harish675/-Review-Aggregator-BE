"""
Pydantic schemas for Subscription model.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.subscription import SubscriptionPlan, SubscriptionStatus


class SubscriptionBase(BaseModel):
    """Base subscription schema."""
    plan: SubscriptionPlan
    monthly_price: float
    currency: str = "USD"


class SubscriptionCreate(SubscriptionBase):
    """Schema for creating a subscription."""
    user_id: int
    business_id: Optional[int] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    max_businesses: int = 1
    max_reviews_per_month: int = 100
    ai_replies_enabled: bool = False


class SubscriptionUpdate(BaseModel):
    """Schema for updating a subscription."""
    plan: Optional[SubscriptionPlan] = None
    status: Optional[SubscriptionStatus] = None
    monthly_price: Optional[float] = None


class SubscriptionResponse(SubscriptionBase):
    """Schema for subscription response."""
    id: int
    status: SubscriptionStatus
    user_id: int
    business_id: Optional[int] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    max_businesses: int
    max_reviews_per_month: int
    ai_replies_enabled: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

