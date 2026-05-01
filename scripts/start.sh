#!/bin/bash

# Adaptive RAG Pipeline Startup Script

echo "🚀 Starting Adaptive RAG Pipeline..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start services
echo "📦 Starting Valkey, Prometheus, and Grafana..."
docker compose up -d valkey prometheus grafana

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 5

# Check Valkey
echo "🔍 Checking Valkey..."
if docker compose ps valkey | grep -q "Up"; then
    echo "✅ Valkey is running"
else
    echo "❌ Valkey failed to start"
    exit 1
fi

# Check if Python environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "✅ All services are ready!"
echo ""
echo "📊 Service URLs:"
echo "  - API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Prometheus: http://localhost:9090"
echo "  - Grafana: http://localhost:3000 (admin/admin)"
echo ""
echo "🎯 Next steps:"
echo "  1. Ingest sample data: python scripts/ingest_sample_data.py"
echo "  2. Start API server: uvicorn src.main:app --reload"
echo "  3. Test queries: python scripts/test_query.py"
echo ""
