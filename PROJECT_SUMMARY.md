# Adaptive RAG Pipeline - Project Summary

## 🎯 Project Overview

A **production-grade Retrieval-Augmented Generation (RAG) system** with self-correcting retrieval capabilities, powered by **NVIDIA AI** and **Valkey DB**.

### Key Innovation: Self-Correcting Retrieval

Unlike traditional RAG systems that blindly trust retrieved results, this system:
1. **Scores** retrieved chunks using an LLM-as-judge
2. **Rewrites** queries if confidence is below threshold
3. **Guards** against hallucinations in generated answers

## 🏗️ Architecture Components

### 1. Document Ingestion (`src/ingestion/`)
- **Loader**: Supports TXT, PDF, HTML, JSON formats
- **Chunker**: Hybrid strategy with recursive splitting + semantic coherence
- **Embedder**: NVIDIA llama-nemotron-embed-1b-v2 embeddings stored in Valkey

### 2. Hybrid Retrieval (`src/retrieval/`)
- **Dense Retrieval**: Vector similarity using NVIDIA embeddings
- **Sparse Retrieval**: BM25 keyword-based search
- **Fusion**: Reciprocal Rank Fusion (RRF) combines both approaches

### 3. LLM-as-Judge Scoring (`src/scoring/`)
- Evaluates each retrieved chunk (0.0-1.0 relevance score)
- Calculates weighted aggregate confidence
- Filters out irrelevant chunks (score < 0.3)

### 4. Query Rewriting (`src/rewriting/`)
- **Strategy 1**: Broader rephrasing with synonyms
- **Strategy 2**: Decomposition into simpler sub-questions
- Max 2 rewrite attempts

### 5. Answer Generation (`src/generation/`)
- **Generator**: NVIDIA nemotron-mini-4b-instruct
- **Hallucination Guard**: Post-generation verification
- Strictly grounded in retrieved context

### 6. Observability (`src/observability/`)
- Prometheus metrics
- Grafana dashboards
- Key metrics: latency, confidence, rewrite rate, hallucination rate

## 📊 System Flow

```
User Query
    ↓
[Hybrid Retrieval]
    ├─ Dense (Vector Search)
    └─ Sparse (BM25)
    ↓
[RRF Fusion]
    ↓
[LLM-as-Judge Scoring]
    ↓
Confidence ≥ 0.65? ──No──→ [Query Rewriting] ──→ Retry (max 2x)
    ↓ Yes
[Answer Generation]
    ↓
[Hallucination Guard]
    ↓
Final Response
```

## 🔧 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API Framework | FastAPI | Async REST API |
| LLM | NVIDIA nemotron-mini-4b-instruct | Generation & judging |
| Embeddings | NVIDIA llama-nemotron-embed-1b-v2 | Vector representations |
| Vector DB | Valkey (Redis-compatible) | Embedding storage |
| Sparse Search | BM25 (rank_bm25) | Keyword matching |
| Metrics | Prometheus + Grafana | Observability |
| Language | Python 3.11+ | Core implementation |

## 📁 Project Structure

```
adaptive-rag/
├── src/
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration management
│   ├── ingestion/
│   │   ├── loader.py              # Document loaders
│   │   ├── chunker.py             # Text chunking
│   │   └── embedder.py            # Embedding generation
│   ├── retrieval/
│   │   ├── dense.py               # Vector search
│   │   ├── sparse.py              # BM25 search
│   │   └── fusion.py              # RRF fusion
│   ├── scoring/
│   │   └── judge.py               # LLM-as-judge
│   ├── rewriting/
│   │   └── rewriter.py            # Query rewriting
│   ├── generation/
│   │   ├── generator.py           # Answer generation
│   │   └── hallucination.py      # Hallucination detection
│   ├── pipeline/
│   │   └── rag.py                 # Pipeline orchestration
│   └── observability/
│       └── metrics.py             # Prometheus metrics
├── scripts/
│   ├── start.sh / start.bat       # Startup scripts
│   ├── ingest_sample_data.py      # Data ingestion
│   └── test_query.py              # Query testing
├── data/
│   ├── sample_ai.txt              # Sample document 1
│   └── sample_ml.txt              # Sample document 2
├── docker-compose.yml             # Service orchestration
├── requirements.txt               # Python dependencies
├── .env                           # Environment configuration
├── README.md                      # Full documentation
├── QUICKSTART.md                  # Quick start guide
└── PROJECT_SUMMARY.md             # This file
```

## 🚀 Quick Start

### 1. Start Services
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

### 3. Start API Server
```bash
uvicorn src.main:app --reload
```

### 4. Test Query
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

## 🎯 Key Features

### ✅ Implemented

1. **Hybrid Retrieval**
   - Dense vector search with NVIDIA embeddings
   - Sparse BM25 keyword search
   - RRF fusion for optimal results

2. **Self-Correcting Loop**
   - LLM-as-judge confidence scoring
   - Automatic query rewriting (max 2 attempts)
   - Adaptive retrieval strategy

3. **Hallucination Prevention**
   - Post-generation verification
   - Source grounding checks
   - Unsupported claim detection

4. **Production-Ready API**
   - FastAPI with async support
   - Auto-generated documentation
   - Health checks and metrics

5. **Observability**
   - Prometheus metrics
   - Grafana dashboards
   - Latency, confidence, and quality tracking

