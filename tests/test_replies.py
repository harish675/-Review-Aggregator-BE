"""
Tests for reply endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime
from app.main import app
from app.db.session import SessionLocal
from app.models.user import User
from app.models.business import Business
from app.models.review import Review, ReviewPlatform
from app.models.reply import Reply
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
        owner_id=test_user.id
    )
    db.add(business)
    db.commit()
    db.refresh(business)
    return business


@pytest.fixture
def test_review(db, test_business):
    """Create a test review."""
    review = Review(
        business_id=test_business.id,
        rating=3.5,
        comment="Average experience",
        platform=ReviewPlatform.GOOGLE,
        review_date=datetime.utcnow()
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@pytest.fixture
def auth_token(test_user):
    """Get authentication token."""
    return create_access_token(data={"sub": test_user.id})


def test_create_reply(test_review, auth_token):
    """Test creating a reply to a review."""
    response = client.post(
        "/api/v1/replies/",
        json={
            "review_id": test_review.id,
            "content": "Thank you for your feedback. We appreciate your input.",
            "is_ai_generated": False
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Thank you for your feedback. We appreciate your input."
    assert data["is_published"] == False


def test_get_reply_by_review(test_review, auth_token, db):
    """Test getting reply for a review."""
    # Create a reply
    reply = Reply(
        review_id=test_review.id,
        content="Thank you for your feedback!",
        is_ai_generated=False
    )
    db.add(reply)
    db.commit()
    
    response = client.get(
        f"/api/v1/replies/review/{test_review.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Thank you for your feedback!"

