"""
Database connection setup using SQLAlchemy.

This file provides:
- engine      → connection to PostgreSQL
- SessionLocal → opens a DB session per request
- Base        → parent class for all models (Phase 3)
- get_db      → FastAPI dependency to inject DB session into routes
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# Create the database engine (connection pool to PostgreSQL)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Check connection is alive before using it
)

# Factory for database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.

    Every model (User, VisaApplication, etc.) will inherit from Base.
    Alembic uses Base.metadata to know which tables to create.
    """
    pass


def get_db():
    """
    FastAPI dependency that gives each request its own DB session.

    Usage in a route (Phase 4+):
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
