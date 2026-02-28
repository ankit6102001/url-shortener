import redis.asyncio as redis
from app.config import get_settings
from app.logger import logger

settings = get_settings()
redis_client: redis.Redis = None
redis_enabled = False


async def connect_redis():
    global redis_client, redis_enabled
    if not settings.redis_url:
        logger.info("Redis is disabled (no REDIS_URL configured)")
        redis_enabled = False
        return
    
    try:
        redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        await redis_client.ping()
        redis_enabled = True
        logger.info("Connected to Redis")
    except Exception as e:
        logger.warning(f"Failed to connect to Redis: {e}")
        logger.warning("Continuing without Redis (caching disabled)")
        redis_enabled = False


async def close_redis():
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Disconnected from Redis")


def get_redis() -> redis.Redis:
    return redis_client


def is_redis_enabled() -> bool:
    return redis_enabled
