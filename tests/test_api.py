import pytest
import pytest_asyncio
from httpx import AsyncClient
from app.main import app
from app.database import get_database, client as mongo_client
from app.redis_client import redis_client


@pytest_asyncio.fixture
async def test_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture(autouse=True)
async def cleanup():
    """Clean up test data before and after each test."""
    # Clean up before test
    db = get_database()
    if db:
        await db.urls.delete_many({})
    
    yield
    
    # Clean up after test
    if db:
        await db.urls.delete_many({})
    if redis_client:
        await redis_client.flushdb()


@pytest.mark.asyncio
async def test_create_short_url(test_client):
    response = await test_client.post("/shorten", json={
        "url": "https://www.example.com/very/long/url/path"
    })
    assert response.status_code == 201
    data = response.json()
    assert "short_code" in data
    assert "short_url" in data
    assert data["original_url"] == "https://www.example.com/very/long/url/path"


@pytest.mark.asyncio
async def test_create_short_url_with_custom_alias(test_client):
    response = await test_client.post("/shorten", json={
        "url": "https://www.example.com",
        "custom_alias": "myalias"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["short_code"] == "myalias"


@pytest.mark.asyncio
async def test_create_short_url_duplicate_alias(test_client):
    # Create first URL
    await test_client.post("/shorten", json={
        "url": "https://www.example.com",
        "custom_alias": "duplicate"
    })
    
    # Try to create second URL with same alias
    response = await test_client.post("/shorten", json={
        "url": "https://www.example2.com",
        "custom_alias": "duplicate"
    })
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_redirect_to_url(test_client):
    # Create a short URL
    create_response = await test_client.post("/shorten", json={
        "url": "https://www.google.com"
    })
    short_code = create_response.json()["short_code"]
    
    # Test redirect
    response = await test_client.get(f"/{short_code}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "https://www.google.com"


@pytest.mark.asyncio
async def test_redirect_not_found(test_client):
    response = await test_client.get("/nonexistent", follow_redirects=False)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_stats(test_client):
    # Create a short URL
    create_response = await test_client.post("/shorten", json={
        "url": "https://www.github.com"
    })
    short_code = create_response.json()["short_code"]
    
    # Get stats
    response = await test_client.get(f"/stats/{short_code}")
    assert response.status_code == 200
    data = response.json()
    assert data["short_code"] == short_code
    assert data["clicks"] == 0


@pytest.mark.asyncio
async def test_health_check(test_client):
    response = await test_client.get("/health/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "unhealthy"]
    assert "services" in data
