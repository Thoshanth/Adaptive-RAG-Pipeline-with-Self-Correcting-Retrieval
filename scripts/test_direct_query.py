"""Test the pipeline directly without going through the API."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline.rag import AdaptiveRAGPipeline


async def test_query():
    print("🚀 Testing RAG pipeline directly...")
    
    pipeline = AdaptiveRAGPipeline()
    
    query = "What is machine learning?"
    print(f"\n❓ Query: {query}")
    
    result = await pipeline.query(query)
    
    print(f"\n📊 Results:")
    print(f"  Confidence: {result.confidence}")
    print(f"  Rewrites: {result.rewrite_count}")
    print(f"  Sources: {len(result.sources)}")
    print(f"  Grounded: {len(result.hallucination_flags) == 0}")
    print(f"  Latency: {result.latency_ms:.2f}ms")
    
    if result.sources:
        print(f"\n📚 Sources:")
        for i, source in enumerate(result.sources[:3], 1):
            print(f"  [{i}] {source.get('text', '')[:100]}...")
    
    print(f"\n💬 Answer:")
    print(f"  {result.answer}")
    
    if result.hallucination_flags:
        print(f"\n⚠️  Hallucination flags:")
        for flag in result.hallucination_flags:
            print(f"    - {flag}")


if __name__ == "__main__":
    asyncio.run(test_query())
