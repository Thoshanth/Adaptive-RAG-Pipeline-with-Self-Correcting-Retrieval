@echo off
REM Adaptive RAG Pipeline Startup Script for Windows

echo 🚀 Starting Adaptive RAG Pipeline...
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker first.
    exit /b 1
)

REM Start services
echo 📦 Starting Valkey, Prometheus, and Grafana...
docker compose up -d valkey prometheus grafana

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 5 /nobreak >nul

REM Check Valkey
echo 🔍 Checking Valkey...
docker compose ps valkey | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ Valkey failed to start
    exit /b 1
) else (
    echo ✅ Valkey is running
)

REM Check if Python environment exists
if not exist "venv" (
    echo 📦 Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -q -r requirements.txt

echo.
echo ✅ All services are ready!
echo.
echo 📊 Service URLs:
echo   - API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - Prometheus: http://localhost:9090
echo   - Grafana: http://localhost:3000 (admin/admin)
echo.
echo 🎯 Next steps:
echo   1. Ingest sample data: python scripts\ingest_sample_data.py
echo   2. Start API server: uvicorn src.main:app --reload
echo   3. Test queries: python scripts\test_query.py
echo.
