"""Embedding generation and storage using NVIDIA API and Valkey."""

import json
import hashlib
from typing import List
from openai import OpenAI
from src.config import settings
from src.ingestion.chunker import Chunk
from src.storage_fallback import get_storage_client


class Embedder:
    """
    Handles embedding generation using NVIDIA API and storage in Valkey.
    """
    
    def __init__(self):
        """Initialize embedder with NVIDIA API client and Valkey connection."""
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
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text using NVIDIA API.
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector
        """
        response = self.client.embeddings.create(
            input=text,
            model=self.embedding_model,
            encoding_format="float",
            extra_body={"input_type": "passage", "truncate": "END"}
        )
        return response.data[0].embedding
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        # Process in batches to avoid API limits
        batch_size = 32
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = self.client.embeddings.create(
                input=batch,
                model=self.embedding_model,
                encoding_format="float",
                extra_body={"input_type": "passage", "truncate": "END"}
            )
            embeddings.extend([item.embedding for item in response.data])
        
        return embeddings
    
    def embed_and_store(self, chunks: List[Chunk]) -> int:
        """
        Generate embeddings for chunks and store in Valkey.
        
        Args:
            chunks: List of Chunk objects
            
        Returns:
            Number of chunks stored
        """
        if not chunks:
            return 0
        
        # Generate embeddings
        texts = [chunk.text for chunk in chunks]
        embeddings = self.embed_batch(texts)
        
        # Store in Valkey
        pipe = self.redis_client.pipeline()
        
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding
            
            # Create unique key
            chunk_key = f"{self.collection_name}:{chunk.id}"
            
            # Store chunk data as JSON
            chunk_data = {
                "id": chunk.id,
                "text": chunk.text,
                "metadata": chunk.metadata,
                "embedding": embedding
            }
            
            pipe.set(chunk_key, json.dumps(chunk_data))
            
            # Add to index set
            pipe.sadd(f"{self.collection_name}:index", chunk.id)
        
        pipe.execute()
        
        return len(chunks)
    
    def get_chunk(self, chunk_id: str) -> dict:
        """
        Retrieve a chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            Chunk data dictionary
        """
        chunk_key = f"{self.collection_name}:{chunk_id}"
        data = self.redis_client.get(chunk_key)
        
        if data:
            return json.loads(data)
        return None
    
    def get_all_chunks(self) -> List[dict]:
        """
        Retrieve all chunks from the collection.
        
        Returns:
            List of chunk dictionaries
        """
        chunk_ids = self.redis_client.smembers(f"{self.collection_name}:index")
        chunks = []
        
        for chunk_id in chunk_ids:
            chunk_id_str = chunk_id.decode('utf-8') if isinstance(chunk_id, bytes) else chunk_id
            chunk = self.get_chunk(chunk_id_str)
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def clear_collection(self):
        """Clear all chunks from the collection."""
        chunk_ids = self.redis_client.smembers(f"{self.collection_name}:index")
        
        if chunk_ids:
            pipe = self.redis_client.pipeline()
            for chunk_id in chunk_ids:
                chunk_id_str = chunk_id.decode('utf-8') if isinstance(chunk_id, bytes) else chunk_id
                pipe.delete(f"{self.collection_name}:{chunk_id_str}")
            pipe.delete(f"{self.collection_name}:index")
            pipe.execute()
