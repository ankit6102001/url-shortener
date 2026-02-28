from fastapi import APIRouter
from app.database import get_database
from app.redis_client import get_redis, is_redis_enabled

router = APIRouter()


@router.get("/health")
async def health_check():
    """Check the health of the application and its dependencies."""
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    # Check MongoDB
    try:
        db = get_database()
        await db.command("ping")
        health_status["services"]["mongodb"] = "connected"
    except Exception as e:
        health_status["services"]["mongodb"] = f"disconnected: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Check Redis (only if enabled)
    if is_redis_enabled():
        try:
            redis = get_redis()
            await redis.ping()
            health_status["services"]["redis"] = "connected"
        except Exception as e:
            health_status["services"]["redis"] = f"disconnected: {str(e)}"
            health_status["status"] = "degraded"
    else:
        health_status["services"]["redis"] = "disabled"
    
    return health_status
