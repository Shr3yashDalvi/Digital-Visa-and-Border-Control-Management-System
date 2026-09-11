"""
Main entry point for the FastAPI backend.

Creates the app, adds CORS, registers API routes, and exposes /health.
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import engine

settings = get_settings()


def check_database_connection() -> str:
    """
    Try a simple query to confirm PostgreSQL is reachable.

    Returns:
        "connected" if OK, "disconnected" if the DB is not available.
    Does not raise — safe for /health even when DB is down.
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return "connected"
    except Exception:
        return "disconnected"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs when the app starts and stops.

    On startup we test the database connection (warning only — app still starts).
    """
    db_status = check_database_connection()
    if db_status == "connected":
        print("Database connected successfully.")
    else:
        print(
            "WARNING: Database connection failed. "
            "Check PostgreSQL is running and DATABASE_URL is correct."
        )

    yield  # App runs here

    engine.dispose()
    print("Database connections closed.")


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A learning simulation for digital visa tracking "
        "and airport verification (not a real government system)."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — local Vite + deployed Vercel (from BACKEND_CORS_ORIGINS)
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# API routes (version 1)
# ---------------------------------------------------------------------------
app.include_router(api_router, prefix="/api/v1")

# Serve uploaded files from /uploads (local storage — ephemeral on Render)
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/health")
def health_check():
    """
    Health check for local use and Render.

    Always returns HTTP 200 with status "ok".
    Also reports database status without crashing if DB is down.
    """
    return {
        "status": "ok",
        "database": check_database_connection(),
    }


@app.get("/")
def root():
    """Welcome message with links to docs."""
    return {
        "message": "EES-Inspired Digital Visa Tracking API",
        "docs": "/docs",
        "health": "/health",
    }
