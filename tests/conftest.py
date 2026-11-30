"""Test configuration and fixtures."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from changeflow.core.app import create_app
from changeflow.core.database import Base, SessionLocal, engine
from changeflow.models.enums import UserRole
from changeflow.models.user import User


@pytest.fixture(scope="session", autouse=True)
def setup_database() -> Generator:
    """Create database tables before tests and drop them after."""
    Base.metadata.create_all(bind=engine)
    # Create test users
    db = SessionLocal()
    try:
        # Check if test user already exists
        existing = db.query(User).filter(User.id == "00000000-0000-0000-0000-000000000001").first()
        if not existing:
            user = User(
                id="00000000-0000-0000-0000-000000000001",
                email="requester1@example.com",
                username="requester1",
                password_hash="hashed_password",
                role=UserRole.REQUESTER,
            )
            db.add(user)
            db.commit()
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session")
def app() -> Generator:
    """Create FastAPI app instance for testing."""
    _app = create_app()
    yield _app


@pytest.fixture
def client(app) -> Generator:
    """HTTPX test client backed by the FastAPI app (no running server required)."""
    yield TestClient(app=app)


@pytest.fixture
def auth_headers_requester():
    """Auth headers for a Requester user."""
    from jose import jwt
    user_data = {"sub": "requester1", "role": "requester", "type": "user"}
    token = jwt.encode(user_data, "test-secret-key-change-me", algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_reviewer():
    """Auth headers for a Reviewer user."""
    from jose import jwt
    user_data = {"sub": "reviewer1", "role": "reviewer", "type": "user"}
    token = jwt.encode(user_data, "test-secret-key-change-me", algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}