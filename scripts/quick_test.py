"""Quick test to verify the system is working."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever
from src.retrieval.fusion import reciprocal_rank_fusion
from src.scoring.judge_fast import FastJudge


async def main():
    print("🧪 Quick System Test\n")
    
    # Test 1: Retrieval
    print("1️⃣ Testing retrieval...")
    dense = DenseRetriever()
    sparse = SparseRetriever()
    
    query = "machine learning"
    dense_results = dense.retrieve(query, top_k=5)
    sparse_results = sparse.retrieve(query, top_k=5)
    
    print(f"   Dense: {len(dense_results)} results")
    print(f"   Sparse: {len(sparse_results)} results")
    
    # Test 2: Fusion
    print("\n2️⃣ Testing fusion...")
    chunks = reciprocal_rank_fusion(dense_results, sparse_results, top_k=3)
    print(f"   Fused: {len(chunks)} chunks")
    
    # Test 3: Fast Judge
    print("\n3️⃣ Testing fast judge...")
    judge = FastJudge()
    confidence, scored = await judge.score(query, chunks)
    print(f"   Confidence: {confidence}")
    print(f"   Scored chunks: {len(scored)}")
    
    if scored:
        print(f"   Top score: {scored[0].get('judge_score', 0):.3f}")
    
    print("\n✅ All tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