6. **Document Ingestion**
   - Multiple format support (TXT, PDF, HTML, JSON)
   - Intelligent chunking
   - Automatic embedding generation

## 📈 Performance Metrics

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Query Latency (p95) | < 2000ms | > 5000ms |
| Retrieval Confidence | > 0.70 | < 0.50 |
| Rewrite Rate | < 20% | > 40% |
| Hallucination Rate | < 5% | > 15% |

## 🔑 Configuration

Key settings in `.env`:

```bash
# NVIDIA API
NVIDIA_API_KEY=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
NVIDIA_LLM_MODEL=nvidia/nemotron-mini-4b-instruct
NVIDIA_EMBEDDING_MODEL=nvidia/llama-nemotron-embed-1b-v2

# RAG Parameters
CONFIDENCE_THRESHOLD=0.65          # Minimum confidence to accept results
MAX_REWRITE_ATTEMPTS=2             # Maximum query rewrites
CHUNK_SIZE=512                     # Document chunk size
CHUNK_OVERLAP=64                   # Overlap between chunks
TOP_K_RETRIEVAL=10                 # Initial retrieval count
TOP_K_FINAL=5                      # Final chunks for generation
```

## 🧪 API Endpoints

### POST /query
Query the RAG system with self-correcting retrieval.

**Request:**
```json
{
  "query": "What is machine learning?",
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "Machine Learning is...",
  "confidence": 0.85,
  "rewrite_count": 0,
  "latency_ms": 1234.56,
  "final_query": "What is machine learning?",
  "sources": [...],
  "hallucination_flags": [],
  "grounded": true
}
```

### POST /ingest
Ingest a document into the RAG index.

### GET /health
Health check endpoint.

### GET /metrics
Prometheus metrics in text format.

## 🎓 How It Works

### Example Query Flow

1. **User asks**: "What is machine learning?"

2. **Hybrid Retrieval**:
   - Dense search finds semantically similar chunks
   - BM25 finds keyword matches
   - RRF combines results → Top 5 chunks

3. **LLM-as-Judge Scoring**:
   - Chunk 1: 0.92 (highly relevant)
   - Chunk 2: 0.85 (relevant)
   - Chunk 3: 0.78 (relevant)
   - Chunk 4: 0.45 (somewhat relevant)
   - Chunk 5: 0.25 (filtered out)
   - **Aggregate confidence: 0.82** ✅ (above 0.65 threshold)

4. **Answer Generation**:
   - Uses top 4 chunks as context
   - Generates grounded answer
   - Cites sources with [Chunk N]

5. **Hallucination Guard**:
   - Verifies all claims are supported
   - No unsupported claims found ✅

6. **Response**:
   - Answer with citations
   - Confidence score
   - Source chunks
   - Metadata (latency, rewrites, etc.)

### Example with Query Rewriting

1. **User asks**: "How does ML work?"

2. **First Retrieval**:
   - Confidence: 0.45 ❌ (below 0.65 threshold)

3. **Query Rewriting (Attempt 1)**:
   - Rewritten: "What is machine learning and how does it function?"

4. **Second Retrieval**:
   - Confidence: 0.78 ✅ (above threshold)

5. **Answer Generation** → Success!

## 🔍 Monitoring & Debugging

### View Metrics
```bash
curl http://localhost:8000/metrics
```

### Check Logs
```bash
docker compose logs -f api
```

### Prometheus Queries
- Query latency: `rag_query_latency_ms`
- Confidence distribution: `rag_retrieval_confidence`
- Rewrite rate: `rate(rag_rewrites_total[5m])`

## 🚧 Future Enhancements

1. **Caching Layer**
   - Cache embeddings for repeated queries
   - Redis-based query result caching

2. **Query Intent Classification**
   - Detect query type (factual, opinion, comparison)
   - Route to specialized retrieval strategies

3. **Multi-Modal Support**
   - Image understanding
   - Table extraction
   - Chart analysis

4. **Advanced Reranking**
   - Use NVIDIA llama-nemotron-rerank-1b-v2
   - Cross-encoder reranking

5. **Evaluation Framework**
   - Automated benchmarking
   - Ground truth Q&A pairs
   - Performance tracking over time

## 📚 Documentation

- **README.md**: Full documentation and usage guide
- **QUICKSTART.md**: 5-minute setup guide
- **implementation (1).md**: Original implementation specification
- **PROJECT_SUMMARY.md**: This file

## 🤝 Contributing

This is an internship project for Galactix AI Engineering. For questions or improvements:
1. Review the implementation guide
2. Check existing documentation
3. Test changes thoroughly
4. Document new features

## 📝 License

MIT License - See LICENSE file

---

## 🎉 Success Criteria

✅ **Hybrid retrieval** with dense + sparse search  
✅ **Self-correcting loop** with LLM-as-judge  
✅ **Query rewriting** for low-confidence results  
✅ **Hallucination guard** for answer verification  
✅ **Production API** with FastAPI  
✅ **Observability** with Prometheus + Grafana  
✅ **NVIDIA AI integration** for all LLM operations  
✅ **Valkey DB** for vector storage  
✅ **Complete documentation** and examples  

**Status: ✅ COMPLETE AND READY FOR USE**

---

**Built with ❤️ using NVIDIA AI, Valkey, and Python**
