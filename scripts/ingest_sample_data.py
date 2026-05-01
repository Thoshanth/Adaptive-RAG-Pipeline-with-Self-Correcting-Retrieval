"""Script to ingest sample documents into the RAG system."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.loader import load_document
from src.ingestion.chunker import HybridChunker
from src.ingestion.embedder import Embedder
from src.retrieval.sparse import SparseRetriever


async def ingest_document(file_path: str, source_name: str):
    """Ingest a single document."""
    print(f"\n📄 Ingesting: {file_path}")
    
    try:
        # Load document
        text = load_document(file_path)
        print(f"✓ Loaded {len(text)} characters")
        
        # Chunk document
        chunker = HybridChunker()
        chunks = chunker.chunk(text, metadata={"source": source_name})
        print(f"✓ Created {len(chunks)} chunks")
        
        # Embed and store
        embedder = Embedder()
        count = embedder.embed_and_store(chunks)
        print(f"✓ Stored {count} chunks with embeddings")
        
        return count
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return 0


async def main():
    """Ingest all sample documents."""
    print("🚀 Starting document ingestion...")
    
    # Define documents to ingest
    documents = [
        ("data/sample_ai.txt", "ai_overview"),
        ("data/sample_ml.txt", "ml_fundamentals"),
    ]
    
    total_chunks = 0
    
    for file_path, source_name in documents:
        count = await ingest_document(file_path, source_name)
        total_chunks += count
    
    # Rebuild BM25 index
    print("\n🔨 Rebuilding BM25 index...")
    sparse_retriever = SparseRetriever()
    sparse_retriever.rebuild_index()
    print("✓ BM25 index rebuilt")
    
    print(f"\n✅ Ingestion complete! Total chunks: {total_chunks}")
    print("\nYou can now query the system:")
    print("  curl -X POST http://localhost:8000/query \\")
    print("    -H 'Content-Type: application/json' \\")
    print("    -d '{\"query\": \"What is machine learning?\"}'")


if __name__ == "__main__":
    asyncio.run(main())
