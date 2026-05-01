"""Debug script to check what's stored in Valkey."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.embedder import Embedder
from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever


def main():
    print("🔍 Checking storage...")
    
    # Check embedder
    embedder = Embedder()
    chunks = embedder.get_all_chunks()
    print(f"\n📦 Total chunks in Valkey: {len(chunks)}")
    
    if chunks:
        print(f"\n📄 Sample chunk:")
        sample = chunks[0]
        print(f"  ID: {sample.get('id', 'N/A')}")
        print(f"  Text preview: {sample.get('text', '')[:100]}...")
        print(f"  Has embedding: {len(sample.get('embedding', [])) > 0}")
        print(f"  Embedding dimension: {len(sample.get('embedding', []))}")
    
    # Test dense retrieval
    print(f"\n🔍 Testing dense retrieval...")
    dense = DenseRetriever()
    results = dense.retrieve("machine learning", top_k=5)
    print(f"  Dense results: {len(results)}")
    if results:
        for i, (chunk, score) in enumerate(results[:3], 1):
            print(f"  [{i}] Score: {score:.3f} | {chunk.get('text', '')[:80]}...")
    
    # Test sparse retrieval
    print(f"\n🔍 Testing sparse retrieval...")
    sparse = SparseRetriever()
    results = sparse.retrieve("machine learning", top_k=5)
    print(f"  Sparse results: {len(results)}")
    if results:
        for i, (chunk, score) in enumerate(results[:3], 1):
            print(f"  [{i}] Score: {score:.3f} | {chunk.get('text', '')[:80]}...")
    
    print("\n✅ Debug complete!")


if __name__ == "__main__":
    main()
