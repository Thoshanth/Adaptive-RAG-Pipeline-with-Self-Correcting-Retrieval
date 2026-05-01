"""Adaptive RAG Pipeline orchestrator with self-correcting retrieval."""

import time
from dataclasses import dataclass, field
from typing import List
from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever
from src.retrieval.fusion import reciprocal_rank_fusion
from src.scoring.judge_fast import FastJudge  # Use fast judge
from src.rewriting.rewriter import QueryRewriter
from src.generation.generator import Generator
from src.generation.hallucination import HallucinationGuard
from src.observability.metrics import RAGMetrics
from src.config import settings


@dataclass
class RAGResult:
    """Result from RAG pipeline execution."""
    
    answer: str
    sources: List[dict]
    confidence: float
    rewrite_count: int
    latency_ms: float
    hallucination_flags: List[str] = field(default_factory=list)
    final_query: str = ""


class AdaptiveRAGPipeline:
    """
    Self-correcting RAG pipeline with hybrid retrieval and LLM-as-judge scoring.
    
    Pipeline flow:
    1. Hybrid retrieval (dense + sparse with RRF fusion)
    2. LLM-as-judge scoring
    3. Query rewriting if confidence is low (max 2 attempts)
    4. Answer generation
    5. Hallucination guard
    """
    
    def __init__(self):
        """Initialize all pipeline components."""
        self.dense = DenseRetriever()
        self.sparse = SparseRetriever()
        self.judge = FastJudge()  # Use fast judge
        self.rewriter = QueryRewriter()
        self.generator = Generator()
        self.hallucination_guard = HallucinationGuard()
        self.metrics = RAGMetrics()
    
    async def query(self, user_query: str, top_k: int = None) -> RAGResult:
        """
        Execute the full adaptive RAG pipeline.
        
        Args:
            user_query: User's question
            top_k: Number of final chunks to use (default from settings)
            
        Returns:
            RAGResult with answer and metadata
        """
        start = time.time()
        
        if top_k is None:
            top_k = settings.top_k_final
        
        current_query = user_query
        rewrite_count = 0
        best_chunks = []
        best_confidence = 0.0
        
        # Self-correcting retrieval loop
        for attempt in range(settings.max_rewrite_attempts + 1):
            # Step 1: Hybrid retrieval
            dense_results = self.dense.retrieve(
                current_query, 
                top_k=settings.top_k_retrieval
            )
            sparse_results = self.sparse.retrieve(
                current_query, 
                top_k=settings.top_k_retrieval
            )
            
            print(f"[DEBUG] Attempt {attempt}: Dense={len(dense_results)}, Sparse={len(sparse_results)}")
            
            # Fuse results
            chunks = reciprocal_rank_fusion(
                dense_results, 
                sparse_results, 
                top_k=top_k
            )
            
            print(f"[DEBUG] Fused chunks: {len(chunks)}")
            
            # Step 2: Score confidence with LLM-as-judge
            confidence, scored_chunks = await self.judge.score(
                query=current_query,
                chunks=chunks,
            )
            
            self.metrics.record_retrieval_confidence(confidence, attempt)
            
            # Check if confidence is acceptable or max attempts reached
            if confidence >= settings.confidence_threshold or \
               attempt == settings.max_rewrite_attempts:
                best_chunks = scored_chunks
                best_confidence = confidence
                break
            
            # Step 3: Rewrite query and retry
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
        
        if flags:
            self.metrics.flag_hallucination()
        
        # Calculate latency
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
