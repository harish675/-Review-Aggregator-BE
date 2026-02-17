# Review Aggregator Backend API

A FastAPI-based backend service for aggregating reviews from multiple platforms (Google, Facebook, Zomato) and providing AI-powered reply generation.

## Features

- **Multi-platform Review Aggregation**: Sync reviews from Google, Facebook, and Zomato
- **AI-Powered Replies**: Generate professional responses using OpenAI
- **User Authentication**: JWT-based authentication system
- **Business Management**: CRUD operations for business profiles
- **Subscription Management**: Multiple subscription tiers with feature limits
- **Notifications**: In-app and email notifications for new reviews and events
- **Background Tasks**: Celery-based scheduled jobs for review syncing and AI reply generation
- **Database Migrations**: Alembic for schema versioning

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Background Tasks**: Celery with Redis
- **Migrations**: Alembic
- **Testing**: Pytest

## Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI entrypoint
│   ├── config.py               # Environment variables and configuration
│   ├── core/                   # Core utilities (security, logging, utils)
│   ├── models/                 # SQLAlchemy database models
│   ├── schemas/                # Pydantic schemas for validation
│   ├── api/v1/                 # API route handlers
│   ├── services/               # Business logic and external integrations
│   ├── db/                     # Database setup and session management
│   └── tasks/                  # Celery background tasks
├── tests/                      # Test suite
├── alembic/                    # Database migrations
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container configuration
├── docker-compose.yml         # Multi-container setup
└── README.md                   # This file
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- Database: SQLite (default, no setup required) or PostgreSQL 15+ (for production)
- Redis (for Celery, optional for basic functionality)
- Docker and Docker Compose (optional)

### Local Development Setup

1. **Clone the repository and navigate to backend directory**

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration (optional for basic setup)
   ```

5. **Set up the database**

   **Option A: SQLite (Default - No setup required)**
   ```bash
   # The app defaults to SQLite, so you can skip this step
   # Just run migrations to create tables
   alembic upgrade head
   
   # Or initialize database directly
   python -m app.db.init_db
   ```

   **Option B: PostgreSQL (Recommended for production)**
   ```bash
   # Create database
   createdb review_aggregator
   
   # Update .env file with your PostgreSQL credentials:
   # DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/review_aggregator
   
   # Run migrations
   alembic upgrade head
   ```

6. **Run the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Run Celery worker** (in a separate terminal)
   ```bash
   celery -A app.tasks.celery_worker.celery_app worker --loglevel=info
   ```

8. **Run Celery beat** (for scheduled tasks, in another terminal)
   ```bash
   celery -A app.tasks.celery_worker.celery_app beat --loglevel=info
   ```

### Docker Setup

1. **Copy environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. **Start all services**
   ```bash
   docker-compose up -d
   ```

3. **Run database migrations**
   ```bash
   docker-compose exec api alembic upgrade head
   ```

4. **View logs**
   ```bash
   docker-compose logs -f
   ```

## API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment Variables

Key environment variables (see `.env.example` for full list):

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: Secret key for JWT token signing
- `GOOGLE_PLACES_API_KEY`: Google Places API key
- `FACEBOOK_ACCESS_TOKEN`: Facebook Graph API access token
- `ZOMATO_API_KEY`: Zomato API key
- `OPENAI_API_KEY`: OpenAI API key for AI reply generation
- `SMTP_*`: Email configuration for notifications

## Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback migration:
```bash
alembic downgrade -1
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get access token
- `GET /api/v1/auth/me` - Get current user info

### Businesses
- `GET /api/v1/businesses/` - List user's businesses
- `POST /api/v1/businesses/` - Create new business
- `GET /api/v1/businesses/{id}` - Get business details
- `PUT /api/v1/businesses/{id}` - Update business
- `DELETE /api/v1/businesses/{id}` - Delete business

### Reviews
- `GET /api/v1/reviews/business/{business_id}` - Get reviews for a business
- `GET /api/v1/reviews/{id}` - Get review details
- `POST /api/v1/reviews/` - Create new review (typically from sync)

### Replies
- `POST /api/v1/replies/` - Create reply to a review
- `GET /api/v1/replies/review/{review_id}` - Get reply for a review
- `PUT /api/v1/replies/{id}` - Update reply
- `DELETE /api/v1/replies/{id}` - Delete reply

### Notifications
- `GET /api/v1/notifications/` - Get user notifications
- `GET /api/v1/notifications/{id}` - Get notification details
- `PUT /api/v1/notifications/{id}/read` - Mark notification as read
- `PUT /api/v1/notifications/read-all` - Mark all as read

### Subscriptions
- `GET /api/v1/subscriptions/` - Get user subscriptions
- `GET /api/v1/subscriptions/active` - Get active subscription
- `POST /api/v1/subscriptions/` - Create subscription
- `PUT /api/v1/subscriptions/{id}` - Update subscription
- `POST /api/v1/subscriptions/{id}/cancel` - Cancel subscription

## Background Tasks

Scheduled tasks (configured in Celery Beat):

- `sync_all_business_reviews`: Sync reviews from all platforms (runs daily)
- `generate_ai_replies_for_pending_reviews`: Generate AI replies for negative reviews
- `check_expiring_subscriptions`: Send notifications for expiring subscriptions
- `send_daily_notifications`: Send daily digest notifications

## Development

### Code Style

The project uses:
- **Black** for code formatting
- **Flake8** for linting
- **MyPy** for type checking

Format code:
```bash
black app/
```

Lint code:
```bash
flake8 app/
```

Type check:
```bash
mypy app/
```

## License

[Your License Here]

## Contributing

[Contributing Guidelines Here]

