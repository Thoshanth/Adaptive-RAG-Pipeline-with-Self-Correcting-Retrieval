# System Architecture

Detailed architecture documentation for the Adaptive RAG Pipeline.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User / Client                            │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ /query       │  │ /ingest      │  │ /metrics     │          │
│  │ endpoint     │  │ endpoint     │  │ endpoint     │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  RAG Pipeline   │  │   Ingestion     │  │  Observability  │
│  Orchestrator   │  │   Pipeline      │  │    Metrics      │
└────────┬────────┘  └────────┬────────┘  └─────────────────┘
         │                    │
         │                    │
         ▼                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Core Components                             │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Retrieval  │  │   Scoring    │  │  Generation  │          │
│  │   (Hybrid)   │  │ (LLM Judge)  │  │   (NVIDIA)   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                  │
│  ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐          │
│  │ Dense Search │  │   Rewriting  │  │ Hallucination│          │
│  │ Sparse Search│  │   Strategy   │  │    Guard     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
         │                    │                  │
         ▼                    ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Valkey DB  │  │  NVIDIA API  │  │  Prometheus  │          │
│  │  (Vectors)   │  │  (LLM/Embed) │  │  (Metrics)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. API Layer (FastAPI)

**Responsibilities:**
- HTTP request handling
- Input validation
- Response formatting
- Error handling
- API documentation

**Endpoints:**
- `POST /query` - Main RAG query endpoint
- `POST /ingest` - Document ingestion
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics
- `GET /docs` - Auto-generated API docs

### 2. RAG Pipeline Orchestrator

**File:** `src/pipeline/rag.py`

**Flow:**
```
1. Receive query
2. Loop (max 3 attempts):
   a. Hybrid retrieval
   b. LLM-as-judge scoring
   c. Check confidence threshold
   d. If low → rewrite query, continue
   e. If high → break
3. Generate answer
4. Hallucination guard
5. Return result
```

**Key Logic:**
```python
for attempt in range(MAX_REWRITE_ATTEMPTS + 1):
    chunks = hybrid_retrieve(query)
    confidence = judge_score(query, chunks)
    
    if confidence >= THRESHOLD:
        break
    
    query = rewrite(query, chunks, attempt)

answer = generate(query, chunks)
flags = check_hallucinations(answer, chunks)
```

### 3. Retrieval System

#### 3.1 Dense Retrieval

**File:** `src/retrieval/dense.py`

**Process:**
```
Query → NVIDIA Embedding → Vector Search → Cosine Similarity → Top-K
```

**Algorithm:**
```python
query_vec = embed(query)
for chunk in all_chunks:
    similarity = cosine(query_vec, chunk.embedding)
    scores.append((chunk, similarity))
return top_k(scores)
```

#### 3.2 Sparse Retrieval

**File:** `src/retrieval/sparse.py`

**Process:**
```
Query → Tokenize → BM25 Scoring → Top-K
```

**BM25 Formula:**
```
score(D,Q) = Σ IDF(qi) * (f(qi,D) * (k1 + 1)) / (f(qi,D) + k1 * (1 - b + b * |D|/avgdl))

Where:
- D = document
- Q = query
- qi = query term i
- f(qi,D) = term frequency
- k1, b = tuning parameters
- |D| = document length
- avgdl = average document length
```

#### 3.3 Reciprocal Rank Fusion

**File:** `src/retrieval/fusion.py`

**Formula:**
```
RRF_score(d) = Σ weight / (k + rank(d))

Where:
- d = document
- k = constant (typically 60)
- rank(d) = position in ranked list
- weight = retrieval method weight
```

**Example:**
```
Dense results:  [doc1(rank=1), doc2(rank=2), doc3(rank=3)]
Sparse results: [doc2(rank=1), doc4(rank=2), doc1(rank=3)]

RRF scores:
doc1: 0.6/(60+1) + 0.4/(60+3) = 0.0098 + 0.0063 = 0.0161
doc2: 0.6/(60+2) + 0.4/(60+1) = 0.0097 + 0.0066 = 0.0163 ← Winner
doc3: 0.6/(60+3) = 0.0095
doc4: 0.4/(60+2) = 0.0065
```

### 4. Scoring System (LLM-as-Judge)

**File:** `src/scoring/judge.py`

**Process:**
```
For each chunk:
    1. Create prompt: "Rate relevance of chunk to query"
    2. LLM returns: {score: 0.0-1.0, reason: "...", is_on_topic: bool}
    3. Store score with chunk

Aggregate:
    weights = [1, 0.5, 0.33, 0.25, ...]  # Top chunks matter more
    confidence = Σ(score * weight) / Σ(weight)
```

**Scoring Criteria:**
- 0.9-1.0: Directly answers query
- 0.7-0.9: Highly relevant
- 0.5-0.7: Somewhat relevant
- 0.3-0.5: Tangentially related
- 0.0-0.3: Not relevant (filtered out)

### 5. Query Rewriting

**File:** `src/rewriting/rewriter.py`

**Strategies:**

**Attempt 1 - Broadening:**
```
Original: "ML stuff"
Rewritten: "What is machine learning and how does it work?"
```

**Attempt 2 - Decomposition:**
```
Original: "How does AI learn from data?"
Rewritten: "What is the process of training an AI model?"
```

**Context Provided to Rewriter:**
- Original query
- Current query
- Retrieved chunks (that scored poorly)
- Attempt number

### 6. Generation System

#### 6.1 Answer Generator

**File:** `src/generation/generator.py`

