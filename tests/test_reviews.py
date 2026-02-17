"""
Tests for review endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime
from app.main import app
from app.db.session import SessionLocal
from app.models.user import User
from app.models.business import Business
from app.models.review import Review, ReviewPlatform
from app.core.security import get_password_hash, create_access_token

client = TestClient(app)


@pytest.fixture
def db():
    """Database session fixture."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpassword123"),
        full_name="Test User"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_business(db, test_user):
    """Create a test business."""
    business = Business(
        name="Test Restaurant",
        description="A test restaurant",
        owner_id=test_user.id
    )
    db.add(business)
    db.commit()
    db.refresh(business)
    return business


@pytest.fixture
def auth_token(test_user):
    """Get authentication token."""
    return create_access_token(data={"sub": test_user.id})


def test_create_review(test_business, auth_token):
    """Test creating a review."""
    response = client.post(
        "/api/v1/reviews/",
        json={
            "rating": 4.5,
            "comment": "Great food!",
            "reviewer_name": "John Doe",
            "business_id": test_business.id,
            "platform": "google",
            "review_date": datetime.utcnow().isoformat()
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["rating"] == 4.5
    assert data["comment"] == "Great food!"


def test_get_business_reviews(test_business, auth_token, db):
    """Test getting reviews for a business."""
    # Create a test review
    review = Review(
        business_id=test_business.id,
        rating=4.0,
        comment="Good service",
        platform=ReviewPlatform.GOOGLE,
        review_date=datetime.utcnow()
    )
    db.add(review)
    db.commit()
    
    response = client.get(
        f"/api/v1/reviews/business/{test_business.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data[0]["rating"] == 4.0

