"""Dense retrieval using vector similarity search."""

import numpy as np
from typing import List, Tuple
from openai import OpenAI
import json
from src.config import settings
from src.storage_fallback import get_storage_client


class DenseRetriever:
    """
    Dense retrieval using NVIDIA embeddings and cosine similarity.
    """
    
    def __init__(self):
        """Initialize dense retriever with NVIDIA API and Valkey."""
        self.client = OpenAI(
            api_key=settings.nvidia_api_key,
            base_url=settings.nvidia_base_url
        )
        
        # Use fallback storage if Redis/Valkey not available
        self.redis_client = get_storage_client(
            host=settings.valkey_host,
            port=settings.valkey_port,
            db=settings.valkey_db,
            password=settings.valkey_password
        )
        
        self.embedding_model = settings.nvidia_embedding_model
        self.collection_name = "rag_chunks"
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for query.
        
        Args:
            query: Search query
            
        Returns:
            Query embedding vector
        """
        response = self.client.embeddings.create(
            input=query,
            model=self.embedding_model,
            encoding_format="float",
            extra_body={"input_type": "query", "truncate": "END"}
        )
        return response.data[0].embedding
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity score
        """
        vec1_np = np.array(vec1)
        vec2_np = np.array(vec2)
        
        dot_product = np.dot(vec1_np, vec2_np)
        norm1 = np.linalg.norm(vec1_np)
        norm2 = np.linalg.norm(vec2_np)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[dict, float]]:
        """
        Retrieve top-k most similar chunks using dense vector search.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of (chunk_dict, similarity_score) tuples
        """
        # Generate query embedding
        query_embedding = self.embed_query(query)
        
        # Get all chunks
        chunk_ids = self.redis_client.smembers(f"{self.collection_name}:index")
        
        if not chunk_ids:
            return []
        
        # Calculate similarities
        results = []
        for chunk_id in chunk_ids:
            chunk_id_str = chunk_id.decode('utf-8') if isinstance(chunk_id, bytes) else chunk_id
            chunk_key = f"{self.collection_name}:{chunk_id_str}"
            chunk_data = self.redis_client.get(chunk_key)
            
            if chunk_data:
                chunk = json.loads(chunk_data)
                chunk_embedding = chunk.get("embedding", [])
                
                if chunk_embedding:
                    similarity = self.cosine_similarity(query_embedding, chunk_embedding)
                    results.append((chunk, similarity))
        
        # Sort by similarity and return top-k
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
