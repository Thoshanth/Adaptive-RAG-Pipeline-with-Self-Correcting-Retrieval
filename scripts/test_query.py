"""Script to test the RAG pipeline with sample queries."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline.rag import AdaptiveRAGPipeline


async def test_query(pipeline: AdaptiveRAGPipeline, query: str):
    """Test a single query."""
    print(f"\n{'='*80}")
    print(f"Query: {query}")
    print('='*80)
    
    result = await pipeline.query(query)
    
    print(f"\n📊 Metadata:")
    print(f"  Confidence: {result.confidence:.3f}")
    print(f"  Rewrites: {result.rewrite_count}")
    print(f"  Latency: {result.latency_ms:.2f}ms")
    print(f"  Final Query: {result.final_query}")
    print(f"  Grounded: {'✓' if not result.hallucination_flags else '✗'}")
    
    if result.hallucination_flags:
        print(f"\n⚠️  Hallucination Flags:")
        for flag in result.hallucination_flags:
            print(f"    - {flag}")
    
    print(f"\n💬 Answer:")
    print(f"  {result.answer}")
    
    print(f"\n📚 Sources ({len(result.sources)}):")
    for i, source in enumerate(result.sources, 1):
        score = source.get('judge_score', 0)
        text_preview = source['text'][:100] + "..."
        print(f"  [{i}] Score: {score:.3f} | {text_preview}")


async def main():
    """Run test queries."""
    print("🚀 Initializing RAG Pipeline...")
    pipeline = AdaptiveRAGPipeline()
    
    # Test queries
    queries = [
        "What is artificial intelligence?",
        "Explain machine learning types",
        "What are the applications of AI in healthcare?",
        "How does reinforcement learning work?",
        "What is the difference between supervised and unsupervised learning?",
    ]
    
    for query in queries:
        await test_query(pipeline, query)
        await asyncio.sleep(1)  # Rate limiting
    
    print(f"\n{'='*80}")
    print("✅ All queries completed!")
    print('='*80)


if __name__ == "__main__":
    asyncio.run(main())
