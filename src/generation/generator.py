"""Answer generation using LLM with retrieved context."""

from typing import List
from openai import OpenAI
from src.config import settings


SYSTEM_PROMPT = """You are a precise question-answering assistant.
Answer the user's question using ONLY the provided context chunks.
If the context doesn't contain enough information, say so clearly.
Cite which chunk supports each claim using [Chunk N] notation."""


class Generator:
    """
    Answer generator using LLM with retrieved context.
    """
    
    def __init__(self):
        """Initialize generator with NVIDIA API."""
        self.client = OpenAI(
            api_key=settings.nvidia_api_key,
            base_url=settings.nvidia_base_url
        )
        self.model = settings.nvidia_llm_model
    
    async def generate(self, query: str, chunks: List[dict]) -> str:
        """
        Generate answer based on query and retrieved chunks.
        
        Args:
            query: User query
            chunks: Retrieved and scored chunks
            
        Returns:
            Generated answer string
        """
        if not chunks:
            return "I don't have enough context to answer this question."
        
        # Build context from chunks
        context = "\n\n".join(
            f"[Chunk {i+1}]\n{c['text']}"
            for i, c in enumerate(chunks)
        )
        
        prompt = f"""Context:
{context}

Question: {query}

Answer based strictly on the context above:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,  # Reduced from 1000
                temperature=0.3,
            )
            
            answer = response.choices[0].message.content.strip()
            return answer
            
        except Exception as e:
            print(f"Generation error: {e}")
            return f"Error generating answer: {str(e)}"
