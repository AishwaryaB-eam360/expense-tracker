"""The FastAPI application."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401  (registers the tables on Base)
from app.database import Base, engine
from app.graphql_schema import graphql_app
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the tables when the server starts."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Expense Tracker", lifespan=lifespan)

app.include_router(router)
app.include_router(graphql_app, prefix="/graphql")

# The web page. It is mounted last, so the API routes above are matched first.
static_dir = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
