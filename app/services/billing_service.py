"""
Billing service: Handle subscription billing and payments.
"""
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.core.logger import logger
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.user import User


def calculate_subscription_price(plan: SubscriptionPlan) -> float:
    """Calculate monthly price for a subscription plan."""
    pricing = {
        SubscriptionPlan.FREE: 0.0,
        SubscriptionPlan.BASIC: 9.99,
        SubscriptionPlan.PREMIUM: 29.99,
        SubscriptionPlan.ENTERPRISE: 99.99
    }
    return pricing.get(plan, 0.0)


def get_plan_limits(plan: SubscriptionPlan) -> Dict[str, Any]:
    """Get feature limits for a subscription plan."""
    limits = {
        SubscriptionPlan.FREE: {
            "max_businesses": 1,
            "max_reviews_per_month": 50,
            "ai_replies_enabled": False,
            "api_sync_enabled": True,
            "custom_branding": False
        },
        SubscriptionPlan.BASIC: {
            "max_businesses": 3,
            "max_reviews_per_month": 200,
            "ai_replies_enabled": True,
            "api_sync_enabled": True,
            "custom_branding": False
        },
        SubscriptionPlan.PREMIUM: {
            "max_businesses": 10,
            "max_reviews_per_month": 1000,
            "ai_replies_enabled": True,
            "api_sync_enabled": True,
            "custom_branding": True
        },
        SubscriptionPlan.ENTERPRISE: {
            "max_businesses": -1,  # Unlimited
            "max_reviews_per_month": -1,  # Unlimited
            "ai_replies_enabled": True,
            "api_sync_enabled": True,
            "custom_branding": True
        }
    }
    return limits.get(plan, limits[SubscriptionPlan.FREE])


def create_subscription(
    db: Session,
    user_id: int,
    plan: SubscriptionPlan,
    business_id: Optional[int] = None,
    duration_months: int = 1
) -> Subscription:
    """Create a new subscription for a user."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")
    
    # Cancel existing active subscriptions
    existing = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status == SubscriptionStatus.ACTIVE
    ).all()
    
    for sub in existing:
        sub.status = SubscriptionStatus.CANCELLED
        sub.cancelled_at = datetime.utcnow()
    
    # Get plan limits
    limits = get_plan_limits(plan)
    price = calculate_subscription_price(plan)
    
    # Create new subscription
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=30 * duration_months) if plan != SubscriptionPlan.FREE else None
    
    subscription = Subscription(
        user_id=user_id,
        business_id=business_id,
        plan=plan,
        status=SubscriptionStatus.ACTIVE if plan != SubscriptionPlan.FREE else SubscriptionStatus.TRIAL,
        monthly_price=price,
        start_date=start_date,
        end_date=end_date,
        max_businesses=limits["max_businesses"],
        max_reviews_per_month=limits["max_reviews_per_month"],
        ai_replies_enabled=limits["ai_replies_enabled"]
    )
    
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    logger.info(f"Created {plan.value} subscription for user {user_id}")
    return subscription


def check_subscription_limits(
    db: Session,
    user_id: int,
    feature: str
) -> bool:
    """Check if user's subscription allows a specific feature."""
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        # Default to free plan limits
        limits = get_plan_limits(SubscriptionPlan.FREE)
    else:
        limits = get_plan_limits(subscription.plan)
    
    if feature == "ai_replies":
        return limits.get("ai_replies_enabled", False)
    elif feature == "api_sync":
        return limits.get("api_sync_enabled", True)
    elif feature == "custom_branding":
        return limits.get("custom_branding", False)
    
    return False


def process_payment(amount: float, currency: str = "USD") -> Dict[str, Any]:
    """
    Process a payment (placeholder - integrate with Stripe/PayPal/etc).
    
    In production, this would integrate with a payment processor.
    """
    logger.info(f"Processing payment: {amount} {currency}")
    
    # Placeholder implementation
    # In production, integrate with Stripe, PayPal, or another payment processor
    return {
        "success": True,
        "transaction_id": f"txn_{datetime.utcnow().timestamp()}",
        "amount": amount,
        "currency": currency
    }

