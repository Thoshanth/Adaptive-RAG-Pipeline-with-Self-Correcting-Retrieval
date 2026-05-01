# 🚀 Free 24/7 Deployment Guide

Deploy your Adaptive RAG Pipeline for **FREE** with 24/7 uptime using these platforms.

---

## 🎯 Best Free Options

| Platform | Free Tier | Best For | Difficulty |
|----------|-----------|----------|------------|
| **Railway** | 500 hrs/month | Full Docker support | ⭐ Easy |
| **Render** | 750 hrs/month | Simple deployment | ⭐ Easy |
| **Fly.io** | 3 VMs free | Global edge deployment | ⭐⭐ Medium |
| **Hugging Face Spaces** | Unlimited | ML/AI projects | ⭐ Easy |
| **Google Cloud Run** | 2M requests/month | Serverless | ⭐⭐ Medium |

---

## 🏆 Recommended: Railway (Easiest)

Railway offers the best free tier for this project with full Docker support.

### Step 1: Prepare Your Project

1. **Create a `railway.json` file:**

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn src.main:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

2. **Update `Dockerfile` for Railway:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY src/ ./src/
COPY .env .env

# Create data directory
RUN mkdir -p /app/data

# Railway provides PORT env variable
ENV PORT=8000

EXPOSE $PORT

CMD uvicorn src.main:app --host 0.0.0.0 --port $PORT
```

3. **Update `src/main.py` to use Railway's PORT:**

```python
import os

# At the bottom of main.py
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level=settings.log_level.lower()
    )
```

### Step 2: Deploy to Railway

1. **Sign up**: Go to https://railway.app and sign up with GitHub

2. **Create New Project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Connect your repository

3. **Add Environment Variables**:
   - Go to your project → Variables
   - Add these variables:
   ```
   NVIDIA_API_KEY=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
   NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
   NVIDIA_LLM_MODEL=nvidia/nemotron-mini-4b-instruct
   NVIDIA_EMBEDDING_MODEL=nvidia/llama-nemotron-embed-1b-v2
   VALKEY_HOST=localhost
   VALKEY_PORT=6379
   VALKEY_DB=1
   VALKEY_PASSWORD=
   CONFIDENCE_THRESHOLD=0.40
   MAX_REWRITE_ATTEMPTS=1
   CHUNK_SIZE=512
   CHUNK_OVERLAP=64
   TOP_K_RETRIEVAL=8
   TOP_K_FINAL=3
   API_HOST=0.0.0.0
   API_PORT=8000
   LOG_LEVEL=INFO
   ```

4. **Add Redis/Valkey** (Optional but recommended):
   - Click "New" → "Database" → "Add Redis"
   - Copy the connection URL
   - Update `VALKEY_HOST` and `VALKEY_PORT` from the URL

5. **Deploy**:
   - Railway will automatically build and deploy
   - Wait 2-3 minutes for deployment
   - Your app will be live at: `https://your-app.railway.app`

6. **Ingest Data**:
   ```bash
   curl -X POST "https://your-app.railway.app/ingest" \
     -H "Content-Type: application/json" \
     -d '{"file_path": "data/sample_ai.txt", "source_name": "ai_overview"}'
   ```

### Free Tier Limits
- ✅ 500 hours/month (enough for 24/7 with sleep mode)
- ✅ 512MB RAM
- ✅ 1GB storage
- ✅ Custom domain support

---

## 🎨 Option 2: Render

Render offers 750 free hours/month with automatic HTTPS.

### Step 1: Create `render.yaml`

```yaml
services:
  - type: web
    name: adaptive-rag
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn src.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: NVIDIA_API_KEY
        value: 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
      - key: NVIDIA_BASE_URL
        value: https://integrate.api.nvidia.com/v1
      - key: NVIDIA_LLM_MODEL
        value: nvidia/nemotron-mini-4b-instruct
      - key: NVIDIA_EMBEDDING_MODEL
        value: nvidia/llama-nemotron-embed-1b-v2
      - key: CONFIDENCE_THRESHOLD
        value: 0.40
      - key: MAX_REWRITE_ATTEMPTS
        value: 1
      - key: TOP_K_RETRIEVAL
        value: 8
      - key: TOP_K_FINAL
        value: 3
```

### Step 2: Deploy

1. Go to https://render.com
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your repository
5. Render will auto-detect `render.yaml`
6. Click "Create Web Service"
7. Wait 3-5 minutes for deployment

### Free Tier Limits
- ✅ 750 hours/month
- ✅ 512MB RAM
- ✅ Automatic HTTPS
- ⚠️ Spins down after 15 min inactivity (cold starts)

---

## ✈️ Option 3: Fly.io

Best for global edge deployment with 3 free VMs.

### Step 1: Install Fly CLI

```bash
# Windows (PowerShell)
iwr https://fly.io/install.ps1 -useb | iex

# Mac/Linux
curl -L https://fly.io/install.sh | sh
```

### Step 2: Create `fly.toml`

