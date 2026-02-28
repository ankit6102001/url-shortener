# 🔗 URL Shortener API

A production-ready URL Shortener API built with FastAPI, MongoDB, and Redis, containerized with Docker.

![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-blue)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-green)
![Redis](https://img.shields.io/badge/Redis-7.0-red)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## 🚀 Features

- **Fast API** - High-performance async Python web framework
- **MongoDB** - Flexible NoSQL database for persistent storage
- **Redis** - In-memory caching for blazing fast redirects
- **Custom Aliases** - Create memorable short URLs
- **Expiration** - Set expiration dates for temporary links
- **Statistics** - Track click counts and last accessed time
- **QR Code** - Generate QR codes for shortened URLs
- **Docker Ready** - One-command deployment with Docker Compose
- **Multiple UIs** - HTML, Streamlit, or API-first approach

## 📁 Project Structure

```
UrlShortner/
├── app/                    # FastAPI application
│   ├── main.py            # Application entry point
│   ├── config.py          # Configuration management
│   ├── database.py        # MongoDB connection
│   ├── redis_client.py    # Redis connection
│   ├── models.py          # Pydantic data models
│   ├── services.py        # Business logic
│   ├── routers.py         # API endpoints
│   ├── health.py          # Health check
│   └── logger.py          # Logging configuration
├── ui/                    # User interfaces
│   ├── index.html        # HTML/JavaScript UI
│   ├── streamlit_app.py  # Streamlit UI
│   ├── test.html         # Debug UI
│   └── requirements.txt  # UI dependencies
├── tests/                 # Test suite
├── docker-compose.yml    # Docker orchestration
├── Dockerfile            # API container image
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md            # This file
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI + Python 3.11 |
| Database | MongoDB 7.0 |
| Cache | Redis 7 |
| Container | Docker + Docker Compose |
| Testing | Pytest |
| UIs | HTML/JS, Streamlit |

## 🚦 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/shorten` | Create a short URL |
| GET | `/{short_code}` | Redirect to original URL |
| GET | `/stats/{short_code}` | Get URL statistics |
| GET | `/health/health` | Health check |

## 📝 API Examples

### Create Short URL
```bash
# Simple URL
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com"}'

# With custom alias
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com", "custom_alias": "gh"}'

# With expiration
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "expires_in_days": 7}'
```

### Get Statistics
```bash
curl http://localhost:8000/stats/abc123
```

### Redirect
```bash
# Just visit in browser
http://localhost:8000/abc123
```

## 🐳 Quick Start (Docker)

### Prerequisites
- Docker Desktop
- MongoDB (local or Atlas)
- Redis (optional, for caching)

### Start Services

```bash
# Clone the repository
git clone <repo-url>
cd UrlShortner

# Configure environment
cp .env.example .env
# Edit .env with your MongoDB URL (use host.docker.internal on Windows)

# Start with Docker
docker-compose up -d

# API will be available at
http://localhost:8000

# API Documentation
http://localhost:8000/docs
```

## 💻 Local Development

### Without Docker
```bash
# Install dependencies
pip install -r requirements.txt

# Install MongoDB locally or use cloud
# Install Redis locally or skip (will work without)

# Set environment variables
cp .env.example .env
# Edit .env with your MongoDB URL

# Run the API
uvicorn app.main:app --reload

# For Streamlit UI
pip install -r ui/requirements.txt
streamlit run ui/streamlit_app.py
```

## 🎨 User Interfaces

### Option 1: HTML UI
Open `ui/index.html` in browser

### Option 2: Streamlit UI
```bash
streamlit run ui/streamlit_app.py
```

### Option 3: Postman
Import `postman_collection.json` for ready-to-use requests

## 📊 Response Examples

### Create URL Response
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.google.com",
  "created_at": "2026-02-15T12:00:00",
  "expires_at": "2027-02-15T12:00:00"
}
```

### Statistics Response
```json
{
  "short_code": "abc123",
  "original_url": "https://www.google.com",
  "created_at": "2026-02-15T12:00:00",
  "expires_at": null,
  "clicks": 42,
  "last_clicked_at": "2026-02-15T15:30:00"
}
```

## 🔧 Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGODB_URL` | MongoDB connection string | mongodb://localhost:27017/urlshortener |
| `REDIS_URL` | Redis connection string | redis://localhost:6379/0 |
| `BASE_URL` | Base URL for shortened links | http://localhost:8000 |
| `LOG_LEVEL` | Logging level | INFO |
| `DEFAULT_EXPIRY_DAYS` | Default URL expiration | 365 |

## ✅ Production Readiness

This project includes production-ready features:

- ✅ **Async/Await** - Non-blocking I/O for high performance
- ✅ **Error Handling** - Comprehensive exception handling
- ✅ **Input Validation** - Pydantic models with validation
- ✅ **Logging** - Structured logging with configurable levels
- ✅ **Health Checks** - MongoDB and Redis connectivity checks
- ✅ **Caching** - Redis for fast URL lookups
- ✅ **Docker** - Containerized for easy deployment
- ✅ **CORS** - Cross-origin resource sharing enabled
- ✅ **Environment Variables** - Configuration via .env
- ✅ **Type Hints** - Full Python type annotations

## 📄 License

MIT License - feel free to use this project for learning or commercial purposes.

---

**⭐ If you found this helpful, please star the repository!**
