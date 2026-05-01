"""FastAPI application for Adaptive RAG Pipeline."""

import time
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from typing import Optional
import logging

from src.pipeline.rag import AdaptiveRAGPipeline
from src.observability.metrics import get_metrics_response
from src.ingestion.loader import load_document
from src.ingestion.chunker import HybridChunker
from src.ingestion.embedder import Embedder
from src.retrieval.sparse import SparseRetriever
from src.config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Adaptive RAG Pipeline",
    description="Self-correcting RAG with LLM-as-judge and hybrid retrieval using NVIDIA AI",
    version="1.0.0",
)

# Initialize pipeline
pipeline = AdaptiveRAGPipeline()


# Request/Response Models
class QueryRequest(BaseModel):
    """Query request model."""
    query: str = Field(..., description="User question")
    top_k: Optional[int] = Field(None, description="Number of chunks to retrieve")


class QueryResponse(BaseModel):
    """Query response model."""
    answer: str
    confidence: float
    rewrite_count: int
    latency_ms: float
    final_query: str
    sources: list
    hallucination_flags: list
    grounded: bool


class IngestRequest(BaseModel):
    """Ingest request model."""
    file_path: str = Field(..., description="Path to document file")
    source_name: str = Field(..., description="Source identifier")


class IngestResponse(BaseModel):
    """Ingest response model."""
    ingested_chunks: int
    source: str
    message: str


# API Endpoints
@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    Query the RAG pipeline.
    
    This endpoint:
    1. Performs hybrid retrieval (dense + sparse)
    2. Scores chunks with LLM-as-judge
    3. Rewrites query if confidence is low
    4. Generates answer
    5. Checks for hallucinations
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    logger.info(f"Processing query: {request.query}")
    
    try:
        result = await pipeline.query(request.query, top_k=request.top_k)
        
        return QueryResponse(
            answer=result.answer,
            confidence=result.confidence,
            rewrite_count=result.rewrite_count,
            latency_ms=round(result.latency_ms, 2),
            final_query=result.final_query,
            sources=[
                {
                    "text": s["text"][:200] + "..." if len(s["text"]) > 200 else s["text"],
                    "source": s.get("metadata", {}).get("source", "unknown"),
                    "judge_score": s.get("judge_score", 0),
                }
                for s in result.sources
            ],
            hallucination_flags=result.hallucination_flags,
            grounded=len(result.hallucination_flags) == 0,
        )
    except Exception as e:
        logger.error(f"Query processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest", response_model=IngestResponse)
async def ingest_endpoint(request: IngestRequest):
    """
    Ingest a document into the RAG index.
    
    This endpoint:
    1. Loads the document
    2. Chunks it into smaller pieces
    3. Generates embeddings
    4. Stores in Valkey
    5. Rebuilds BM25 index
    """
    logger.info(f"Ingesting document: {request.file_path}")
    
    try:
        # Load document
        text = load_document(request.file_path)
        
        # Chunk document
        chunker = HybridChunker()
        chunks = chunker.chunk(text, metadata={"source": request.source_name})
        
        # Embed and store
        embedder = Embedder()
        count = embedder.embed_and_store(chunks)
        
        # Rebuild BM25 index
        sparse_retriever = SparseRetriever()
        sparse_retriever.rebuild_index()
        
        logger.info(f"Successfully ingested {count} chunks from {request.source_name}")
        
        return IngestResponse(
            ingested_chunks=count,
            source=request.source_name,
            message=f"Successfully ingested {count} chunks"
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Ingestion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "timestamp": time.time(),
        "service": "adaptive-rag-pipeline"
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    """Prometheus metrics endpoint."""
    return get_metrics_response()


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Adaptive RAG Pipeline",
        "version": "1.0.0",
        "description": "Self-correcting RAG with LLM-as-judge and hybrid retrieval",
        "endpoints": {
            "POST /query": "Query the RAG system",
            "POST /ingest": "Ingest a document",
            "GET /health": "Health check",
            "GET /metrics": "Prometheus metrics",
            "GET /docs": "API documentation"
        }
    }


if __name__ == "__main__":
    import uvicorn
    import os
    
    # Support Railway, Render, and other platforms
    port = int(os.getenv("PORT", settings.api_port))
    
    uvicorn.run(
        app,
        host=settings.api_host,
        port=port,
        log_level=settings.log_level.lower()
    )
