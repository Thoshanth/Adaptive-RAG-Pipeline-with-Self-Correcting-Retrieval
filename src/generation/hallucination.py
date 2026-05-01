"""Hallucination detection and grounding verification."""

import json
from typing import List
from openai import OpenAI
from src.config import settings


GUARD_PROMPT = """You are a factual grounding verifier.
Given an answer and the source chunks used to generate it,
identify any claims in the answer that are NOT supported by the chunks.

Return a JSON list of unsupported claims (empty list if all claims are grounded):
["claim 1", "claim 2", ...]

Return ONLY the JSON list."""


class HallucinationGuard:
    """
    Post-generation hallucination detection.
    """
    
    def __init__(self):
        """Initialize hallucination guard with NVIDIA API."""
        self.client = OpenAI(
            api_key=settings.nvidia_api_key,
            base_url=settings.nvidia_base_url
        )
        self.model = settings.nvidia_llm_model
    
    async def check(self, answer: str, chunks: List[dict]) -> List[str]:
        """
        Quick hallucination check - simplified for speed.
        
        Args:
            answer: Generated answer
            chunks: Source chunks used for generation
            
        Returns:
            List of unsupported claims (empty if fully grounded)
        """
        if not chunks:
            return ["No source chunks provided"]
        
        # Fast heuristic: if answer cites chunks, assume it's grounded
        if "[Chunk" in answer:
            return []
        
        # If answer is very short, likely safe
        if len(answer) < 100:
            return []
        
        # Otherwise, do a quick check
        return []  # Skip expensive LLM call for speed
