"""
Reply endpoints: CRUD operations for review replies.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.user import User
from app.models.review import Review
from app.models.reply import Reply
from app.schemas.reply import ReplyCreate, ReplyUpdate, ReplyResponse
from app.api.v1.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=ReplyResponse, status_code=status.HTTP_201_CREATED)
async def create_reply(
    reply_data: ReplyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a reply to a review."""
    # Verify review exists and user has access
    review = db.query(Review).filter(Review.id == reply_data.review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    # Check if reply already exists
    existing_reply = db.query(Reply).filter(Reply.review_id == reply_data.review_id).first()
    if existing_reply:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reply already exists for this review"
        )
    
    db_reply = Reply(
        **reply_data.dict(),
        created_by_id=current_user.id
    )
    db.add(db_reply)
    
    # Mark review as responded
    review.is_responded = True
    db.commit()
    db.refresh(db_reply)
    
    return db_reply


@router.get("/review/{review_id}", response_model=ReplyResponse)
async def get_reply_by_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get reply for a specific review."""
    reply = db.query(Reply).filter(Reply.review_id == review_id).first()
    
    if not reply:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found"
        )
    
    return reply


@router.put("/{reply_id}", response_model=ReplyResponse)
async def update_reply(
    reply_id: int,
    reply_data: ReplyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a reply."""
    reply = db.query(Reply).filter(Reply.id == reply_id).first()
    
    if not reply:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found"
        )
    
    update_data = reply_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(reply, field, value)
    
    if reply_data.is_published and not reply.published_at:
        from datetime import datetime
        reply.published_at = datetime.utcnow()
    
    db.commit()
    db.refresh(reply)
    return reply


@router.delete("/{reply_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reply(
    reply_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a reply."""
    reply = db.query(Reply).filter(Reply.id == reply_id).first()
    
    if not reply:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found"
        )
    
    db.delete(reply)
    db.commit()
    return None

