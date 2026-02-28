from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import connect_mongodb, close_mongodb
from app.redis_client import connect_redis, close_redis
from app.routers import router as url_router
from app.health import router as health_router
from app.logger import logger

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up URL Shortener API...")
    await connect_mongodb()
    await connect_redis()
    yield
    # Shutdown
    logger.info("Shutting down URL Shortener API...")
    await close_redis()
    await close_mongodb()


app = FastAPI(
    title="URL Shortener API",
    description="A production-ready URL shortener service",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(url_router)
app.include_router(health_router, prefix="/health", tags=["health"])


@app.get("/")
async def root():
    return {
        "message": "URL Shortener API",
        "docs": "/docs",
        "health": "/health"
    }
