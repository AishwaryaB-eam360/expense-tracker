"""Give every test its own empty database, so tests never touch expenses.db."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

test_engine = create_engine(
    "sqlite://",  # no file name: the database lives in memory
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # one shared connection, so all sessions see the same data
)
TestSession = sessionmaker(bind=test_engine, autoflush=False)


def override_get_db():
    """The same as get_db, but with a session on the test database."""
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    """A test client whose requests go to a fresh, empty database."""
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
