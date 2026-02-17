"""
Helper utility functions used across the application.
"""
from typing import Any, Dict, Optional
from datetime import datetime


def format_datetime(dt: datetime) -> str:
    """Format datetime to ISO string."""
    return dt.isoformat() if dt else None


def calculate_rating_average(ratings: list[float]) -> float:
    """Calculate average rating from a list of ratings."""
    if not ratings:
        return 0.0
    return sum(ratings) / len(ratings)


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize and optionally truncate text."""
    if not text:
        return ""
    text = text.strip()
    if max_length and len(text) > max_length:
        return text[:max_length] + "..."
    return text


def build_pagination_response(
    items: list[Any],
    total: int,
    page: int,
    page_size: int
) -> Dict[str, Any]:
    """Build a standardized pagination response."""
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
    }

