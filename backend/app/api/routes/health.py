"""
Health check endpoint.
"""

from fastapi import APIRouter
from app.config import get_settings
from app.schemas.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check application health and configuration status."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        demo_mode=settings.DEMO_MODE,
        llm_configured=bool(settings.GOOGLE_API_KEY),
        jenkins_configured=bool(settings.JENKINS_TOKEN),
    )
