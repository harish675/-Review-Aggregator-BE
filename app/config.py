"""
Configuration management for the application.
Handles environment variables, API keys, and database configuration.
"""
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "Review Aggregator API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    # Default to SQLite for easier development setup
    # For PostgreSQL, set DATABASE_URL in .env file: postgresql://postgres:postgres@localhost:5432/review_aggregator
    DATABASE_URL: str = "postgresql://postgres:db123@localhost:5432/review_aggregator"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # External API Keys
    GOOGLE_API_KEY: Optional[str] = None
    GOOGLE_PLACES_API_KEY: Optional[str] = None
    FACEBOOK_ACCESS_TOKEN: Optional[str] = None
    ZOMATO_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    
    # Redis (for Celery)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Email (for notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

