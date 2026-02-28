from datetime import datetime, timedelta
from typing import Optional
from app.database import get_database
from app.redis_client import get_redis, is_redis_enabled
from app.models import URLCreate, URLDocument, URLResponse, URLStats, generate_short_code, validate_custom_alias
from app.config import get_settings
from app.logger import logger

settings = get_settings()


class URLService:
    def __init__(self):
        self.db = get_database()
        self.redis = get_redis()
        self.collection = self.db.urls
    
    async def create_short_url(self, url_data: URLCreate) -> URLResponse:
        """Create a new short URL."""
        original_url = str(url_data.url)
        
        # Use custom alias if provided
        if url_data.custom_alias:
            if not validate_custom_alias(url_data.custom_alias):
                raise ValueError("Custom alias contains invalid characters")
            short_code = url_data.custom_alias
            # Check if alias already exists
            existing = await self.collection.find_one({"short_code": short_code})
            if existing:
                raise ValueError("Custom alias already exists")
        else:
            # Generate unique short code
            while True:
                short_code = generate_short_code(6)
                existing = await self.collection.find_one({"short_code": short_code})
                if not existing:
                    break
        
        # Calculate expiration
        expires_at = None
        if url_data.expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=url_data.expires_in_days)
        elif settings.default_expiry_days > 0:
            expires_at = datetime.utcnow() + timedelta(days=settings.default_expiry_days)
        
        # Create document
        url_doc = URLDocument(
            short_code=short_code,
            original_url=original_url,
            created_at=datetime.utcnow(),
            expires_at=expires_at
        )
        
        # Save to MongoDB
        await self.collection.insert_one(url_doc.model_dump())
        
        # Cache in Redis (if enabled)
        if is_redis_enabled():
            try:
                await self.redis.setex(
                    f"url:{short_code}",
                    3600,  # 1 hour cache
                    original_url
                )
            except Exception as e:
                logger.warning(f"Failed to cache in Redis: {e}")
        
        logger.info(f"Created short URL: {short_code} -> {original_url}")
        
        return URLResponse(
            short_code=short_code,
            short_url=f"{settings.base_url}/{short_code}",
            original_url=original_url,
            created_at=url_doc.created_at,
            expires_at=expires_at
        )
    
    async def get_original_url(self, short_code: str) -> Optional[str]:
        """Get original URL from short code."""
        # Check cache first (if Redis is enabled)
        if is_redis_enabled():
            try:
                cached_url = await self.redis.get(f"url:{short_code}")
                if cached_url:
                    # Increment clicks asynchronously
                    await self._increment_clicks(short_code)
                    return cached_url
            except Exception as e:
                logger.warning(f"Failed to get from Redis cache: {e}")
        
        # Query database
        url_doc = await self.collection.find_one({"short_code": short_code})
        
        if not url_doc:
            return None
        
        # Check expiration
        if url_doc.get("expires_at") and url_doc["expires_at"] < datetime.utcnow():
            return None
        
        original_url = url_doc["original_url"]
        
        # Cache the result (if Redis is enabled)
        if is_redis_enabled():
            try:
                await self.redis.setex(
                    f"url:{short_code}",
                    3600,
                    original_url
                )
            except Exception as e:
                logger.warning(f"Failed to cache in Redis: {e}")
        
        # Increment clicks
        await self._increment_clicks(short_code)
        
        return original_url
    
    async def _increment_clicks(self, short_code: str):
        """Increment click count for a URL."""
        await self.collection.update_one(
            {"short_code": short_code},
            {
                "$inc": {"clicks": 1},
                "$set": {"last_clicked_at": datetime.utcnow()}
            }
        )
    
    async def get_stats(self, short_code: str) -> Optional[URLStats]:
        """Get URL statistics."""
        url_doc = await self.collection.find_one({"short_code": short_code})
        
        if not url_doc:
            return None
        
        return URLStats(
            short_code=url_doc["short_code"],
            original_url=url_doc["original_url"],
            created_at=url_doc["created_at"],
            expires_at=url_doc.get("expires_at"),
            clicks=url_doc.get("clicks", 0),
            last_clicked_at=url_doc.get("last_clicked_at")
        )
    
    async def delete_url(self, short_code: str) -> bool:
        """Delete a short URL."""
        result = await self.collection.delete_one({"short_code": short_code})
        if is_redis_enabled():
            try:
                await self.redis.delete(f"url:{short_code}")
            except Exception as e:
                logger.warning(f"Failed to delete from Redis: {e}")
        return result.deleted_count > 0
