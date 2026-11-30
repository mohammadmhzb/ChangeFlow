"""Database module for ChangeFlow using SQLAlchemy."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Database URL from environment variable, defaulting to SQLite for testing.
# For production deployment, set DATABASE_URL to a PostgreSQL connection string.
# Example: export DATABASE_URL="postgresql://user:password@host/dbname"
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./changeflow_test.db",
)

# Engine configuration
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False, connect_args=connect_args)

class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()