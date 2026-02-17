#!/usr/bin/env python3
"""
Quick database setup script.
Creates tables using SQLAlchemy (works with both SQLite and PostgreSQL).
"""
import sys
from app.db.base import Base
from app.db.session import engine
from app.core.logger import logger

def setup_database():
    """Create all database tables."""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {e}")
        logger.info("\n💡 Tips:")
        logger.info("   - For SQLite (default): No setup needed, just run this script")
        logger.info("   - For PostgreSQL: Make sure PostgreSQL is running and update DATABASE_URL in .env")
        logger.info("   - Example PostgreSQL URL: postgresql://postgres:postgres@localhost:5432/review_aggregator")
        return False

if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)

