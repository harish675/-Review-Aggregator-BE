"""
Scheduled background tasks for review syncing, alerts, and AI replies.
"""
from celery import shared_task
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.db.session import SessionLocal
from app.core.logger import logger
from app.models.business import Business
from app.models.review import Review
from app.models.subscription import Subscription, SubscriptionStatus
from app.services.review_aggregation import sync_business_reviews
from app.services.ai_reply_service import generate_ai_reply
from app.services.notification_service import notify_subscription_expiring
from app.models.reply import Reply


@shared_task(name="sync_all_business_reviews")
def sync_all_business_reviews():
    """Sync reviews for all businesses that have platform IDs configured."""
    db: Session = SessionLocal()
    try:
        businesses = db.query(Business).filter(
            (Business.google_place_id.isnot(None)) |
            (Business.facebook_page_id.isnot(None)) |
            (Business.zomato_restaurant_id.isnot(None))
        ).all()
        
        total_synced = 0
        for business in businesses:
            try:
                count = sync_business_reviews(db, business.id)
                total_synced += count
                logger.info(f"Synced {count} reviews for business {business.id}")
            except Exception as e:
                logger.error(f"Error syncing reviews for business {business.id}: {e}")
        
        logger.info(f"Completed review sync: {total_synced} new reviews across {len(businesses)} businesses")
        return {"synced_reviews": total_synced, "businesses_processed": len(businesses)}
    finally:
        db.close()


@shared_task(name="generate_ai_replies_for_pending_reviews")
def generate_ai_replies_for_pending_reviews():
    """Generate AI replies for reviews that don't have responses yet."""
    db: Session = SessionLocal()
    try:
        # Find reviews without replies that need responses
        reviews = db.query(Review).filter(
            Review.is_responded == False,
            Review.is_visible == True,
            Review.rating < 4  # Focus on negative/neutral reviews
        ).limit(10).all()  # Process 10 at a time
        
        generated_count = 0
        for review in reviews:
            try:
                business = db.query(Business).filter(Business.id == review.business_id).first()
                if not business:
                    continue
                
                # Check if reply already exists
                existing_reply = db.query(Reply).filter(Reply.review_id == review.id).first()
                if existing_reply:
                    continue
                
                # Generate AI reply
                import asyncio
                reply_text = asyncio.run(generate_ai_reply(review, business.name))
                
                if reply_text:
                    reply = Reply(
                        review_id=review.id,
                        content=reply_text,
                        is_ai_generated=True,
                        is_published=False
                    )
                    db.add(reply)
                    review.is_responded = True
                    db.commit()
                    generated_count += 1
                    logger.info(f"Generated AI reply for review {review.id}")
            except Exception as e:
                logger.error(f"Error generating AI reply for review {review.id}: {e}")
                db.rollback()
        
        logger.info(f"Generated {generated_count} AI replies")
        return {"generated_replies": generated_count}
    finally:
        db.close()


@shared_task(name="check_expiring_subscriptions")
def check_expiring_subscriptions():
    """Check for subscriptions expiring soon and send notifications."""
    db: Session = SessionLocal()
    try:
        # Find subscriptions expiring in the next 7 days
        expiration_threshold = datetime.utcnow() + timedelta(days=7)
        
        expiring_subscriptions = db.query(Subscription).filter(
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.end_date.isnot(None),
            Subscription.end_date <= expiration_threshold,
            Subscription.end_date > datetime.utcnow()
        ).all()
        
        notified_count = 0
        for subscription in expiring_subscriptions:
            try:
                days_remaining = (subscription.end_date - datetime.utcnow()).days
                notify_subscription_expiring(db, subscription.user_id, days_remaining)
                notified_count += 1
            except Exception as e:
                logger.error(f"Error notifying user {subscription.user_id} about expiring subscription: {e}")
        
        logger.info(f"Checked {len(expiring_subscriptions)} expiring subscriptions, notified {notified_count} users")
        return {"notified_users": notified_count}
    finally:
        db.close()


@shared_task(name="send_daily_notifications")
def send_daily_notifications():
    """Send daily digest notifications to users."""
    db: Session = SessionLocal()
    try:
        # This is a placeholder for daily notification digest
        # In production, you might want to:
        # - Send summary of new reviews
        # - Send performance metrics
        # - Send actionable insights
        
        logger.info("Daily notification digest task completed")
        return {"status": "completed"}
    finally:
        db.close()


@shared_task(name="sync_single_business_reviews")
def sync_single_business_reviews(business_id: int):
    """Sync reviews for a single business (can be called on-demand)."""
    db: Session = SessionLocal()
    try:
        count = sync_business_reviews(db, business_id)
        logger.info(f"Synced {count} reviews for business {business_id}")
        return {"synced_reviews": count, "business_id": business_id}
    finally:
        db.close()

