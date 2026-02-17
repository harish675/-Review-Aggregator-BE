"""
AI reply service: Generate AI-powered responses to reviews using OpenAI.
"""
import httpx
from typing import Optional, Dict, Any
from app.config import settings
from app.core.logger import logger
from app.models.review import Review


async def generate_ai_reply(review: Review, business_name: str, tone: str = "professional") -> Optional[str]:
    """
    Generate an AI-powered reply to a review using OpenAI.
    
    Args:
        review: The review object to respond to
        business_name: Name of the business
        tone: Tone of the reply (professional, friendly, casual)
    
    Returns:
        Generated reply text or None if generation fails
    """
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured")
        return None
    
    # Build prompt based on review rating
    if review.rating >= 4:
        prompt_context = "positive"
        response_style = "thank the customer and highlight what they enjoyed"
    elif review.rating >= 3:
        prompt_context = "neutral"
        response_style = "acknowledge their feedback and thank them"
    else:
        prompt_context = "negative"
        response_style = "apologize, acknowledge the issue, and offer to make it right"
    
    prompt = f"""You are a customer service representative for {business_name}.

A customer left a {prompt_context} review with a {review.rating}-star rating.

Review comment: "{review.comment or 'No comment provided'}"

Write a {tone} and professional response that:
1. {response_style}
2. Is concise (2-3 sentences)
3. Shows genuine care and appreciation
4. If negative, offers to connect offline to resolve the issue

Response:"""
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant that writes professional customer service responses."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 200,
                "temperature": 0.7
            }
            
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "choices" in data and len(data["choices"]) > 0:
                reply_text = data["choices"][0]["message"]["content"].strip()
                logger.info(f"Generated AI reply for review {review.id}")
                return reply_text
            else:
                logger.error("OpenAI API returned unexpected response format")
                return None
                
    except httpx.HTTPStatusError as e:
        logger.error(f"OpenAI API HTTP error: {e.response.status_code} - {e.response.text}")
        return None
    except Exception as e:
        logger.error(f"Error generating AI reply: {e}")
        return None


async def generate_custom_ai_reply(
    review_text: str,
    rating: float,
    business_name: str,
    custom_instructions: Optional[str] = None
) -> Optional[str]:
    """
    Generate a custom AI reply with additional instructions.
    
    Args:
        review_text: The review text
        rating: Review rating
        business_name: Name of the business
        custom_instructions: Additional instructions for the AI
    
    Returns:
        Generated reply text or None if generation fails
    """
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured")
        return None
    
    prompt = f"""Write a professional customer service response for {business_name}.

Review: "{review_text}"
Rating: {rating} stars

{f'Additional instructions: {custom_instructions}' if custom_instructions else ''}

Keep the response concise (2-3 sentences), professional, and empathetic."""

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant that writes professional customer service responses."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 200,
                "temperature": 0.7
            }
            
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"].strip()
            return None
                
    except Exception as e:
        logger.error(f"Error generating custom AI reply: {e}")
        return None

