"""Database engine, session factory and the get_db dependency."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///./expenses.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Parent class for all models."""


def get_db():
    """Give one request a session, and close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
