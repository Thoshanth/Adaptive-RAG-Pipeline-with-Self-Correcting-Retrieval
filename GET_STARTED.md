# 🚀 Get Started in 5 Minutes

Welcome to the **Adaptive RAG Pipeline**! This guide will get you up and running quickly.

## What You're Building

A production-grade RAG system that:
- ✅ Retrieves information using hybrid search (vector + keyword)
- ✅ Self-corrects by rewriting queries when confidence is low
- ✅ Guards against hallucinations in generated answers
- ✅ Powered by NVIDIA AI models

## Prerequisites Check

Before starting, ensure you have:
- [ ] Python 3.11 or higher installed
- [ ] Docker Desktop installed and running
- [ ] 2GB free disk space
- [ ] Internet connection (for NVIDIA API)

## Step-by-Step Setup

### Step 1: Verify Docker (30 seconds)

```bash
# Check Docker is running
docker --version
docker compose version

# If not installed, download from: https://www.docker.com/products/docker-desktop
```

### Step 2: Start Services (1 minute)

**Windows:**
```bash
scripts\start.bat
```

**Linux/Mac:**
```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

This script will:
1. Start Valkey database (for vector storage)
2. Start Prometheus (for metrics)
3. Start Grafana (for dashboards)
4. Create Python virtual environment
5. Install all dependencies

**Expected output:**
```
✅ All services are ready!

📊 Service URLs:
  - API: http://localhost:8000
  - API Docs: http://localhost:8000/docs
  - Prometheus: http://localhost:9090
  - Grafana: http://localhost:3000 (admin/admin)
```

### Step 3: Activate Virtual Environment (5 seconds)

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 4: Ingest Sample Data (1 minute)

```bash
python scripts/ingest_sample_data.py
```

This will:
1. Load two sample documents (AI and ML topics)
2. Split them into chunks
3. Generate embeddings using NVIDIA API
4. Store in Valkey database
5. Build BM25 keyword index

**Expected output:**
```
📄 Ingesting: data/sample_ai.txt
✓ Loaded 4523 characters
✓ Created 12 chunks
✓ Stored 12 chunks with embeddings

📄 Ingesting: data/sample_ml.txt
✓ Loaded 8934 characters
✓ Created 23 chunks
✓ Stored 23 chunks with embeddings

🔨 Rebuilding BM25 index...
✓ BM25 index rebuilt

✅ Ingestion complete! Total chunks: 35
```

### Step 5: Start the API Server (5 seconds)

```bash
uvicorn src.main:app --reload
```

**Expected output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Keep this terminal open. The server is now running!

### Step 6: Test Your First Query (30 seconds)

Open a **new terminal** and run:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

**Expected response:**
```json
{
  "answer": "Machine Learning is a branch of artificial intelligence that focuses on building systems that can learn from and make decisions based on data...",
  "confidence": 0.85,
  "rewrite_count": 0,
  "latency_ms": 1234.56,
  "final_query": "What is machine learning?",
  "sources": [...],
  "hallucination_flags": [],
  "grounded": true
}
```

## 🎉 Success! You're Running!

Your RAG system is now operational. Here's what just happened:

1. **Hybrid Retrieval**: System searched using both vector similarity and keyword matching
2. **LLM-as-Judge**: Scored retrieved chunks for relevance (confidence: 0.85)
3. **No Rewrite Needed**: Confidence was high enough (> 0.65 threshold)
4. **Answer Generated**: Using NVIDIA nemotron-mini-4b-instruct
5. **Hallucination Check**: Verified answer is grounded in sources ✓

## Next Steps

### Option 1: Use the Interactive API Docs

1. Open http://localhost:8000/docs in your browser
2. Click on "POST /query"
3. Click "Try it out"
4. Enter your question
5. Click "Execute"

### Option 2: Run More Test Queries

```bash
python scripts/test_query.py
```

This will run 5 different queries and show detailed results.

### Option 3: Ingest Your Own Documents

```bash
# Create your document
echo "Your content here..." > data/my_document.txt

# Ingest it
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "data/my_document.txt",
    "source_name": "my_doc"
  }'
