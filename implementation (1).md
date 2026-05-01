# Adaptive RAG Pipeline with Self-Correcting Retrieval
### Implementation Guide — Galactix AI Engineering Internship

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Project Structure](#4-project-structure)
5. [Phase 1 — Document Ingestion & Indexing](#5-phase-1--document-ingestion--indexing)
6. [Phase 2 — Hybrid Retrieval Engine](#6-phase-2--hybrid-retrieval-engine)
7. [Phase 3 — Self-Correcting Retrieval Loop](#7-phase-3--self-correcting-retrieval-loop)
8. [Phase 4 — LLM-as-Judge Scoring](#8-phase-4--llm-as-judge-scoring)
9. [Phase 5 — Query Rewriting](#9-phase-5--query-rewriting)
10. [Phase 6 — Generation & Hallucination Guard](#10-phase-6--generation--hallucination-guard)
11. [Phase 7 — Microservice & API Layer](#11-phase-7--microservice--api-layer)
12. [Phase 8 — Observability Dashboard](#12-phase-8--observability-dashboard)
13. [Environment Setup](#13-environment-setup)
14. [Running the Project](#14-running-the-project)
15. [Evaluation & Benchmarks](#15-evaluation--benchmarks)
16. [Deployment](#16-deployment)

---

## 1. Project Overview

### What We're Building

A production-grade **Retrieval-Augmented Generation (RAG)** system that doesn't blindly trust what it retrieves. Instead, it:

- Retrieves chunks using **hybrid search** (dense vector + sparse BM25)
- **Scores** the retrieved chunks using an LLM-as-judge
- **Re-queries** with a rewritten query if confidence is below threshold
- **Guards** the final answer against hallucinations
- Exposes everything as a **FastAPI microservice** with full observability

### Why This Is Non-Trivial

Most RAG tutorials stop at "embed → retrieve → generate." Real-world RAG fails when:

- Retrieved chunks are semantically close but factually off-topic
- The query is ambiguous or uses domain jargon
- The LLM fills in missing context with hallucinated facts

This project solves all three problems.

---

## 2. System Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────────┐
│                  Query Processor                    │
│  - Intent detection                                 │
│  - Query normalization                              │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────┐
│              Hybrid Retriever                       │
│  ┌─────────────────┐    ┌────────────────────────┐  │
│  │  Dense Search   │    │  Sparse Search (BM25)  │  │
│  │  (pgvector /    │    │  (Elasticsearch /      │  │
│  │   Qdrant)       │    │   BM25s lib)           │  │
│  └────────┬────────┘    └──────────┬─────────────┘  │
│           │                        │                 │
│           └──────── RRF Fusion ────┘                 │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼  Top-K chunks
┌─────────────────────────────────────────────────────┐
│           LLM-as-Judge Confidence Scorer            │
│  - Relevance score per chunk (0.0 → 1.0)            │
│  - Aggregate confidence score                       │
│  - Decision: PASS / REWRITE / FAIL                  │
└───────┬──────────────────────────┬──────────────────┘
        │ PASS                     │ REWRITE (max 2x)
        │                          ▼
        │              ┌───────────────────────┐
        │              │    Query Rewriter      │
        │              │  - Decompose query     │
        │              │  - Rephrase for recall │
        │              │  - Back to Retriever   │
        │              └───────────────────────┘
        ▼
┌─────────────────────────────────────────────────────┐
│              Generator (Claude / GPT-4o)            │
│  - Prompt with retrieved context                    │
│  - Chain-of-thought reasoning                       │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────┐
│           Hallucination Guard (Post-gen)            │
│  - Verify answer is grounded in retrieved chunks    │
│  - Flag unsupported claims                          │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼
             Final Response + Metadata
        (answer, sources, confidence, latency)
```

---

## 3. Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| Language | Python 3.11+ | Ecosystem for AI/ML |
| API Framework | FastAPI | Async, auto-docs, production-ready |
| Dense Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) | Fast, good quality, free |
| Vector Store | Qdrant (Docker) | Easy local setup, production-ready |
| Sparse Search | `rank_bm25` | Lightweight BM25 implementation |
| LLM (Judge + Gen) | Claude claude-sonnet-4-20250514 via API | Best instruction following |
| Observability | Prometheus + Grafana | Industry standard |
| Tracing | OpenTelemetry | Distributed tracing |
| Database (metadata) | SQLite → PostgreSQL | Simple to start, easy to migrate |
| Containerization | Docker + Docker Compose | Reproducible environments |
| Testing | pytest + pytest-asyncio | Async test support |

---

## 4. Project Structure

```
adaptive-rag/
├── README.md
├── implementation.md          ← you are here
├── docker-compose.yml
├── pyproject.toml
├── .env.example
│
├── src/
│   ├── main.py                ← FastAPI entrypoint
│   ├── config.py              ← Settings (pydantic-settings)
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── loader.py          ← PDF, TXT, HTML loaders
│   │   ├── chunker.py         ← Recursive + semantic chunking
│   │   └── embedder.py        ← Embedding generation
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── dense.py           ← Qdrant vector search
│   │   ├── sparse.py          ← BM25 search
│   │   └── fusion.py          ← RRF (Reciprocal Rank Fusion)
│   │
│   ├── scoring/
│   │   ├── __init__.py
│   │   ├── judge.py           ← LLM-as-judge scoring
│   │   └── thresholds.py      ← Confidence thresholds & decisions
│   │
│   ├── rewriting/
│   │   ├── __init__.py
│   │   └── rewriter.py        ← Query rewriting strategies
│   │
│   ├── generation/
│   │   ├── __init__.py
│   │   ├── generator.py       ← LLM generation with context
│   │   └── hallucination.py   ← Post-gen hallucination check
│   │
│   ├── pipeline/
│   │   ├── __init__.py
│   │   └── rag.py             ← Orchestrates the full loop
│   │
│   └── observability/
│       ├── __init__.py
│       ├── metrics.py         ← Prometheus metrics
│       └── tracing.py         ← OpenTelemetry spans
│
├── tests/
│   ├── test_retrieval.py
│   ├── test_scoring.py
│   ├── test_pipeline.py
│   └── fixtures/
│       └── sample_docs/
│
├── eval/
│   ├── benchmark.py           ← End-to-end evaluation
│   ├── datasets/
│   │   └── qa_pairs.json      ← Ground truth Q&A for eval
│   └── results/
│
└── dashboards/
    └── grafana_dashboard.json
```

---

## 5. Phase 1 — Document Ingestion & Indexing

### 5.1 Document Chunking Strategy

Naive fixed-size chunking loses semantic coherence. We use **recursive character splitting** with overlap, then optionally apply **semantic chunking** (split when embedding similarity drops).

```python
# src/ingestion/chunker.py

from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import numpy as np
from dataclasses import dataclass
from typing import List

@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict  # source, page, section, etc.
    embedding: List[float] = None

class HybridChunker:
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
        semantic_threshold: float = 0.75,
    ):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.semantic_threshold = semantic_threshold

    def chunk(self, text: str, metadata: dict) -> List[Chunk]:
        # Step 1: Recursive splitting
        raw_chunks = self.splitter.split_text(text)

        # Step 2: Semantic coherence check — merge tiny orphaned chunks
        merged = self._merge_small_chunks(raw_chunks, min_chars=100)

        return [
            Chunk(
                id=f"{metadata.get('source', 'doc')}_{i}",
                text=c,
                metadata={**metadata, "chunk_index": i},
            )
            for i, c in enumerate(merged)
        ]

    def _merge_small_chunks(self, chunks: List[str], min_chars: int) -> List[str]:
        result = []
        buffer = ""
        for chunk in chunks:
            if len(chunk) < min_chars:
                buffer += " " + chunk
            else:
                if buffer:
                    result.append(buffer.strip())
                    buffer = ""
                result.append(chunk)
        if buffer:
            result.append(buffer.strip())
        return result
```

### 5.2 Embedding & Indexing

```python
# src/ingestion/embedder.py

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer
from .chunker import Chunk
from typing import List
import uuid

COLLECTION_NAME = "rag_chunks"
EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 dimension

class Embedder:
    def __init__(self, qdrant_url: str = "http://localhost:6333"):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.client = QdrantClient(url=qdrant_url)
        self._ensure_collection()

    def _ensure_collection(self):
        existing = [c.name for c in self.client.get_collections().collections]
        if COLLECTION_NAME not in existing:
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=EMBEDDING_DIM,
                    distance=Distance.COSINE,
                ),
            )

    def embed_and_store(self, chunks: List[Chunk]) -> int:
        texts = [c.text for c in chunks]
        embeddings = self.model.encode(texts, batch_size=32, show_progress_bar=True)

        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding.tolist(),
                payload={
                    "chunk_id": chunk.id,
                    "text": chunk.text,
                    **chunk.metadata,
                },
            )
            for chunk, embedding in zip(chunks, embeddings)
        ]

        self.client.upsert(collection_name=COLLECTION_NAME, points=points)
        return len(points)
```

---

## 6. Phase 2 — Hybrid Retrieval Engine

### 6.1 Dense Retrieval (Vector Search)

```python
# src/retrieval/dense.py

from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from typing import List, Tuple

class DenseRetriever:
    def __init__(self, qdrant_url: str = "http://localhost:6333"):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.client = QdrantClient(url=qdrant_url)

    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[dict, float]]:
        query_embedding = self.model.encode(query).tolist()

        results = self.client.search(
            collection_name="rag_chunks",
            query_vector=query_embedding,
            limit=top_k,
            with_payload=True,
        )

        return [(hit.payload, hit.score) for hit in results]
```

### 6.2 Sparse Retrieval (BM25)

```python
# src/retrieval/sparse.py

from rank_bm25 import BM25Okapi
from typing import List, Tuple
import pickle
import os

class SparseRetriever:
    def __init__(self, index_path: str = "bm25_index.pkl"):
        self.index_path = index_path
        self.bm25 = None
        self.corpus_chunks = []  # parallel list of chunk dicts

        if os.path.exists(index_path):
            self._load_index()

    def build_index(self, chunks: List[dict]):
        """Build BM25 index from chunk list."""
        self.corpus_chunks = chunks
        tokenized = [chunk["text"].lower().split() for chunk in chunks]
        self.bm25 = BM25Okapi(tokenized)
        self._save_index()

    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[dict, float]]:
        if not self.bm25:
            return []

        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)

        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [(self.corpus_chunks[i], float(scores[i])) for i in top_indices]

    def _save_index(self):
        with open(self.index_path, "wb") as f:
            pickle.dump({"bm25": self.bm25, "chunks": self.corpus_chunks}, f)

    def _load_index(self):
        with open(self.index_path, "rb") as f:
            data = pickle.load(f)
            self.bm25 = data["bm25"]
            self.corpus_chunks = data["chunks"]
```

### 6.3 Reciprocal Rank Fusion (RRF)

RRF merges ranked lists from dense and sparse without needing to normalize scores.

```python
# src/retrieval/fusion.py

from typing import List, Tuple, Dict

def reciprocal_rank_fusion(
    dense_results: List[Tuple[dict, float]],
    sparse_results: List[Tuple[dict, float]],
    k: int = 60,
    top_k: int = 5,
    dense_weight: float = 0.6,
    sparse_weight: float = 0.4,
) -> List[dict]:
    """
    Merge dense and sparse results using Reciprocal Rank Fusion.
    RRF score = Σ weight / (k + rank)
    """
    scores: Dict[str, float] = {}
    chunks: Dict[str, dict] = {}

    def _update(results, weight):
        for rank, (chunk, _) in enumerate(results, start=1):
            chunk_id = chunk.get("chunk_id", chunk.get("text", "")[:50])
            scores[chunk_id] = scores.get(chunk_id, 0.0) + weight / (k + rank)
            chunks[chunk_id] = chunk

    _update(dense_results, dense_weight)
    _update(sparse_results, sparse_weight)

    sorted_ids = sorted(scores, key=lambda cid: scores[cid], reverse=True)

    return [
        {**chunks[cid], "rrf_score": scores[cid]}
        for cid in sorted_ids[:top_k]
    ]
```

---

## 7. Phase 3 — Self-Correcting Retrieval Loop

This is the core innovation. The pipeline doesn't stop at first retrieval — it evaluates confidence and decides whether to re-query.

```python
# src/pipeline/rag.py

import time
from dataclasses import dataclass, field
from typing import List, Optional
from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever
from src.retrieval.fusion import reciprocal_rank_fusion
from src.scoring.judge import LLMJudge
from src.rewriting.rewriter import QueryRewriter
from src.generation.generator import Generator
from src.generation.hallucination import HallucinationGuard
from src.observability.metrics import RAGMetrics

MAX_REWRITE_ATTEMPTS = 2
CONFIDENCE_THRESHOLD = 0.65  # below this → rewrite query

@dataclass
class RAGResult:
    answer: str
    sources: List[dict]
    confidence: float
    rewrite_count: int
    latency_ms: float
    hallucination_flags: List[str] = field(default_factory=list)
    final_query: str = ""

class AdaptiveRAGPipeline:
    def __init__(self):
        self.dense = DenseRetriever()
        self.sparse = SparseRetriever()
        self.judge = LLMJudge()
        self.rewriter = QueryRewriter()
        self.generator = Generator()
        self.hallucination_guard = HallucinationGuard()
        self.metrics = RAGMetrics()

    async def query(self, user_query: str) -> RAGResult:
        start = time.time()
        current_query = user_query
        rewrite_count = 0
        best_chunks = []
        best_confidence = 0.0

        for attempt in range(MAX_REWRITE_ATTEMPTS + 1):
            # Step 1: Hybrid retrieval
            dense_results = self.dense.retrieve(current_query, top_k=10)
            sparse_results = self.sparse.retrieve(current_query, top_k=10)
            chunks = reciprocal_rank_fusion(dense_results, sparse_results, top_k=5)

            # Step 2: Score confidence
            confidence, scored_chunks = await self.judge.score(
                query=current_query,
                chunks=chunks,
            )

            self.metrics.record_retrieval_confidence(confidence, attempt)

            if confidence >= CONFIDENCE_THRESHOLD or attempt == MAX_REWRITE_ATTEMPTS:
                best_chunks = scored_chunks
                best_confidence = confidence
                break

            # Step 3: Rewrite and retry
            current_query = await self.rewriter.rewrite(
                original_query=user_query,
                failed_query=current_query,
                retrieved_chunks=chunks,
                attempt=attempt,
            )
            rewrite_count += 1
            self.metrics.increment_rewrite_count()

        # Step 4: Generate answer
        answer = await self.generator.generate(
            query=current_query,
            chunks=best_chunks,
        )

        # Step 5: Hallucination check
        flags = await self.hallucination_guard.check(
            answer=answer,
            chunks=best_chunks,
        )

        latency_ms = (time.time() - start) * 1000
        self.metrics.record_latency(latency_ms)

        return RAGResult(
            answer=answer,
            sources=best_chunks,
            confidence=best_confidence,
            rewrite_count=rewrite_count,
            latency_ms=latency_ms,
            hallucination_flags=flags,
            final_query=current_query,
        )
```

---

## 8. Phase 4 — LLM-as-Judge Scoring

The judge evaluates each retrieved chunk against the query and returns a relevance score. We aggregate these into a pipeline confidence score.

```python
# src/scoring/judge.py

import anthropic
import json
from typing import List, Tuple

JUDGE_SYSTEM_PROMPT = """You are a retrieval quality evaluator.
Given a user query and a retrieved text chunk, rate how relevant and useful
this chunk is for answering the query.

Return ONLY a JSON object with:
- "score": float between 0.0 and 1.0
- "reason": one-sentence explanation
- "is_on_topic": boolean

Be strict. A score above 0.7 means the chunk directly answers the query."""

class LLMJudge:
    def __init__(self):
        self.client = anthropic.Anthropic()

    async def score_chunk(self, query: str, chunk: dict) -> Tuple[float, str]:
        prompt = f"""Query: {query}

Retrieved Chunk:
{chunk['text']}

Rate this chunk's relevance to the query."""

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            system=JUDGE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            result = json.loads(response.content[0].text)
            return float(result["score"]), result["reason"]
        except (json.JSONDecodeError, KeyError):
            return 0.0, "Parse error"

    async def score(
        self, query: str, chunks: List[dict]
    ) -> Tuple[float, List[dict]]:
        scored = []
        for chunk in chunks:
            score, reason = await self.score_chunk(query, chunk)
            scored.append({**chunk, "judge_score": score, "judge_reason": reason})

        if not scored:
            return 0.0, []

        # Weighted aggregate: top chunks count more
        sorted_chunks = sorted(scored, key=lambda c: c["judge_score"], reverse=True)
        weights = [1 / (i + 1) for i in range(len(sorted_chunks))]  # 1, 0.5, 0.33...
        total_weight = sum(weights)
        aggregate_confidence = sum(
            c["judge_score"] * w for c, w in zip(sorted_chunks, weights)
        ) / total_weight

        # Filter out clearly irrelevant chunks
        filtered = [c for c in sorted_chunks if c["judge_score"] > 0.3]

        return round(aggregate_confidence, 3), filtered
```

---

## 9. Phase 5 — Query Rewriting

When confidence is low, we rewrite the query using three strategies depending on the attempt number.

```python
# src/rewriting/rewriter.py

import anthropic
from typing import List

REWRITE_STRATEGIES = [
    # Attempt 0 → try broader rephrasing
    """The original query didn't retrieve relevant results.
Rewrite it to be broader, using synonyms or related terms.
Return ONLY the rewritten query, nothing else.""",

    # Attempt 1 → decompose into sub-questions
    """The query is still not retrieving good results.
Decompose it into a simpler, more specific sub-question that targets
the most essential piece of information needed.
Return ONLY the rewritten query, nothing else.""",
]

class QueryRewriter:
    def __init__(self):
        self.client = anthropic.Anthropic()

    async def rewrite(
        self,
        original_query: str,
        failed_query: str,
        retrieved_chunks: List[dict],
        attempt: int,
    ) -> str:
        strategy = REWRITE_STRATEGIES[min(attempt, len(REWRITE_STRATEGIES) - 1)]

        # Give the rewriter context about what was retrieved (poorly)
        chunk_preview = "\n".join(
            f"- {c['text'][:120]}..." for c in retrieved_chunks[:3]
        )

        prompt = f"""Original query: {original_query}
Current query: {failed_query}

What was retrieved (low relevance):
{chunk_preview}

{strategy}"""

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=150,
            messages=[{"role": "user", "content": prompt}],
        )

        rewritten = response.content[0].text.strip().strip('"')
        return rewritten
```

---

## 10. Phase 6 — Generation & Hallucination Guard

### 10.1 Generator

```python
# src/generation/generator.py

import anthropic
from typing import List

SYSTEM_PROMPT = """You are a precise question-answering assistant.
Answer the user's question using ONLY the provided context chunks.
If the context doesn't contain enough information, say so clearly.
Cite which chunk supports each claim using [Chunk N] notation."""

class Generator:
    def __init__(self):
        self.client = anthropic.Anthropic()

    async def generate(self, query: str, chunks: List[dict]) -> str:
        context = "\n\n".join(
            f"[Chunk {i+1}]\n{c['text']}"
            for i, c in enumerate(chunks)
        )

        prompt = f"""Context:
{context}

Question: {query}

Answer based strictly on the context above:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        return response.content[0].text.strip()
```

### 10.2 Hallucination Guard

```python
# src/generation/hallucination.py

import anthropic
import json
from typing import List

GUARD_PROMPT = """You are a factual grounding verifier.
Given an answer and the source chunks used to generate it,
identify any claims in the answer that are NOT supported by the chunks.

Return a JSON list of unsupported claims (empty list if all claims are grounded):
["claim 1", "claim 2", ...]

Return ONLY the JSON list."""

class HallucinationGuard:
    def __init__(self):
        self.client = anthropic.Anthropic()

    async def check(self, answer: str, chunks: List[dict]) -> List[str]:
        context = "\n\n".join(f"[Chunk {i+1}] {c['text']}" for i, c in enumerate(chunks))

        prompt = f"""Source chunks:
{context}

Generated answer:
{answer}

List any unsupported claims:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=GUARD_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            flags = json.loads(response.content[0].text.strip())
            return flags if isinstance(flags, list) else []
        except json.JSONDecodeError:
            return []
```

---

## 11. Phase 7 — Microservice & API Layer

```python
# src/main.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.pipeline.rag import AdaptiveRAGPipeline
from src.observability.metrics import get_metrics_response
import time

app = FastAPI(
    title="Adaptive RAG Pipeline",
    description="Self-correcting RAG with LLM-as-judge and hybrid retrieval",
    version="1.0.0",
)

pipeline = AdaptiveRAGPipeline()

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5

class QueryResponse(BaseModel):
    answer: str
    confidence: float
    rewrite_count: int
    latency_ms: float
    final_query: str
    sources: list
    hallucination_flags: list
    grounded: bool

@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    result = await pipeline.query(request.query)

    return QueryResponse(
        answer=result.answer,
        confidence=result.confidence,
        rewrite_count=result.rewrite_count,
        latency_ms=round(result.latency_ms, 2),
        final_query=result.final_query,
        sources=[
            {
                "text": s["text"][:200] + "...",
                "source": s.get("source", "unknown"),
                "judge_score": s.get("judge_score", 0),
            }
            for s in result.sources
        ],
        hallucination_flags=result.hallucination_flags,
        grounded=len(result.hallucination_flags) == 0,
    )

@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": time.time()}

@app.get("/metrics")
async def metrics():
    return get_metrics_response()

@app.post("/ingest")
async def ingest(file_path: str, source_name: str):
    """Ingest a document into the RAG index."""
    from src.ingestion.loader import load_document
    from src.ingestion.chunker import HybridChunker
    from src.ingestion.embedder import Embedder

    text = load_document(file_path)
    chunker = HybridChunker()
    chunks = chunker.chunk(text, metadata={"source": source_name})
    embedder = Embedder()
    count = embedder.embed_and_store(chunks)
    return {"ingested_chunks": count, "source": source_name}
```

---

## 12. Phase 8 — Observability Dashboard

### 12.1 Prometheus Metrics

```python
# src/observability/metrics.py

from prometheus_client import Counter, Histogram, Gauge, generate_latest
import time

# Counters
query_total = Counter("rag_queries_total", "Total queries processed")
rewrite_total = Counter("rag_rewrites_total", "Total query rewrites triggered")
hallucination_total = Counter("rag_hallucinations_total", "Total hallucination flags raised")

# Histograms
latency_histogram = Histogram(
    "rag_query_latency_ms",
    "Query latency in milliseconds",
    buckets=[100, 250, 500, 1000, 2000, 5000],
)
confidence_histogram = Histogram(
    "rag_retrieval_confidence",
    "Retrieval confidence scores",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    labelnames=["attempt"],
)

# Gauges
active_queries = Gauge("rag_active_queries", "Currently processing queries")

class RAGMetrics:
    def record_latency(self, ms: float):
        latency_histogram.observe(ms)
        query_total.inc()

    def record_retrieval_confidence(self, confidence: float, attempt: int):
        confidence_histogram.labels(attempt=str(attempt)).observe(confidence)

    def increment_rewrite_count(self):
        rewrite_total.inc()

    def flag_hallucination(self):
        hallucination_total.inc()

def get_metrics_response():
    return generate_latest().decode("utf-8")
```

### 12.2 Key Metrics to Track

| Metric | Target | Alert Threshold |
|---|---|---|
| Query latency (p95) | < 2000ms | > 5000ms |
| Retrieval confidence avg | > 0.70 | < 0.50 |
| Rewrite rate | < 20% | > 40% |
| Hallucination rate | < 5% | > 15% |
| Cache hit rate (if added) | > 30% | < 10% |

---

## 13. Environment Setup

### 13.1 Prerequisites

```bash
# Python 3.11+
python --version

# Docker
docker --version
docker compose version
```

### 13.2 Clone & Install

```bash
git clone https://github.com/your-username/adaptive-rag
cd adaptive-rag

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 13.3 Requirements

```text
# requirements.txt
fastapi==0.111.0
uvicorn[standard]==0.30.0
anthropic==0.28.0
sentence-transformers==3.0.1
qdrant-client==1.9.1
rank-bm25==0.2.2
langchain==0.2.6
pydantic-settings==2.3.1
prometheus-client==0.20.0
opentelemetry-sdk==1.25.0
pytest==8.2.2
pytest-asyncio==0.23.7
httpx==0.27.0
python-dotenv==1.0.1
```

### 13.4 Environment Variables

```bash
# .env
ANTHROPIC_API_KEY=sk-ant-...
QDRANT_URL=http://localhost:6333
CONFIDENCE_THRESHOLD=0.65
MAX_REWRITE_ATTEMPTS=2
LOG_LEVEL=INFO
```

### 13.5 Docker Compose

```yaml
# docker-compose.yml
version: "3.9"

services:
  qdrant:
    image: qdrant/qdrant:v1.9.2
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  api:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      - qdrant

  prometheus:
    image: prom/prometheus:v2.52.0
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana:10.4.2
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./dashboards:/etc/grafana/provisioning/dashboards

volumes:
  qdrant_data:
  grafana_data:
```

---

## 14. Running the Project

```bash
# Start dependencies
docker compose up qdrant prometheus grafana -d

# Ingest sample documents
python -m src.ingestion.ingest_cli --dir ./data/docs/

# Start API server
uvicorn src.main:app --reload --port 8000

# Test a query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is retrieval augmented generation?"}'

# View API docs
open http://localhost:8000/docs

# View Grafana dashboard
open http://localhost:3000  # admin / admin
```

---

## 15. Evaluation & Benchmarks

### 15.1 Evaluation Script

```python
# eval/benchmark.py

import json
import asyncio
from src.pipeline.rag import AdaptiveRAGPipeline

async def run_eval(qa_pairs_path: str):
    pipeline = AdaptiveRAGPipeline()

    with open(qa_pairs_path) as f:
        qa_pairs = json.load(f)

    results = {
        "total": len(qa_pairs),
        "grounded": 0,
        "avg_confidence": 0,
        "avg_latency_ms": 0,
        "rewrite_triggered": 0,
    }

    for qa in qa_pairs:
        result = await pipeline.query(qa["question"])

        if not result.hallucination_flags:
            results["grounded"] += 1
        if result.rewrite_count > 0:
            results["rewrite_triggered"] += 1
        results["avg_confidence"] += result.confidence
        results["avg_latency_ms"] += result.latency_ms

    n = results["total"]
    results["grounded_pct"] = round(results["grounded"] / n * 100, 1)
    results["avg_confidence"] = round(results["avg_confidence"] / n, 3)
    results["avg_latency_ms"] = round(results["avg_latency_ms"] / n, 1)
    results["rewrite_rate_pct"] = round(results["rewrite_triggered"] / n * 100, 1)

    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    asyncio.run(run_eval("eval/datasets/qa_pairs.json"))
```

### 15.2 Sample qa_pairs.json Format

```json
[
  {
    "question": "What is the capital of retrieval augmented generation?",
    "expected_keywords": ["context", "retrieval", "generation"],
    "source_doc": "rag_paper.pdf"
  }
]
```

---

## 16. Deployment

### 16.1 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY .env .

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 16.2 Production Checklist

- [ ] Replace SQLite with PostgreSQL for metadata
- [ ] Add Redis caching layer for repeated queries
- [ ] Set up API key authentication on FastAPI
- [ ] Configure Grafana alerts for latency/hallucination thresholds
- [ ] Enable async LLM calls for judge scoring (parallel per chunk)
- [ ] Add rate limiting with `slowapi`
- [ ] Set up CI/CD pipeline with pytest on every push
- [ ] Add structured logging (JSON) for ELK/Datadog

---

## Build Process

Follow these phases in order — each one builds on the previous.

1. **Ingestion** — Set up Qdrant via Docker, implement the chunker and embedder, ingest sample documents and verify chunks are stored correctly in the vector store. Build and persist the BM25 index in parallel.

2. **Hybrid Retrieval** — Implement dense and sparse retrievers independently, verify each returns sensible results, then wire up RRF fusion and confirm the merged ranking is better than either alone.

3. **Scoring & Rewriting Loop** — Integrate the LLM judge to score retrieved chunks, set the confidence threshold, and connect the query rewriter so low-confidence retrievals automatically trigger a retry with a rewritten query.

4. **Generation & Hallucination Guard** — Add the generator with context-aware prompting, then attach the post-generation hallucination checker to flag any unsupported claims in the answer.

5. **Microservice** — Wrap the full pipeline in FastAPI, expose `/query`, `/ingest`, `/health`, and `/metrics` endpoints, and write integration tests for each.

6. **Observability** — Instrument with Prometheus metrics (latency, confidence, rewrite rate, hallucination rate), connect Grafana, and configure alert thresholds.

7. **Evaluation** — Run the benchmark script against a ground-truth Q&A dataset, measure grounded answer rate and average confidence, and iterate on thresholds and prompts until targets are met.

8. **Deployment** — Containerize with Docker Compose, add the production checklist items (auth, rate limiting, structured logging), and ship.

---

*Built at Galactix — Adaptive RAG Pipeline v1.0*
