"""
Pydantic schemas for Notification model.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.notification import NotificationType


class NotificationBase(BaseModel):
    """Base notification schema."""
    title: str
    message: str
    notification_type: NotificationType


class NotificationCreate(NotificationBase):
    """Schema for creating a notification."""
    user_id: int
    business_id: Optional[int] = None
    review_id: Optional[int] = None


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""
    is_read: Optional[bool] = None


class NotificationResponse(NotificationBase):
    """Schema for notification response."""
    id: int
    is_read: bool
    is_sent: bool
    user_id: int
    business_id: Optional[int] = None
    review_id: Optional[int] = None
    created_at: datetime
    read_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True