```

### Option 4: Monitor Performance

- **API Docs**: http://localhost:8000/docs
- **Metrics**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (login: admin/admin)

## Understanding the Response

Let's break down what you get back:

```json
{
  "answer": "...",              // The generated answer
  "confidence": 0.85,           // How confident the system is (0-1)
  "rewrite_count": 0,           // How many times query was rewritten
  "latency_ms": 1234.56,        // How long it took (milliseconds)
  "final_query": "...",         // The query used (may be rewritten)
  "sources": [...],             // Source chunks used
  "hallucination_flags": [],    // Any unsupported claims
  "grounded": true              // Is answer fully grounded in sources?
}
```

### Key Metrics to Watch

- **Confidence > 0.7**: Good retrieval quality
- **Rewrite count = 0**: Query was clear enough
- **Latency < 2000ms**: Fast response
- **Grounded = true**: No hallucinations detected

## Common Scenarios

### Scenario 1: High Confidence, No Rewrites

```bash
Query: "What is artificial intelligence?"
→ Confidence: 0.92
→ Rewrites: 0
→ Grounded: true
```

**Meaning:** Perfect! Query was clear, retrieval was excellent, answer is trustworthy.

### Scenario 2: Low Confidence, Query Rewritten

```bash
Query: "How does it work?"
→ Confidence (attempt 1): 0.45
→ Rewritten to: "How does machine learning work?"
→ Confidence (attempt 2): 0.78
→ Rewrites: 1
→ Grounded: true
```

**Meaning:** Original query was ambiguous. System rewrote it and got better results.

### Scenario 3: Hallucination Detected

```bash
Query: "When was AI invented?"
→ Confidence: 0.65
→ Answer: "AI was invented in 1956..."
→ Hallucination flags: []
→ Grounded: true
```

**Meaning:** Answer is supported by sources (Dartmouth workshop mentioned in docs).

## Troubleshooting

### Problem: "Docker is not running"

**Solution:**
1. Start Docker Desktop
2. Wait for it to fully initialize (whale icon in system tray)
3. Run the start script again

### Problem: "Connection refused" to Valkey

**Solution:**
```bash
docker compose restart valkey
# Wait 5 seconds
docker compose ps valkey  # Should show "Up"
```

### Problem: "Module not found" errors

**Solution:**
```bash
# Make sure virtual environment is activated
pip install -r requirements.txt
```

### Problem: NVIDIA API errors

**Solution:**
1. Check your API key in `.env` file
2. Verify it matches: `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`
3. Check internet connection

### Problem: Slow responses

**Possible causes:**
- First query is always slower (model loading)
- NVIDIA API rate limits
- Large documents

**Solutions:**
- Wait a few seconds and try again
- Reduce `TOP_K_RETRIEVAL` in `.env`
- Use smaller documents

## Configuration Tips

Edit `.env` to customize behavior:

```bash
# Make system more strict (fewer rewrites, higher quality)
CONFIDENCE_THRESHOLD=0.75

# Make system more lenient (more rewrites, faster)
CONFIDENCE_THRESHOLD=0.55

# Retrieve more chunks (slower but more context)
TOP_K_RETRIEVAL=15
TOP_K_FINAL=7

# Smaller chunks (faster but less context)
CHUNK_SIZE=256
CHUNK_OVERLAP=32
```

## What to Read Next

1. **QUICKSTART.md** - More detailed quick start guide
2. **README.md** - Full documentation
3. **ARCHITECTURE.md** - System architecture details
4. **TESTING.md** - Testing guide
5. **PROJECT_SUMMARY.md** - Complete project overview

## Getting Help

### Check Logs

```bash
# API logs
docker compose logs -f api

# Valkey logs
docker compose logs valkey

# All logs
docker compose logs
```

### Verify Services

```bash
# Check all services are running
docker compose ps

# Should show:
# valkey      Up
# prometheus  Up
# grafana     Up
```

### Test Health

```bash
curl http://localhost:8000/health

# Should return:
# {"status":"ok","timestamp":...,"service":"adaptive-rag-pipeline"}
```

## Quick Reference

### Start Everything
```bash
scripts/start.sh  # or start.bat on Windows
source venv/bin/activate
uvicorn src.main:app --reload
```

### Stop Everything
```bash
docker compose down
# Press Ctrl+C in API server terminal
```

### Restart Services
```bash
docker compose restart
```

### View Metrics
```bash
curl http://localhost:8000/metrics
```

### Ingest Document
```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "path/to/doc.txt", "source_name": "my_doc"}'
```

### Query System
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Your question here"}'
```

---

## 🎊 Congratulations!

You now have a production-grade RAG system running with:
- ✅ Hybrid retrieval (vector + keyword)
- ✅ Self-correcting query rewriting
- ✅ Hallucination detection
- ✅ Full observability

**Start asking questions and see the magic happen!** 🚀

---

**Need more help?** Check the other documentation files or review the logs.
