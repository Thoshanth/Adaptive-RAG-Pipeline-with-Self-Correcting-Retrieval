"""Reciprocal Rank Fusion for combining retrieval results."""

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
    Merge dense and sparse retrieval results using Reciprocal Rank Fusion.
    
    RRF formula: score = Σ weight / (k + rank)
    
    This method is effective because it:
    - Doesn't require score normalization
    - Handles different score scales naturally
    - Emphasizes top-ranked results
    
    Args:
        dense_results: Results from dense retrieval [(chunk, score), ...]
        sparse_results: Results from sparse retrieval [(chunk, score), ...]
        k: RRF constant (typically 60)
        top_k: Number of final results to return
        dense_weight: Weight for dense retrieval
        sparse_weight: Weight for sparse retrieval
        
    Returns:
        List of merged chunk dictionaries with RRF scores
    """
    scores: Dict[str, float] = {}
    chunks: Dict[str, dict] = {}
    
    def _update_scores(results: List[Tuple[dict, float]], weight: float):
        """Update RRF scores for a result list."""
        for rank, (chunk, _) in enumerate(results, start=1):
            # Use chunk ID or text snippet as unique identifier
            chunk_id = chunk.get("id", chunk.get("text", "")[:50])
            
            # Calculate RRF score
            rrf_score = weight / (k + rank)
            
            # Accumulate scores
            scores[chunk_id] = scores.get(chunk_id, 0.0) + rrf_score
            
            # Store chunk (will be overwritten if duplicate, which is fine)
            chunks[chunk_id] = chunk
    
    # Process both result sets
    _update_scores(dense_results, dense_weight)
    _update_scores(sparse_results, sparse_weight)
    
    # Sort by RRF score
    sorted_ids = sorted(scores.keys(), key=lambda cid: scores[cid], reverse=True)
    
    # Return top-k with RRF scores attached
    return [
        {
            **chunks[cid],
            "rrf_score": scores[cid]
        }
        for cid in sorted_ids[:top_k]
    ]
