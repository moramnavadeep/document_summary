"""
DocMind FastAPI Main Application Gateway.
Provides RESTful APIs, Swagger documentation, health checks, and Prometheus metrics.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import structlog
from prometheus_client import make_asgi_app

from .core.config import settings
from .api.v1 import api_v1_router
try:
    from infrastructure.qdrant.collections import init_qdrant_collections
except ImportError:
    init_qdrant_collections = None

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting DocMind API Gateway", version=settings.VERSION)
    try:
        init_qdrant_collections(url=settings.QDRANT_URL)
    except Exception as e:
        logger.warning("Could not auto-initialize Qdrant collections at startup", error=str(e))
    yield
    logger.info("Shutting down DocMind API Gateway")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Commercial-Grade Enterprise Document Intelligence & Knowledge Platform API",
    lifespan=lifespan,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# CORS configuration for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Prometheus Metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Include API v1 Routers
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["system"])
def health_check():
    return {
        "status": "healthy",
        "service": "docmind-api",
        "version": settings.VERSION,
    }
