"""
Pydantic schemas for Reply model.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReplyBase(BaseModel):
    """Base reply schema."""
    content: str


class ReplyCreate(ReplyBase):
    """Schema for creating a reply."""
    review_id: int
    is_ai_generated: bool = False


class ReplyUpdate(BaseModel):
    """Schema for updating a reply."""
    content: Optional[str] = None
    is_published: Optional[bool] = None


class ReplyResponse(ReplyBase):
    """Schema for reply response."""
    id: int
    is_ai_generated: bool
    is_published: bool
    is_synced_to_platform: bool
    review_id: int
    created_by_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True

