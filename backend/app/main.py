"""
main.py — FastAPI application entry point for the AI Data Analyst Agent backend.

Startup sequence:
  1. Load .env via config.py / database.py
  2. Create DB tables via SQLAlchemy (if they don't exist)
  3. Verify Supabase connection and print result to terminal
  4. Register CORS middleware and API routes
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.models import Dataset, History  # noqa: F401 — imported to register ORM models
from app.routes import query, upload
from app.utils.config import settings
from app.utils.database import Base, engine


# ─── Lifespan: startup / shutdown logic ───────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once on startup (before yield) and once on shutdown (after yield).
    - Creates all database tables automatically (CREATE TABLE IF NOT EXISTS).
    - Verifies the Supabase connection and prints status to the terminal.
    """
    print("\n===========================================")
    print("🚀  AI Data Analyst API — starting up...")

    # ── Create tables in Supabase (idempotent) ────────────────────────────────
    try:
        Base.metadata.create_all(bind=engine)
        print("📦  Database tables verified / created.")
    except Exception as e:
        print(f"⚠️   Could not create tables: {e}")

    # ── Verify live connection ────────────────────────────────────────────────
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅  Successfully connected to Supabase Database!")
    except Exception as e:
        print(f"❌  Failed to connect to Supabase Database: {e}")

    print("===========================================\n")

    yield  # Application runs here

    # Shutdown — nothing special needed for SQLAlchemy sync engine
    print("\n🛑  AI Data Analyst API shutting down.")


# ─── App instance ─────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Convert natural-language questions into data analysis using pandas & AI.",
    version="1.0.0",
    lifespan=lifespan,
)


# ─── CORS middleware ──────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Routes ───────────────────────────────────────────────────────────────────

app.include_router(upload.router, prefix="", tags=["Upload"])
app.include_router(query.router, prefix="", tags=["Query"])


# ─── Health check ─────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def read_root():
    """Basic health check — confirms the API is running."""
    return {
        "status": "ok",
        "message": "Welcome to the AI Data Analyst API",
        "docs": "/docs",
    }