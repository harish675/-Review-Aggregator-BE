"""
Notification service: Send notifications via email, SMS, and in-app.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from sqlalchemy.orm import Session
from datetime import datetime
from app.config import settings
from app.core.logger import logger
from app.models.notification import Notification, NotificationType
from app.models.user import User
from app.models.business import Business
from app.models.review import Review


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: NotificationType,
    business_id: Optional[int] = None,
    review_id: Optional[int] = None
) -> Notification:
    """Create a new notification in the database."""
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        business_id=business_id,
        review_id=review_id
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def send_email_notification(
    user_email: str,
    subject: str,
    body: str
) -> bool:
    """Send an email notification."""
    if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD]):
        logger.warning("SMTP configuration incomplete, skipping email")
        return False
    
    try:
        msg = MIMEMultipart()
        msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
        msg["To"] = user_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        
        logger.info(f"Email notification sent to {user_email}")
        return True
    except Exception as e:
        logger.error(f"Error sending email notification: {e}")
        return False


def notify_new_review(
    db: Session,
    review: Review,
    business: Business
) -> Notification:
    """Create and send notification for a new review."""
    user = db.query(User).filter(User.id == business.owner_id).first()
    if not user:
        logger.error(f"User {business.owner_id} not found")
        return None
    
    # Determine notification type
    notification_type = NotificationType.NEGATIVE_REVIEW if review.rating < 3 else NotificationType.NEW_REVIEW
    
    title = f"New {'Negative' if review.rating < 3 else ''} Review for {business.name}"
    message = f"A {review.rating}-star review was posted on {review.platform.value}."
    if review.comment:
        message += f"\n\nReview: {review.comment[:200]}..."
    
    # Create in-app notification
    notification = create_notification(
        db=db,
        user_id=user.id,
        title=title,
        message=message,
        notification_type=notification_type,
        business_id=business.id,
        review_id=review.id
    )
    
    # Send email if configured
    if user.email:
        email_sent = send_email_notification(
            user_email=user.email,
            subject=title,
            body=message
        )
        if email_sent:
            notification.is_sent = True
            notification.sent_at = datetime.utcnow()
            db.commit()
    
    return notification


def notify_reply_published(
    db: Session,
    review: Review,
    business: Business
) -> Notification:
    """Create notification when a reply is published."""
    user = db.query(User).filter(User.id == business.owner_id).first()
    if not user:
        return None
    
    title = f"Reply Published for {business.name}"
    message = f"Your reply to a review on {review.platform.value} has been published."
    
    notification = create_notification(
        db=db,
        user_id=user.id,
        title=title,
        message=message,
        notification_type=NotificationType.REPLY_PUBLISHED,
        business_id=business.id,
        review_id=review.id
    )
    
    return notification


def notify_subscription_expiring(
    db: Session,
    user_id: int,
    days_remaining: int
) -> Notification:
    """Create notification for expiring subscription."""
    title = "Subscription Expiring Soon"
    message = f"Your subscription will expire in {days_remaining} days. Please renew to continue using all features."
    
    notification = create_notification(
        db=db,
        user_id=user_id,
        title=title,
        message=message,
        notification_type=NotificationType.SUBSCRIPTION_EXPIRING
    )
    
    user = db.query(User).filter(User.id == user_id).first()
    if user and user.email:
        send_email_notification(
            user_email=user.email,
            subject=title,
            body=message
        )
        notification.is_sent = True
        notification.sent_at = datetime.utcnow()
        db.commit()
    
    return notification

