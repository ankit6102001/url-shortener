import string
import random
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, HttpUrl, Field, field_validator


class URLBase(BaseModel):
    url: HttpUrl
    custom_alias: Optional[str] = Field(None, min_length=4, max_length=16)
    expires_in_days: Optional[int] = Field(None, ge=1, le=365)


class URLCreate(URLBase):
    pass


class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class URLStats(BaseModel):
    short_code: str
    original_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    clicks: int
    last_clicked_at: Optional[datetime] = None


class URLDocument(BaseModel):
    short_code: str
    original_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    clicks: int = 0
    last_clicked_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


def generate_short_code(length: int = 6) -> str:
    """Generate a random short code."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


def validate_custom_alias(alias: str) -> bool:
    """Validate custom alias format."""
    allowed_chars = set(string.ascii_letters + string.digits + '-_')
    return all(c in allowed_chars for c in alias)
