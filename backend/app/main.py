"""
HK Watch Hunter - FastAPI Backend Application
Main entry point for the API server.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging

from backend.config.settings import settings
from backend.models.database import init_db
from backend.api import search, listings, dealers, analytics, watchlist

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("hk_watch_hunter")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("🚀 HK Watch Hunter starting up...")
    init_db()
    logger.info("✅ Database initialized")
    yield
    logger.info("👋 HK Watch Hunter shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    description="The Ultimate Hong Kong Watch Discovery Platform - Aggregating inventory from local dealers, grey market sellers, and enthusiast communities.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://hkwatchhunter.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(search.router, prefix=settings.API_V1_PREFIX)
app.include_router(listings.router, prefix=settings.API_V1_PREFIX)
app.include_router(dealers.router, prefix=settings.API_V1_PREFIX)
app.include_router(analytics.router, prefix=settings.API_V1_PREFIX)
app.include_router(watchlist.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "operational",
        "environment": "development" if settings.DEBUG else "production",
        "endpoints": {
            "docs": "/api/docs",
            "search": f"{settings.API_V1_PREFIX}/search/",
            "trending": f"{settings.API_V1_PREFIX}/search/trending",
            "new_arrivals": f"{settings.API_V1_PREFIX}/search/new-arrivals",
            "deal_of_the_day": f"{settings.API_V1_PREFIX}/search/deal-of-the-day",
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": __import__('datetime').datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
