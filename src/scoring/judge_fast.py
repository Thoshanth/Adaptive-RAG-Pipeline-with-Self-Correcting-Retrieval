"""Fast heuristic-based scoring (no LLM calls)."""

from typing import List, Tuple


class FastJudge:
    """
    Fast heuristic-based judge that doesn't use LLM calls.
    Uses retrieval scores as a proxy for relevance.
    """
    
    def __init__(self):
        """Initialize fast judge."""
        pass
    
    async def score(
        self, 
        query: str, 
        chunks: List[dict]
    ) -> Tuple[float, List[dict]]:
        """
        Score chunks using heuristic based on retrieval scores.
        
        Args:
            query: User query
            chunks: List of chunk dictionaries
            
        Returns:
            Tuple of (aggregate_confidence, scored_chunks)
        """
        if not chunks:
            return 0.0, []
        
        # Fast heuristic scoring based on RRF scores
        scored = []
        for chunk in chunks:
            # Use RRF score as a proxy for relevance
            rrf_score = chunk.get('rrf_score', 0.0)
            # Normalize to 0-1 range (RRF scores are typically 0.001-0.02)
            normalized_score = min(rrf_score * 50, 1.0)  # Scale up
            
            scored.append({
                **chunk,
                "judge_score": normalized_score,
                "judge_reason": "Heuristic scoring based on retrieval rank"
            })
        
        # Sort by score
        sorted_chunks = sorted(
            scored, 
            key=lambda c: c["judge_score"], 
            reverse=True
        )
        
        # Calculate weighted aggregate confidence
        weights = [1 / (i + 1) for i in range(len(sorted_chunks))]
        total_weight = sum(weights)
        
        aggregate_confidence = sum(
            c["judge_score"] * w 
            for c, w in zip(sorted_chunks, weights)
        ) / total_weight
        
        # Keep all chunks (no filtering for speed)
        return round(aggregate_confidence, 3), sorted_chunks
