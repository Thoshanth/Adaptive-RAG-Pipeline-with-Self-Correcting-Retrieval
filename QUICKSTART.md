# Quick Start Guide

Get the Adaptive RAG Pipeline running in 5 minutes!

## Prerequisites

- Python 3.11+
- Docker Desktop (running)
- 2GB free disk space

## Step 1: Start Services (30 seconds)

### Windows:
```bash
scripts\start.bat
```

### Linux/Mac:
```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

This will:
- Start Valkey (vector database)
- Start Prometheus (metrics)
- Start Grafana (dashboards)
- Create Python virtual environment
- Install dependencies

## Step 2: Ingest Sample Data (1 minute)

```bash
# Activate virtual environment (if not already active)
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

python scripts/ingest_sample_data.py
```

This ingests two sample documents about AI and Machine Learning.

## Step 3: Start the API Server (5 seconds)

```bash
uvicorn src.main:app --reload
```

The API will be available at: http://localhost:8000

## Step 4: Test the System (30 seconds)

### Option A: Use the Interactive API Docs

1. Open http://localhost:8000/docs
2. Click on "POST /query"
3. Click "Try it out"
4. Enter a query like: `"What is machine learning?"`
5. Click "Execute"

### Option B: Use cURL

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

### Option C: Run Test Script

```bash
python scripts/test_query.py
```

## Expected Response

```json
{
  "answer": "Machine Learning is a branch of artificial intelligence...",
  "confidence": 0.85,
  "rewrite_count": 0,
  "latency_ms": 1234.56,
  "final_query": "What is machine learning?",
  "sources": [...],
  "hallucination_flags": [],
  "grounded": true
}
```

## What's Happening?

1. **Hybrid Retrieval**: System searches using both:
   - Dense vector search (NVIDIA embeddings)
   - Sparse BM25 keyword search

2. **LLM-as-Judge**: Scores retrieved chunks for relevance

3. **Self-Correction**: If confidence is low, rewrites query and retries

4. **Answer Generation**: Uses NVIDIA nemotron-mini-4b-instruct

5. **Hallucination Guard**: Verifies answer is grounded in sources

## Monitoring

- **API Docs**: http://localhost:8000/docs
- **Metrics**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (login: admin/admin)

## Troubleshooting

### "Docker is not running"
Start Docker Desktop and wait for it to fully initialize.

### "Connection refused" to Valkey
```bash
docker compose restart valkey
```

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### NVIDIA API errors
Check that your API key in `.env` is correct:
```bash
NVIDIA_API_KEY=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
```

## Next Steps

1. **Ingest your own documents**:
   ```bash
   curl -X POST "http://localhost:8000/ingest" \
     -H "Content-Type: application/json" \
     -d '{"file_path": "path/to/your/doc.txt", "source_name": "my_doc"}'
   ```

2. **Adjust confidence threshold** in `.env`:
   ```bash
   CONFIDENCE_THRESHOLD=0.70  # Higher = more rewrites, better quality
   ```

3. **Monitor performance** at http://localhost:8000/metrics

4. **Read the full README.md** for advanced usage

## Support

For issues or questions:
1. Check the logs: `docker compose logs`
2. Review the README.md
3. Check the implementation guide: `implementation (1).md`

---

**You're all set! 🎉**

The system is now ready to answer questions based on your documents using self-correcting retrieval and hallucination guards.
