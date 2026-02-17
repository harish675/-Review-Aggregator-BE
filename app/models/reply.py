"""
Reply model for business responses to reviews.
"""
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Reply(Base):
    """Reply model for business responses to reviews."""
    __tablename__ = "replies"

    id = Column(Integer, primary_key=True, index=True)
    
    # Reply content
    content = Column(Text, nullable=False)
    
    # AI-generated flag
    is_ai_generated = Column(Boolean, default=False)
    
    # Status
    is_published = Column(Boolean, default=False)
    is_synced_to_platform = Column(Boolean, default=False)
    
    # Foreign keys
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # User who created/approved
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    published_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    review = relationship("Review", back_populates="replies")

