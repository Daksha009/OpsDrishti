"""
OpsDrishti — FastAPI Application Entry Point.

AI-Powered CI/CD Observability and Failure Diagnosis Platform
integrating Jenkins, Docker, and AWS with Google Gemini for intelligent
build failure analysis, pipeline generation, and conversational DevOps support.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.models.database import create_tables
from app.api.routes import health, chat, analyzer, generator, jenkins


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan -- startup and shutdown events."""
    settings = get_settings()

    # Initialize database tables
    print("[DB] Initializing database...")
    db_url = settings.DATABASE_URL.replace("+aiosqlite", "")
    create_tables(db_url)

    # Log configuration status
    print(f"[OpsDrishti] v{settings.APP_VERSION}")
    print(f"  Environment: {settings.APP_ENV}")
    print(f"  Demo Mode: {'ON' if settings.DEMO_MODE else 'OFF'}")
    print(f"  LLM: {'Configured' if settings.GOOGLE_API_KEY else 'Not configured'}")
    print(f"  Model: {settings.MODEL_NAME}")
    print(f"  Jenkins: {'Configured' if settings.JENKINS_TOKEN else 'Demo mode (no token)'}")

    yield

    # Shutdown
    print("[OpsDrishti] Shutting down...")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="OpsDrishti — AI-Powered CI/CD Observability and Failure Diagnosis Platform",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register API routes
    api_prefix = "/api"
    app.include_router(health.router, prefix=api_prefix)
    app.include_router(chat.router, prefix=api_prefix)
    app.include_router(analyzer.router, prefix=api_prefix)
    app.include_router(generator.router, prefix=api_prefix)
    app.include_router(jenkins.router, prefix=api_prefix)

    return app


# Create app instance for uvicorn
app = create_app()