**Prompt Structure:**
```
System: You are a precise QA assistant. Use ONLY provided context.

Context:
[Chunk 1]
<chunk text>

[Chunk 2]
<chunk text>

Question: <user query>

Answer based strictly on context above:
```

**Model:** NVIDIA nemotron-mini-4b-instruct

**Parameters:**
- Temperature: 0.3 (low for factual accuracy)
- Max tokens: 1000
- Top-p: 0.9

#### 6.2 Hallucination Guard

**File:** `src/generation/hallucination.py`

**Process:**
```
1. Take generated answer
2. Take source chunks
3. Ask LLM: "Which claims are NOT supported by sources?"
4. Return list of unsupported claims
```

**Example:**
```
Answer: "AI was invented in 1956 at Dartmouth College."
Sources: [mentions Dartmouth workshop in 1956]
Hallucination check: [] (empty - claim is supported)

Answer: "AI will replace all jobs by 2030."
Sources: [no mention of 2030 or job replacement]
Hallucination check: ["AI will replace all jobs by 2030"]
```

### 7. Ingestion Pipeline

**File:** `src/ingestion/`

**Flow:**
```
Document → Load → Chunk → Embed → Store
```

**Chunking Strategy:**
```
1. Recursive character splitting
   - Separators: ["\n\n", "\n", ". ", " ", ""]
   - Chunk size: 512 chars
   - Overlap: 64 chars

2. Merge small chunks
   - Min size: 100 chars
   - Prevents orphaned fragments

3. Add metadata
   - source, chunk_index, chunk_size
```

### 8. Storage Layer

#### 8.1 Valkey (Vector Storage)

**Structure:**
```
Key: rag_chunks:<chunk_id>
Value: {
    "id": "doc1_0",
    "text": "...",
    "metadata": {...},
    "embedding": [0.1, 0.2, ...]
}

Index: rag_chunks:index
Type: Set
Members: [chunk_id1, chunk_id2, ...]
```

#### 8.2 BM25 Index (Pickle)

**File:** `bm25_index.pkl`

**Structure:**
```python
{
    "bm25": BM25Okapi object,
    "chunks": [chunk_dict1, chunk_dict2, ...]
}
```

### 9. Observability

**File:** `src/observability/metrics.py`

**Metrics:**

**Counters:**
- `rag_queries_total` - Total queries processed
- `rag_rewrites_total` - Total query rewrites
- `rag_hallucinations_total` - Total hallucination flags

**Histograms:**
- `rag_query_latency_ms` - Query latency distribution
- `rag_retrieval_confidence` - Confidence score distribution

**Gauges:**
- `rag_active_queries` - Currently processing queries

## Data Flow

### Query Flow

```
1. User Query: "What is machine learning?"
   ↓
2. Hybrid Retrieval:
   Dense: [chunk1(0.92), chunk2(0.85), chunk3(0.78)]
   Sparse: [chunk2(5.2), chunk4(4.8), chunk1(4.5)]
   ↓
3. RRF Fusion:
   [chunk2(0.0163), chunk1(0.0161), chunk3(0.0095), chunk4(0.0065)]
   ↓
4. LLM-as-Judge:
   chunk2: 0.95 ✓
   chunk1: 0.88 ✓
   chunk3: 0.72 ✓
   chunk4: 0.45 (filtered)
   Confidence: 0.85 ✓ (above 0.65)
   ↓
5. Generation:
   Context: [chunk2, chunk1, chunk3]
   Answer: "Machine Learning is a branch of AI that..."
   ↓
6. Hallucination Guard:
   Unsupported claims: [] ✓
   ↓
7. Response:
   {
     "answer": "...",
     "confidence": 0.85,
     "rewrite_count": 0,
     "grounded": true
   }
```

### Ingestion Flow

```
1. Document: "sample.txt"
   ↓
2. Load: Read file content
   ↓
3. Chunk: Split into 512-char chunks with 64-char overlap
   [chunk1, chunk2, chunk3, ...]
   ↓
4. Embed: Generate NVIDIA embeddings
   [vec1, vec2, vec3, ...]
   ↓
5. Store:
   Valkey: Store chunks with embeddings
   BM25: Build keyword index
   ↓
6. Ready for retrieval
```

## Scalability Considerations

### Current Design (Single Instance)
- Handles ~10-50 concurrent queries
- Latency: 1-3 seconds per query
- Storage: Limited by Valkey memory

### Scaling Options

**Horizontal Scaling:**
```
Load Balancer
    ↓
[API 1] [API 2] [API 3]
    ↓       ↓       ↓
  Shared Valkey Cluster
```

**Caching Layer:**
```
Query → Cache Check → Hit? Return : Process → Cache → Return
```

**Async Processing:**
```
Query → Queue → Worker Pool → Response
```

## Security Considerations

1. **API Key Protection**
   - Store in environment variables
   - Never commit to version control
   - Rotate regularly

2. **Input Validation**
   - Sanitize user queries
   - Limit query length
   - Rate limiting

3. **Data Privacy**
   - Encrypt data at rest
   - Secure Valkey connection
   - Audit logging

## Performance Optimization

### Current Optimizations
1. Batch embedding generation
2. RRF fusion (no score normalization needed)
3. Early stopping in rewrite loop
4. Chunk filtering (score < 0.3)

### Future Optimizations
1. Query result caching
2. Embedding caching
3. Async LLM calls
4. Connection pooling
5. Index sharding

---

**Architecture Version:** 1.0.0  
**Last Updated:** 2026-05-01  
**Status:** Production Ready ✅
