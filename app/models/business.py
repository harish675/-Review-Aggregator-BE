"""
Business model for managing business profiles.
"""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Business(Base):
    """Business model."""
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    address = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    website = Column(String, nullable=True)
    
    # Location
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # External platform IDs
    google_place_id = Column(String, nullable=True, unique=True)
    facebook_page_id = Column(String, nullable=True)
    zomato_restaurant_id = Column(String, nullable=True)
    
    # Aggregated metrics
    average_rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    
    # Extra data
    extra_data = Column(JSON, nullable=True)  # Store additional platform-specific data
    
    # Foreign keys
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    owner = relationship("User", back_populates="businesses")
    reviews = relationship("Review", back_populates="business", cascade="all, delete-orphan")
    subscriptions = relationship("Subscription", back_populates="business")

