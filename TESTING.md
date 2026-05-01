# Testing Guide

Comprehensive testing guide for the Adaptive RAG Pipeline.

## Quick Test (2 minutes)

### 1. Start Everything
```bash
# Windows
scripts\start.bat

# Linux/Mac
./scripts/start.sh
```

### 2. Ingest Sample Data
```bash
python scripts/ingest_sample_data.py
```

### 3. Run Test Queries
```bash
python scripts/test_query.py
```

## Manual Testing

### Test 1: Basic Query

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is artificial intelligence?"}'
```

**Expected:**
- Confidence > 0.7
- Rewrite count = 0
- Grounded = true
- Answer mentions AI definition

### Test 2: Ambiguous Query (Should Trigger Rewrite)

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "How does it work?"}'
```

**Expected:**
- Confidence may be lower initially
- Rewrite count > 0
- System attempts to clarify query

### Test 3: Out-of-Domain Query

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the capital of France?"}'
```

**Expected:**
- Low confidence
- Answer indicates insufficient context
- May trigger rewrites

### Test 4: Document Ingestion

```bash
# Create test document
echo "Python is a high-level programming language." > data/test.txt

# Ingest
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "data/test.txt",
    "source_name": "test_doc"
  }'
```

**Expected:**
- Status 200
- ingested_chunks > 0
- message confirms success

### Test 5: Health Check

```bash
curl http://localhost:8000/health
```

**Expected:**
```json
{
  "status": "ok",
  "timestamp": 1234567890.123,
  "service": "adaptive-rag-pipeline"
}
```

### Test 6: Metrics

```bash
curl http://localhost:8000/metrics
```

**Expected:**
- Prometheus format metrics
- Contains: rag_queries_total, rag_query_latency_ms, etc.

## Component Testing

### Test Dense Retrieval

```python
from src.retrieval.dense import DenseRetriever

retriever = DenseRetriever()
results = retriever.retrieve("machine learning", top_k=5)

assert len(results) <= 5
assert all(isinstance(r, tuple) for r in results)
assert all(0 <= score <= 1 for _, score in results)
```

### Test Sparse Retrieval

```python
from src.retrieval.sparse import SparseRetriever

retriever = SparseRetriever()
results = retriever.retrieve("artificial intelligence", top_k=5)

assert len(results) <= 5
assert all(isinstance(r, tuple) for r in results)
```

### Test RRF Fusion

```python
from src.retrieval.fusion import reciprocal_rank_fusion

dense_results = [({"text": "chunk1"}, 0.9), ({"text": "chunk2"}, 0.8)]
sparse_results = [({"text": "chunk2"}, 5.0), ({"text": "chunk3"}, 4.0)]

fused = reciprocal_rank_fusion(dense_results, sparse_results, top_k=3)

assert len(fused) <= 3
assert all("rrf_score" in chunk for chunk in fused)
```

### Test Chunking

```python
from src.ingestion.chunker import HybridChunker

chunker = HybridChunker(chunk_size=100, chunk_overlap=20)
text = "This is a test. " * 50
chunks = chunker.chunk(text, metadata={"source": "test"})

assert len(chunks) > 0
assert all(len(c.text) <= 120 for c in chunks)  # Some overlap allowed
```

## Integration Testing

### Test Full Pipeline

```python
import asyncio
from src.pipeline.rag import AdaptiveRAGPipeline

async def test_pipeline():
    pipeline = AdaptiveRAGPipeline()
    result = await pipeline.query("What is machine learning?")
    
    assert result.answer
    assert 0 <= result.confidence <= 1
    assert result.rewrite_count >= 0
    assert result.latency_ms > 0
    assert isinstance(result.sources, list)
    assert isinstance(result.hallucination_flags, list)

asyncio.run(test_pipeline())
```

## Performance Testing

### Test Query Latency

```bash
# Run 10 queries and measure average latency
for i in {1..10}; do
  curl -X POST "http://localhost:8000/query" \
    -H "Content-Type: application/json" \
    -d '{"query": "What is AI?"}' \
    -w "\nTime: %{time_total}s\n"
done
```

**Target:** < 2 seconds per query (p95)

### Test Concurrent Queries

```python
import asyncio
import httpx

async def test_concurrent():
    async with httpx.AsyncClient() as client:
        tasks = [
            client.post(
                "http://localhost:8000/query",
                json={"query": f"Query {i}"}
            )
            for i in range(10)
        ]
        responses = await asyncio.gather(*tasks)
        
        assert all(r.status_code == 200 for r in responses)

