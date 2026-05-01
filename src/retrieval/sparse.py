"""Sparse retrieval using BM25 algorithm."""

from rank_bm25 import BM25Okapi
from typing import List, Tuple
import pickle
import os
import json
from src.config import settings
from src.storage_fallback import get_storage_client


class SparseRetriever:
    """
    Sparse retrieval using BM25 algorithm for keyword-based search.
    """
    
    def __init__(self, index_path: str = "bm25_index.pkl"):
        """
        Initialize sparse retriever.
        
        Args:
            index_path: Path to save/load BM25 index
        """
        self.index_path = index_path
        self.bm25 = None
        self.corpus_chunks = []
        
        # Use fallback storage if Redis/Valkey not available
        self.redis_client = get_storage_client(
            host=settings.valkey_host,
            port=settings.valkey_port,
            db=settings.valkey_db,
            password=settings.valkey_password
        )
        
        self.collection_name = "rag_chunks"
        
        # Try to load existing index
        if os.path.exists(index_path):
            self._load_index()
        else:
            # Build index from Valkey
            self._build_from_valkey()
    
    def _build_from_valkey(self):
        """Build BM25 index from chunks stored in Valkey."""
        chunk_ids = self.redis_client.smembers(f"{self.collection_name}:index")
        
        if not chunk_ids:
            return
        
        chunks = []
        for chunk_id in chunk_ids:
            chunk_id_str = chunk_id.decode('utf-8') if isinstance(chunk_id, bytes) else chunk_id
            chunk_key = f"{self.collection_name}:{chunk_id_str}"
            chunk_data = self.redis_client.get(chunk_key)
            
            if chunk_data:
                chunk = json.loads(chunk_data)
                chunks.append(chunk)
        
        if chunks:
            self.build_index(chunks)
    
    def build_index(self, chunks: List[dict]):
        """
        Build BM25 index from chunk list.
        
        Args:
            chunks: List of chunk dictionaries
        """
        self.corpus_chunks = chunks
        
        # Tokenize corpus
        tokenized_corpus = [
            chunk["text"].lower().split() 
            for chunk in chunks
        ]
        
        # Build BM25 index
        self.bm25 = BM25Okapi(tokenized_corpus)
        
        # Save index
        self._save_index()
    
    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[dict, float]]:
        """
        Retrieve top-k most relevant chunks using BM25.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of (chunk_dict, bm25_score) tuples
        """
        if not self.bm25 or not self.corpus_chunks:
            # Try to rebuild from Valkey
            self._build_from_valkey()
            
            if not self.bm25:
                return []
        
        # Tokenize query
        tokenized_query = query.lower().split()
        
        # Get BM25 scores
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = sorted(
            range(len(scores)), 
            key=lambda i: scores[i], 
            reverse=True
        )[:top_k]
        
        # Return chunks with scores
        results = [
            (self.corpus_chunks[i], float(scores[i]))
            for i in top_indices
        ]
        
        return results
    
    def _save_index(self):
        """Save BM25 index to disk."""
        with open(self.index_path, "wb") as f:
            pickle.dump({
                "bm25": self.bm25,
                "chunks": self.corpus_chunks
            }, f)
    
    def _load_index(self):
        """Load BM25 index from disk."""
        try:
            with open(self.index_path, "rb") as f:
                data = pickle.load(f)
                self.bm25 = data["bm25"]
                self.corpus_chunks = data["chunks"]
        except Exception as e:
            print(f"Failed to load BM25 index: {e}")
            self.bm25 = None
            self.corpus_chunks = []
    
    def rebuild_index(self):
        """Rebuild BM25 index from Valkey."""
        self._build_from_valkey()
