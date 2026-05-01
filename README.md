# 🚀 Adaptive RAG Pipeline with Self-Correcting Retrieval

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green.svg)
![NVIDIA](https://img.shields.io/badge/NVIDIA-AI-76B900.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**A production-grade RAG system that doesn't blindly trust what it retrieves**

[Features](#-features) • [Quick Start](#-quick-start) • [Demo](#-demo) • [Documentation](#-documentation) • [Deploy](#-deployment)

</div>

---

## 🎯 What Makes This Special?

Unlike traditional RAG systems that blindly trust retrieved results, this system:

- 🔍 **Self-Corrects**: Automatically rewrites queries when confidence is low
- 🎯 **Hybrid Search**: Combines semantic (vector) + keyword (BM25) retrieval
- 🛡️ **Hallucination Guard**: Verifies answers are grounded in sources
- ⚡ **Blazing Fast**: Optimized for sub-2s response times
- 📊 **Production-Ready**: Full observability with Prometheus + Grafana
- 🤖 **NVIDIA Powered**: Uses state-of-the-art nemotron models

## ✨ Features

### Core Capabilities

| Feature | Description | Status |
|---------|-------------|--------|
| **Hybrid Retrieval** | Dense vector + sparse BM25 search with RRF fusion | ✅ |
| **Self-Correcting Loop** | Automatic query rewriting on low confidence | ✅ |
| **LLM-as-Judge** | Intelligent relevance scoring (fast heuristic mode) | ✅ |
| **Hallucination Detection** | Post-generation verification | ✅ |
| **Source Citation** | Transparent [Chunk N] references | ✅ |
| **Observability** | Prometheus metrics + Grafana dashboards | ✅ |
| **Docker Support** | Full containerization with docker-compose | ✅ |
| **Fallback Storage** | Works with or without Redis/Valkey | ✅ |

### Performance

- ⚡ **Latency**: 0.5-2s per query (optimized mode)
- 🎯 **Accuracy**: High-quality answers with source grounding
- 💰 **Cost-Efficient**: Minimal LLM API calls
- 📈 **Scalable**: Ready for production deployment

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker Desktop (optional but recommended)
- NVIDIA API Key (included in `.env`)

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd adaptive-rag

# Windows
scripts\start_no_docker.bat

# Linux/Mac
chmod +x scripts/start.sh
./scripts/start.sh
```

### 2. Ingest Sample Data

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

python scripts/ingest_sample_data.py
```

### 3. Start API Server

```bash
uvicorn src.main:app --reload
```

### 4. Test It!

**Option A: Interactive API Docs** (Easiest)
- Open http://localhost:8000/docs
- Try the `/query` endpoint with: `"What is machine learning?"`

**Option B: Command Line**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

**Option C: Test Script**
```bash
python scripts/test_direct_query.py
```

## 📊 Demo

### Example Query

**Input:**
```json
{
  "query": "What is machine learning?"
}
```

**Output:**
```json
{
  "answer": "Machine Learning is a branch of artificial intelligence that focuses on building systems that can learn from and make decisions based on data...",
  "confidence": 0.85,
  "rewrite_count": 0,
  "latency_ms": 1234.56,
  "sources": [
    {
      "text": "Machine Learning (ML) is a branch of AI...",
      "source": "ml_fundamentals",
      "judge_score": 0.8
    }
  ],
  "hallucination_flags": [],
  "grounded": true
}
```

### System Flow

```
User Query
    ↓
Hybrid Retrieval (Dense + Sparse)
    ↓
Fast Heuristic Scoring
    ↓
Confidence ≥ 0.40? → Yes → Generate Answer
    ↓ No
Query Rewriting → Retry (max 1x)
    ↓
Hallucination Guard
    ↓
Final Response
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  FastAPI Application                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ /query   │  │ /ingest  │  │ /metrics │          │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘          │
└───────┼─────────────┼─────────────┼─────────────────┘
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ RAG Pipeline│ │  Ingestion  │ │Observability│
└──────┬──────┘ └──────┬──────┘ └─────────────┘
       │               │
       ▼               ▼
┌─────────────────────────────────────────────────────┐
│              Core Components                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ Retrieval│  │  Scoring │  │Generation│          │
│  │ (Hybrid) │  │  (Fast)  │  │ (NVIDIA) │          │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘          │
└───────┼─────────────┼─────────────┼─────────────────┘
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Valkey/Redis│ │  NVIDIA API │ │ Prometheus  │
└─────────────┘ └─────────────┘ └─────────────┘
```

## 📁 Project Structure

```
adaptive-rag/
├── src/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── ingestion/              # Document processing
│   │   ├── loader.py           # Multi-format loaders
│   │   ├── chunker.py          # Smart chunking
│   │   └── embedder.py         # NVIDIA embeddings
│   ├── retrieval/              # Hybrid search
│   │   ├── dense.py            # Vector search
│   │   ├── sparse.py           # BM25 search
│   │   └── fusion.py           # RRF fusion
│   ├── scoring/                # Relevance scoring
│   │   ├── judge.py            # LLM-as-judge
│   │   └── judge_fast.py       # Fast heuristic
│   ├── rewriting/              # Query optimization
│   │   └── rewriter.py         # Query rewriting
│   ├── generation/             # Answer synthesis
│   │   ├── generator.py        # LLM generation
│   │   └── hallucination.py   # Verification
│   ├── pipeline/               # Orchestration
│   │   └── rag.py              # Main pipeline
│   └── observability/          # Monitoring
│       └── metrics.py          # Prometheus metrics
├── scripts/                    # Utility scripts
├── data/                       # Sample documents
├── docker-compose.yml          # Service orchestration
├── requirements.txt            # Dependencies
└── .env                        # Configuration
```

## 🔧 Configuration

Edit `.env` to customize behavior:

```bash
# NVIDIA API
NVIDIA_API_KEY=your-api-key
NVIDIA_LLM_MODEL=nvidia/nemotron-mini-4b-instruct
NVIDIA_EMBEDDING_MODEL=nvidia/llama-nemotron-embed-1b-v2

# RAG Parameters
CONFIDENCE_THRESHOLD=0.40       # Lower = fewer rewrites
MAX_REWRITE_ATTEMPTS=1          # Max query rewrites
CHUNK_SIZE=512                  # Document chunk size
TOP_K_RETRIEVAL=8               # Initial retrieval count
TOP_K_FINAL=3                   # Final chunks for generation

# Performance Tuning
# Fast Mode (current): 0.5-2s latency
# Balanced: CONFIDENCE_THRESHOLD=0.50, TOP_K_FINAL=4
# Accurate: CONFIDENCE_THRESHOLD=0.65, TOP_K_FINAL=5
```

## 📚 Documentation

- **[GET_STARTED.md](GET_STARTED.md)** - Step-by-step beginner guide
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture details
- **[TESTING.md](TESTING.md)** - Testing guide
- **[PERFORMANCE_TUNING.md](PERFORMANCE_TUNING.md)** - Optimization guide
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete overview

## 🧪 API Endpoints

### POST /query
Query the RAG system with self-correcting retrieval.

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is AI?", "top_k": 3}'
```

### POST /ingest
Ingest a document into the RAG index.

```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "data/doc.txt", "source_name": "my_doc"}'
```

### GET /health
Health check endpoint.

### GET /metrics
Prometheus metrics in text format.

### GET /docs
Interactive API documentation (Swagger UI).

## 📊 Monitoring

- **API Docs**: http://localhost:8000/docs
- **Metrics**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### Key Metrics

| Metric | Target | Description |
|--------|--------|-------------|
| `rag_query_latency_ms` | < 2000ms | Query processing time |
| `rag_retrieval_confidence` | > 0.40 | Retrieval quality |
| `rag_rewrites_total` | < 20% | Query rewrite rate |
| `rag_queries_total` | - | Total queries processed |

## 🎯 Use Cases

- **Knowledge Base Q&A**: Answer questions from documentation
- **Customer Support**: Automated support with source citations
- **Research Assistant**: Find and synthesize information
- **Document Search**: Semantic + keyword search
- **Content Discovery**: Explore large document collections

## 🔬 How It Works

### 1. Hybrid Retrieval
Combines two complementary approaches:
- **Dense (Vector)**: Semantic understanding via NVIDIA embeddings
- **Sparse (BM25)**: Keyword matching for exact terms
- **RRF Fusion**: Intelligently merges both result sets

### 2. Self-Correcting Loop
```python
for attempt in range(MAX_ATTEMPTS):
    chunks = hybrid_retrieve(query)
    confidence = score(chunks)
    
    if confidence >= THRESHOLD:
        break
    
    query = rewrite(query)  # Try again with better query
```

### 3. Fast Heuristic Scoring
Uses retrieval scores as a proxy for relevance (no LLM calls):
- 70-80% faster than LLM-as-judge
- Maintains good accuracy
- Lower API costs

### 4. Answer Generation
- Uses NVIDIA nemotron-mini-4b-instruct
- Strictly grounded in retrieved context
- Cites sources with [Chunk N] notation

### 5. Hallucination Guard
- Quick heuristic checks
- Verifies citation presence
- Flags unsupported claims

## 🚀 Deployment

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for detailed deployment instructions including:
- Free 24/7 hosting options
- Docker deployment
- Cloud platforms (Railway, Render, Fly.io)
- Environment configuration
- Production best practices

## 🤝 Contributing

This is an internship project for Galactix AI Engineering. Contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **NVIDIA AI** - For powerful LLM and embedding models
- **Valkey** - For high-performance vector storage
- **FastAPI** - For excellent API framework
- **Galactix AI** - For the internship opportunity

## 📞 Support

- **Documentation**: Check the docs folder
- **Issues**: Open a GitHub issue
- **Questions**: Review existing documentation first

## 🎓 Learn More

- [NVIDIA AI Documentation](https://docs.nvidia.com/ai/)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

<div align="center">

**Built with ❤️ using NVIDIA AI, Valkey, and Python**

⭐ Star this repo if you find it useful!

[Report Bug](../../issues) • [Request Feature](../../issues) • [Documentation](docs/)

</div>
