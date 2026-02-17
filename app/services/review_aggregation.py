"""
Review aggregation service: Connect with Google, Facebook, Zomato APIs.
"""
import httpx
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.config import settings
from app.core.logger import logger
from app.models.business import Business
from app.models.review import Review, ReviewPlatform
from app.core.utils import calculate_rating_average


async def fetch_google_reviews(place_id: str) -> List[Dict[str, Any]]:
    """Fetch reviews from Google Places API."""
    if not settings.GOOGLE_PLACES_API_KEY:
        logger.warning("Google Places API key not configured")
        return []
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"https://maps.googleapis.com/maps/api/place/details/json"
            params = {
                "place_id": place_id,
                "fields": "reviews,rating",
                "key": settings.GOOGLE_PLACES_API_KEY
            }
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "OK" and "result" in data:
                reviews = data["result"].get("reviews", [])
                return reviews
            else:
                logger.error(f"Google API error: {data.get('status')}")
                return []
    except Exception as e:
        logger.error(f"Error fetching Google reviews: {e}")
        return []


async def fetch_facebook_reviews(page_id: str) -> List[Dict[str, Any]]:
    """Fetch reviews from Facebook Graph API."""
    if not settings.FACEBOOK_ACCESS_TOKEN:
        logger.warning("Facebook access token not configured")
        return []
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"https://graph.facebook.com/v18.0/{page_id}/ratings"
            params = {
                "access_token": settings.FACEBOOK_ACCESS_TOKEN,
                "fields": "review_text,reviewer,rating,created_time"
            }
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "data" in data:
                return data["data"]
            return []
    except Exception as e:
        logger.error(f"Error fetching Facebook reviews: {e}")
        return []


async def fetch_zomato_reviews(restaurant_id: str) -> List[Dict[str, Any]]:
    """Fetch reviews from Zomato API."""
    if not settings.ZOMATO_API_KEY:
        logger.warning("Zomato API key not configured")
        return []
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"https://developers.zomato.com/api/v2.1/reviews"
            headers = {
                "user-key": settings.ZOMATO_API_KEY
            }
            params = {
                "res_id": restaurant_id
            }
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "user_reviews" in data:
                return [review["review"] for review in data["user_reviews"]]
            return []
    except Exception as e:
        logger.error(f"Error fetching Zomato reviews: {e}")
        return []


def sync_business_reviews(db: Session, business_id: int) -> int:
    """Sync reviews from all connected platforms for a business."""
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        logger.error(f"Business {business_id} not found")
        return 0
    
    import asyncio
    
    # Fetch reviews from all platforms
    reviews_to_add = []
    
    # Google reviews
    if business.google_place_id:
        google_reviews = asyncio.run(fetch_google_reviews(business.google_place_id))
        for review_data in google_reviews:
            # Check if review already exists
            existing = db.query(Review).filter(
                Review.platform_review_id == str(review_data.get("time")),
                Review.platform == ReviewPlatform.GOOGLE,
                Review.business_id == business_id
            ).first()
            
            if not existing:
                from datetime import datetime
                reviews_to_add.append(Review(
                    business_id=business_id,
                    platform=ReviewPlatform.GOOGLE,
                    rating=review_data.get("rating", 0),
                    comment=review_data.get("text", ""),
                    reviewer_name=review_data.get("author_name", ""),
                    platform_review_id=str(review_data.get("time")),
                    review_date=datetime.fromtimestamp(review_data.get("time", 0))
                ))
    
    # Facebook reviews
    if business.facebook_page_id:
        facebook_reviews = asyncio.run(fetch_facebook_reviews(business.facebook_page_id))
        for review_data in facebook_reviews:
            existing = db.query(Review).filter(
                Review.platform_review_id == review_data.get("id"),
                Review.platform == ReviewPlatform.FACEBOOK,
                Review.business_id == business_id
            ).first()
            
            if not existing:
                from datetime import datetime
                from dateutil import parser
                reviews_to_add.append(Review(
                    business_id=business_id,
                    platform=ReviewPlatform.FACEBOOK,
                    rating=review_data.get("rating", 0),
                    comment=review_data.get("review_text", ""),
                    reviewer_name=review_data.get("reviewer", {}).get("name", ""),
                    platform_review_id=review_data.get("id"),
                    review_date=parser.parse(review_data.get("created_time", ""))
                ))
    
    # Zomato reviews
    if business.zomato_restaurant_id:
        zomato_reviews = asyncio.run(fetch_zomato_reviews(business.zomato_restaurant_id))
        for review_data in zomato_reviews:
            existing = db.query(Review).filter(
                Review.platform_review_id == str(review_data.get("review_id")),
                Review.platform == ReviewPlatform.ZOMATO,
                Review.business_id == business_id
            ).first()
            
            if not existing:
                from datetime import datetime
                reviews_to_add.append(Review(
                    business_id=business_id,
                    platform=ReviewPlatform.ZOMATO,
                    rating=review_data.get("rating", 0),
                    comment=review_data.get("review_text", ""),
                    reviewer_name=review_data.get("user", {}).get("name", ""),
                    platform_review_id=str(review_data.get("review_id")),
                    review_date=datetime.fromtimestamp(int(review_data.get("timestamp", 0)))
                ))
    
    # Add new reviews to database
    for review in reviews_to_add:
        db.add(review)
    
    db.commit()
    
    # Update business metrics
    update_business_metrics(db, business_id)
    
    # Update last synced timestamp
    from datetime import datetime
    business.last_synced_at = datetime.utcnow()
    db.commit()
    
    return len(reviews_to_add)


def update_business_metrics(db: Session, business_id: int):
    """Update business rating and review count metrics."""
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        return
    
    reviews = db.query(Review).filter(
        Review.business_id == business_id,
        Review.is_visible == True
    ).all()
    
    if reviews:
        ratings = [review.rating for review in reviews]
        business.average_rating = calculate_rating_average(ratings)
        business.total_reviews = len(reviews)
    else:
        business.average_rating = 0.0
        business.total_reviews = 0
    
    db.commit()

