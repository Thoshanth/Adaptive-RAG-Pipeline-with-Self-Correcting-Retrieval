@echo off
REM Adaptive RAG Pipeline Startup Script (No Docker Required)

echo 🚀 Starting Adaptive RAG Pipeline (No Docker Mode)...
echo.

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

REM Install Redis for Windows (optional - will use in-memory fallback if not available)
echo.
echo ⚠️  Note: This will use in-memory storage (data won't persist between restarts)
echo    For persistent storage, install Redis/Valkey or use Docker
echo.

echo ✅ Setup complete!
echo.
echo 🎯 Next steps:
echo   1. Keep this terminal open
echo   2. Run: python scripts\ingest_sample_data.py
echo   3. In a NEW terminal, run: venv\Scripts\activate
echo   4. Then run: uvicorn src.main:app --reload
echo   5. Test: python scripts\test_query.py
echo.
pause
