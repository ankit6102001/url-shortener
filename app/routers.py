from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import RedirectResponse
from app.models import URLCreate, URLResponse, URLStats
from app.services import URLService
from app.logger import logger

router = APIRouter()


def get_url_service():
    return URLService()


@router.post("/shorten", response_model=URLResponse, status_code=201)
async def create_short_url(
    url_data: URLCreate,
    url_service: URLService = Depends(get_url_service)
):
    """Create a new shortened URL."""
    try:
        result = await url_service.create_short_url(url_data)
        return result
    except ValueError as e:
        logger.warning(f"Failed to create short URL: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating short URL: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{short_code}")
async def redirect_to_url(
    short_code: str,
    url_service: URLService = Depends(get_url_service)
):
    """Redirect to the original URL."""
    original_url = await url_service.get_original_url(short_code)
    
    if not original_url:
        logger.warning(f"Short code not found: {short_code}")
        raise HTTPException(status_code=404, detail="Short URL not found or expired")
    
    return RedirectResponse(url=original_url)


@router.get("/stats/{short_code}", response_model=URLStats)
async def get_url_stats(
    short_code: str,
    url_service: URLService = Depends(get_url_service)
):
    """Get statistics for a shortened URL."""
    stats = await url_service.get_stats(short_code)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return stats