asyncio.run(test_concurrent())
```

## Monitoring Tests

### Test Prometheus Metrics

```bash
# Check if metrics are being recorded
curl -s http://localhost:8000/metrics | grep rag_queries_total

# Should show: rag_queries_total{} N
```

### Test Grafana Connection

1. Open http://localhost:3000
2. Login: admin/admin
3. Add Prometheus data source: http://prometheus:9090
4. Test connection → Should succeed

## Error Handling Tests

### Test Empty Query

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": ""}'
```

**Expected:** Status 400, error message

### Test Invalid File Path

```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "nonexistent.txt",
    "source_name": "test"
  }'
```

**Expected:** Status 404, file not found error

### Test Valkey Connection Failure

```bash
# Stop Valkey
docker compose stop valkey

# Try query
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'

# Restart Valkey
docker compose start valkey
```

**Expected:** Connection error or empty results

## Quality Tests

### Test Hallucination Detection

Create a query that might cause hallucination:

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the exact date AI was invented?"}'
```

**Expected:**
- System should indicate uncertainty
- May flag hallucinations if it tries to give specific date
- Should cite sources or say "not enough information"

### Test Query Rewriting

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "ML stuff"}'
```

**Expected:**
- rewrite_count > 0
- final_query is more specific than original
- Confidence improves after rewrite

### Test Source Grounding

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the types of machine learning?"}'
```

**Expected:**
- Answer mentions: supervised, unsupervised, reinforcement
- Sources array contains relevant chunks
- grounded = true
- hallucination_flags = []

## Automated Test Suite

Create `tests/test_pipeline.py`:

```python
import pytest
import asyncio
from src.pipeline.rag import AdaptiveRAGPipeline

@pytest.fixture
def pipeline():
    return AdaptiveRAGPipeline()

@pytest.mark.asyncio
async def test_basic_query(pipeline):
    result = await pipeline.query("What is AI?")
    assert result.answer
    assert result.confidence >= 0

@pytest.mark.asyncio
async def test_query_rewriting(pipeline):
    result = await pipeline.query("How does it work?")
    # May trigger rewrite due to ambiguity
    assert result.rewrite_count >= 0

@pytest.mark.asyncio
async def test_hallucination_guard(pipeline):
    result = await pipeline.query("What is machine learning?")
    assert isinstance(result.hallucination_flags, list)
```

Run tests:
```bash
pytest tests/ -v
```

## Troubleshooting Tests

### Check Service Health

```bash
# Check all services
docker compose ps

# Check API logs
docker compose logs api

# Check Valkey logs
docker compose logs valkey
```

### Verify Data Ingestion

```python
from src.ingestion.embedder import Embedder

embedder = Embedder()
chunks = embedder.get_all_chunks()
print(f"Total chunks: {len(chunks)}")
```

### Test NVIDIA API Connection

```python
from openai import OpenAI
from src.config import settings

client = OpenAI(
    api_key=settings.nvidia_api_key,
    base_url=settings.nvidia_base_url
)

response = client.embeddings.create(
    input="test",
    model=settings.nvidia_embedding_model
)

print(f"Embedding dimension: {len(response.data[0].embedding)}")
```

## Success Criteria

✅ All API endpoints return 200 for valid requests  
✅ Query latency < 2s (p95)  
✅ Retrieval confidence > 0.7 on average  
✅ Rewrite rate < 20%  
✅ Hallucination rate < 5%  
✅ All services start successfully  
✅ Metrics are recorded correctly  
✅ Documents ingest without errors  

## Continuous Testing

### Daily Health Check

```bash
#!/bin/bash
# daily_check.sh

echo "Running daily health check..."

# Test health endpoint
curl -f http://localhost:8000/health || exit 1

# Test query
curl -f -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}' || exit 1

# Check metrics
curl -f http://localhost:8000/metrics | grep rag_queries_total || exit 1

echo "✅ All checks passed!"
```

### Performance Monitoring

```bash
# Check average query latency
curl -s http://localhost:8000/metrics | \
  grep rag_query_latency_ms_sum | \
  awk '{print $2}'
```

---

## Need Help?

1. Check logs: `docker compose logs -f`
2. Verify services: `docker compose ps`
3. Test connectivity: `curl http://localhost:8000/health`
4. Review configuration: `cat .env`
5. Check documentation: `README.md`, `QUICKSTART.md`

**Happy Testing! 🧪**
