"""LLM-as-Judge for scoring retrieval quality."""

import json
from typing import List, Tuple
from openai import OpenAI
from src.config import settings


JUDGE_SYSTEM_PROMPT = """You are a retrieval quality evaluator.
Given a user query and a retrieved text chunk, rate how relevant and useful
this chunk is for answering the query.

Return ONLY a JSON object with:
- "score": float between 0.0 and 1.0
- "reason": one-sentence explanation
- "is_on_topic": boolean

Scoring guide:
- 0.8-1.0: Directly answers the query with specific details
- 0.6-0.8: Highly relevant and useful for answering
- 0.4-0.6: Relevant and contains useful information
- 0.2-0.4: Somewhat related but not directly useful
- 0.0-0.2: Not relevant to the query"""


class LLMJudge:
    """
    LLM-based judge for evaluating retrieval quality.
    """
    
    def __init__(self):
        """Initialize LLM judge with NVIDIA API."""
        self.client = OpenAI(
            api_key=settings.nvidia_api_key,
            base_url=settings.nvidia_base_url
        )
        self.model = settings.nvidia_llm_model
    
    async def score_chunk(self, query: str, chunk: dict) -> Tuple[float, str]:
        """
        Score a single chunk's relevance to the query.
        
        Args:
            query: User query
            chunk: Chunk dictionary
            
        Returns:
            Tuple of (score, reason)
        """
        prompt = f"""Query: {query}

Retrieved Chunk:
{chunk['text']}

Rate this chunk's relevance to the query."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.1,
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Try to parse JSON
            result = json.loads(result_text)
            return float(result.get("score", 0.0)), result.get("reason", "")
            
        except (json.JSONDecodeError, KeyError, Exception) as e:
            print(f"Judge scoring error: {e}")
            return 0.0, "Parse error"
    
    async def score(
        self, 
        query: str, 
        chunks: List[dict]
    ) -> Tuple[float, List[dict]]:
        """
        Score all chunks and return aggregate confidence.
        
        Args:
            query: User query
            chunks: List of chunk dictionaries
            
        Returns:
            Tuple of (aggregate_confidence, scored_chunks)
        """
        if not chunks:
            return 0.0, []
        
        scored = []
        for chunk in chunks:
            score, reason = await self.score_chunk(query, chunk)
            scored.append({
                **chunk,
                "judge_score": score,
                "judge_reason": reason
            })
        
        # Sort by score
        sorted_chunks = sorted(
            scored, 
            key=lambda c: c["judge_score"], 
            reverse=True
        )
        
        # Calculate weighted aggregate confidence
        # Top chunks count more: weights = [1, 0.5, 0.33, 0.25, ...]
        weights = [1 / (i + 1) for i in range(len(sorted_chunks))]
        total_weight = sum(weights)
        
        aggregate_confidence = sum(
            c["judge_score"] * w 
            for c, w in zip(sorted_chunks, weights)
        ) / total_weight
        
        # Filter out clearly irrelevant chunks (score < 0.3)
        filtered = [c for c in sorted_chunks if c["judge_score"] > 0.25]
        
        return round(aggregate_confidence, 3), filtered
