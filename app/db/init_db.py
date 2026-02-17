"""
Database initialization script.
Creates tables and optionally seeds initial data.
"""
from app.db.base import Base
from app.db.session import engine
from app.core.logger import logger


def init_db():
    """Initialize database by creating all tables."""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


if __name__ == "__main__":
    init_db()