```toml
app = "adaptive-rag"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8080"
  NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
  NVIDIA_LLM_MODEL = "nvidia/nemotron-mini-4b-instruct"
  NVIDIA_EMBEDDING_MODEL = "nvidia/llama-nemotron-embed-1b-v2"
  CONFIDENCE_THRESHOLD = "0.40"
  MAX_REWRITE_ATTEMPTS = "1"
  TOP_K_RETRIEVAL = "8"
  TOP_K_FINAL = "3"

[[services]]
  internal_port = 8080
  protocol = "tcp"

  [[services.ports]]
    port = 80
    handlers = ["http"]

  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]

[http_service]
  internal_port = 8080
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
```

### Step 3: Deploy

```bash
# Login
fly auth login

# Launch app
fly launch

# Set secrets
fly secrets set NVIDIA_API_KEY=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

# Deploy
fly deploy

# Check status
fly status
```

### Free Tier Limits
- ✅ 3 shared-cpu VMs
- ✅ 256MB RAM per VM
- ✅ 3GB storage
- ✅ Global edge network

---

## 🤗 Option 4: Hugging Face Spaces

Perfect for ML/AI projects with unlimited free hosting.

### Step 1: Create Space

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose "Docker" as SDK
4. Name it "adaptive-rag"

### Step 2: Create `Dockerfile` for HF

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY data/ ./data/

ENV PORT=7860

EXPOSE 7860

CMD uvicorn src.main:app --host 0.0.0.0 --port 7860
```

### Step 3: Push to Space

```bash
git clone https://huggingface.co/spaces/YOUR_USERNAME/adaptive-rag
cd adaptive-rag

# Copy your files
cp -r src data requirements.txt Dockerfile .

# Add secrets in Space settings
# NVIDIA_API_KEY=your-key

git add .
git commit -m "Initial deployment"
git push
```

### Free Tier Limits
- ✅ Unlimited hosting
- ✅ 16GB RAM
- ✅ 2 CPU cores
- ⚠️ Public by default (can make private)

---

## ☁️ Option 5: Google Cloud Run

Serverless with generous free tier.

### Step 1: Install gcloud CLI

```bash
# Download from: https://cloud.google.com/sdk/docs/install
```

### Step 2: Deploy

```bash
# Login
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Build and deploy
gcloud run deploy adaptive-rag \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars NVIDIA_API_KEY=your-key

# Get URL
gcloud run services describe adaptive-rag --region us-central1
```

### Free Tier Limits
- ✅ 2M requests/month
- ✅ 360,000 GB-seconds
- ✅ 180,000 vCPU-seconds
- ✅ Automatic scaling

---

## 🔒 Security Best Practices

### 1. Environment Variables
Never commit `.env` file. Use platform secrets:

```bash
# Railway
railway variables set NVIDIA_API_KEY=your-key

# Render
# Set in dashboard under "Environment"

# Fly.io
fly secrets set NVIDIA_API_KEY=your-key
```

### 2. API Rate Limiting

Add to `src/main.py`:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/query")
@limiter.limit("10/minute")
async def query_endpoint(request: Request, req: QueryRequest):
    # ... existing code
```

### 3. CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domains
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

---

## 📊 Monitoring Free Deployments

### 1. Health Checks

All platforms support health checks:

```python
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "timestamp": time.time(),
        "service": "adaptive-rag"
    }
```

### 2. Uptime Monitoring

Use free services:
- **UptimeRobot**: https://uptimerobot.com (50 monitors free)
- **Better Uptime**: https://betteruptime.com (10 monitors free)
- **Pingdom**: https://pingdom.com (1 monitor free)

### 3. Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

## 🎯 Recommended Setup

**For 24/7 Free Hosting:**

1. **Railway** (Primary) - Best overall experience
2. **Render** (Backup) - If Railway quota exceeded
3. **UptimeRobot** - Keep app awake (ping every 5 min)

**Total Cost: $0/month** 💰

---

## 🚀 Post-Deployment Steps

### 1. Ingest Your Data

```bash
curl -X POST "https://your-app.railway.app/ingest" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "data/sample_ai.txt", "source_name": "ai_overview"}'
```

### 2. Test the API

```bash
curl -X POST "https://your-app.railway.app/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

### 3. Monitor Performance

- Check logs in platform dashboard
- Monitor response times
- Track error rates

### 4. Set Up Alerts

Configure alerts for:
- High error rates
- Slow response times
- Service downtime

---

## 🎓 Tips for Free Tier

1. **Use In-Memory Storage**: Valkey/Redis costs extra on most platforms
2. **Optimize Images**: Use slim Docker images
3. **Enable Caching**: Cache embeddings and responses
4. **Monitor Usage**: Stay within free tier limits
5. **Auto-Sleep**: Let apps sleep when inactive (Railway, Render)

---

## 📞 Support

- **Railway**: https://railway.app/help
- **Render**: https://render.com/docs
- **Fly.io**: https://fly.io/docs
- **Hugging Face**: https://huggingface.co/docs

---

<div align="center">

**Your RAG system is now live 24/7 for FREE! 🎉**

[Back to README](README.md) • [Report Issues](../../issues)

</div>
