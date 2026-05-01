"""Query rewriting strategies for improving retrieval."""

from typing import List
from openai import OpenAI
from src.config import settings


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
    """
    Query rewriter for improving retrieval through reformulation.
    """
    
    def __init__(self):
        """Initialize query rewriter with NVIDIA API."""
        self.client = OpenAI(
            api_key=settings.nvidia_api_key,
            base_url=settings.nvidia_base_url
        )
        self.model = settings.nvidia_llm_model
    
    async def rewrite(
        self,
        original_query: str,
        failed_query: str,
        retrieved_chunks: List[dict],
        attempt: int,
    ) -> str:
        """
        Rewrite query based on failed retrieval attempt.
        
        Args:
            original_query: Original user query
            failed_query: Query that failed to retrieve good results
            retrieved_chunks: Chunks that were retrieved (poorly)
            attempt: Rewrite attempt number (0-indexed)
            
        Returns:
            Rewritten query string
        """
        # Select strategy based on attempt
        strategy = REWRITE_STRATEGIES[
            min(attempt, len(REWRITE_STRATEGIES) - 1)
        ]
        
        # Give context about what was retrieved
        chunk_preview = "\n".join(
            f"- {c['text'][:120]}..." 
            for c in retrieved_chunks[:3]
        )
        
        prompt = f"""Original query: {original_query}
Current query: {failed_query}

What was retrieved (low relevance):
{chunk_preview}

{strategy}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7,
            )
            
            rewritten = response.choices[0].message.content.strip()
            # Remove quotes if present
            rewritten = rewritten.strip('"').strip("'")
            
            return rewritten
            
        except Exception as e:
            print(f"Query rewriting error: {e}")
            # Fallback: return original query
            return original_query
