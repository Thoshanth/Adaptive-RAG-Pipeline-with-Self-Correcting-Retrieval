FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY data/ ./data/
COPY .env .env

# Create data directory
RUN mkdir -p /app/data

# Support Railway, Render, and other platforms
ENV PORT=8000

EXPOSE $PORT

# Use environment variable for port
CMD uvicorn src.main:app --host 0.0.0.0 --port ${PORT:-8000}
