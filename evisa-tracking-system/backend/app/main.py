"""

Main entry point for the FastAPI backend.



This file creates the app, adds middleware (like CORS),

connects to PostgreSQL on startup, and registers all API routes.

"""



from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text



from app.core.config import get_settings

from app.core.database import engine

from app.api.v1.router import api_router



settings = get_settings()





def check_database_connection() -> str:

    """

    Try a simple query to confirm PostgreSQL is reachable.



    Returns:

        "connected" if OK, "disconnected" if the DB is not available.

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



    On startup we test the database connection so you know immediately

    if PostgreSQL is configured correctly.

    """

    db_status = check_database_connection()

    if db_status == "connected":

        print("Database connected successfully.")

    else:

        print(

            "WARNING: Database connection failed. "

            "Check PostgreSQL is running and DATABASE_URL in .env is correct."

        )



    yield  # App runs here



    # Shutdown: close all DB connection pool connections

    engine.dispose()

    print("Database connections closed.")





# Create the FastAPI application instance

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

# CORS (Cross-Origin Resource Sharing)

# ---------------------------------------------------------------------------

app.add_middleware(

    CORSMiddleware,

    allow_origins=[

        "http://localhost:5173",

        "http://127.0.0.1:5173",

        "http://localhost:5174",

        "http://127.0.0.1:5174",

    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)



# ---------------------------------------------------------------------------

# API routes (version 1)

# ---------------------------------------------------------------------------

app.include_router(api_router, prefix="/api/v1")

# Serve uploaded files from /uploads (local storage)
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")





# ---------------------------------------------------------------------------

# Health check route

# ---------------------------------------------------------------------------

@app.get("/health")

def health_check():

    """

    Return server status and database connection status.



    Acceptance test (Phase 2):

        {"status": "ok", "database": "connected"}

    """

    return {

        "status": "ok",

        "database": check_database_connection(),

    }





# ---------------------------------------------------------------------------

# Root route

# ---------------------------------------------------------------------------

@app.get("/")

def root():

    """Welcome message with links to docs."""

    return {

        "message": "EES-Inspired Digital Visa Tracking API",

        "docs": "/docs",

        "health": "/health",

    }


