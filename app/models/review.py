"""
Review model for storing reviews from various platforms.
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class ReviewPlatform(str, enum.Enum):
    """Review platform enumeration."""
    GOOGLE = "google"
    FACEBOOK = "facebook"
    ZOMATO = "zomato"
    INTERNAL = "internal"


class Review(Base):
    """Review model."""
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    
    # Review content
    rating = Column(Float, nullable=False)
    comment = Column(Text, nullable=True)
    reviewer_name = Column(String, nullable=True)
    reviewer_email = Column(String, nullable=True)
    
    # Platform information
    platform = Column(Enum(ReviewPlatform), nullable=False)
    platform_review_id = Column(String, nullable=True)  # External platform's review ID
    platform_url = Column(String, nullable=True)
    
    # Status
    is_visible = Column(Boolean, default=True)
    is_responded = Column(Boolean, default=False)
    
    # Foreign keys
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    
    # Timestamps
    review_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    business = relationship("Business", back_populates="reviews")
    replies = relationship("Reply", back_populates="review", cascade="all, delete-orphan")

