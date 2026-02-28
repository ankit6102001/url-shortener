# Windows Setup Guide

## Prerequisites

1. **Install Docker Desktop for Windows**
   - Download from: https://www.docker.com/products/docker-desktop
   - Install and start Docker Desktop
   - Ensure WSL 2 is enabled (Docker Desktop will guide you)

2. **Install Git** (if not already installed)
   - Download from: https://git-scm.com/download/win

3. **Install Python 3.11+** (for local development/testing)
   - Download from: https://www.python.org/downloads/

## Step-by-Step Setup

### Step 1: Open Project Directory

Open Command Prompt or PowerShell:
```cmd
cd C:\Users\user\Desktop\Project\UrlShortner
```

### Step 2: Start the Services

```cmd
docker-compose up -d
```

This will:
- Build the API Docker image
- Start MongoDB container
- Start Redis container
- Start the API container

### Step 3: Verify Services are Running

```cmd
docker-compose ps
```

You should see all 3 services with status "Up"

### Step 4: Check Logs

```cmd
docker-compose logs -f api
```

Look for "Connected to MongoDB" and "Connected to Redis" messages

### Step 5: Test the API

Open browser or use curl:
```cmd
curl http://localhost:8000/
```

You should see:
```json
{
  "message": "URL Shortener API",
  "docs": "/docs",
  "health": "/health"
}
```

### Step 6: Access API Documentation

Open browser: http://localhost:8000/docs

## Troubleshooting

### Port Already in Use
If you get "port already allocated" errors:
```cmd
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Docker Not Running
Make sure Docker Desktop is running in the system tray

### Clean Restart
```cmd
docker-compose down -v
docker-compose up -d
```

## API Endpoints

1. **Create Short URL**
   - POST http://localhost:8000/shorten
   - Body: `{"url": "https://example.com"}`

2. **Redirect**
   - GET http://localhost:8000/{short_code}

3. **Get Stats**
   - GET http://localhost:8000/stats/{short_code}

4. **Health Check**
   - GET http://localhost:8000/health/health

## Stop Services

```cmd
docker-compose down
```

To remove all data (including database):
```cmd
docker-compose down -v
```
