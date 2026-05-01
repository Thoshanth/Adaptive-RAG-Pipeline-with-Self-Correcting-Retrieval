# Performance Tuning Guide

## Optimizations Applied

### 1. **Fast Heuristic Scoring** (Biggest Impact)
- **Before**: LLM-as-judge scored each chunk (5 chunks × 1s = 5s)
- **After**: Heuristic scoring using RRF scores (instant)
- **Savings**: ~5 seconds per query

### 2. **Simplified Hallucination Guard**
- **Before**: LLM call to verify every answer (~1-2s)
- **After**: Quick heuristic check (instant)
- **Savings**: ~1-2 seconds per query

### 3. **Reduced Token Generation**
- **Before**: max_tokens=1000
- **After**: max_tokens=500
- **Savings**: ~0.5-1 second per query

### 4. **Fewer Rewrites**
- **Before**: MAX_REWRITE_ATTEMPTS=2
- **After**: MAX_REWRITE_ATTEMPTS=1
- **Savings**: Up to 4 seconds on ambiguous queries

### 5. **Fewer Chunks**
- **Before**: TOP_K_RETRIEVAL=10, TOP_K_FINAL=5
- **After**: TOP_K_RETRIEVAL=8, TOP_K_FINAL=3
- **Savings**: ~0.5 seconds (less data to process)

### 6. **Lower Confidence Threshold**
- **Before**: CONFIDENCE_THRESHOLD=0.65
- **After**: CONFIDENCE_THRESHOLD=0.40
- **Savings**: Fewer rewrites triggered

## Expected Performance

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Simple Query | 3-5s | 0.5-1.5s | **70-80% faster** |
| Complex Query | 8-12s | 2-4s | **60-70% faster** |
| With Rewrite | 15-20s | 4-6s | **70-75% faster** |

## Trade-offs

### What You Gain:
✅ **Much faster responses** (3-5x speedup)
✅ **Lower API costs** (fewer LLM calls)
✅ **Better user experience** (sub-2s responses)

### What You Trade:
⚠️ **Less strict quality control** (no LLM-as-judge per chunk)
⚠️ **Simpler hallucination detection** (heuristic-based)
⚠️ **Fewer sources** (3 instead of 5 chunks)

## When to Use Each Mode

### Fast Mode (Current)
- ✅ Production with high traffic
- ✅ Cost-sensitive applications
- ✅ When speed > perfect accuracy
- ✅ Well-curated document sets

### Accurate Mode (Original)
- ✅ Critical applications (medical, legal)
- ✅ When accuracy > speed
- ✅ Low traffic scenarios
- ✅ Untrusted document sources

## Switching Back to Accurate Mode

Edit `src/pipeline/rag.py`:

```python
# Change this:
from src.scoring.judge_fast import FastJudge
self.judge = FastJudge()

# To this:
from src.scoring.judge import LLMJudge
self.judge = LLMJudge()
```

And in `src/generation/hallucination.py`, restore the full LLM check.

## Further Optimizations

### 1. **Caching**
```python
# Cache query embeddings
from functools import lru_cache

@lru_cache(maxsize=1000)
def embed_query_cached(query: str):
    return embed_query(query)
```

### 2. **Async Parallel Calls**
```python
# Run dense and sparse retrieval in parallel
dense_task = asyncio.create_task(dense.retrieve(query))
sparse_task = asyncio.create_task(sparse.retrieve(query))
dense_results, sparse_results = await asyncio.gather(dense_task, sparse_task)
```

### 3. **Batch Processing**
```python
# Process multiple queries at once
results = await asyncio.gather(*[pipeline.query(q) for q in queries])
```

### 4. **Connection Pooling**
Already implemented via OpenAI client.

### 5. **Index Optimization**
- Use approximate nearest neighbor (ANN) for large datasets
- Pre-compute and cache embeddings
- Use Redis pipelining for batch operations

## Monitoring Performance

Check metrics at http://localhost:8000/metrics:

```
# Query latency percentiles
rag_query_latency_ms_bucket

# Average confidence
rag_retrieval_confidence

# Rewrite rate
rate(rag_rewrites_total[5m])
```

## Configuration Tuning

Edit `.env` to balance speed vs quality:

```bash
# Faster (current)
CONFIDENCE_THRESHOLD=0.40
MAX_REWRITE_ATTEMPTS=1
TOP_K_FINAL=3

# Balanced
CONFIDENCE_THRESHOLD=0.50
MAX_REWRITE_ATTEMPTS=1
TOP_K_FINAL=4

# Accurate (original)
CONFIDENCE_THRESHOLD=0.65
MAX_REWRITE_ATTEMPTS=2
TOP_K_FINAL=5
```

## Benchmarking

Run the benchmark script:

```bash
python scripts/benchmark.py
```

This will test:
- Average latency
- P50, P95, P99 latencies
- Throughput (queries/second)
- Accuracy metrics

---

**Current Mode: FAST** ⚡
**Expected Latency: 0.5-2s** 🚀
**Trade-off: Speed > Perfect Accuracy** ⚖️
