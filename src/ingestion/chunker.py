"""Document chunking with hybrid strategy."""

from dataclasses import dataclass, field
from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from src.config import settings


@dataclass
class Chunk:
    """Represents a text chunk with metadata."""
    
    id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: List[float] = field(default_factory=list)


class HybridChunker:
    """
    Hybrid chunking strategy combining recursive splitting with semantic coherence.
    """
    
    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
        semantic_threshold: float = 0.75,
    ):
        """
        Initialize the chunker.
        
        Args:
            chunk_size: Maximum chunk size in characters
            chunk_overlap: Overlap between chunks
            semantic_threshold: Threshold for semantic similarity (not used yet)
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.semantic_threshold = semantic_threshold
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )
    
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """
        Split text into chunks with metadata.
        
        Args:
            text: Input text to chunk
            metadata: Metadata to attach to chunks
            
        Returns:
            List of Chunk objects
        """
        if metadata is None:
            metadata = {}
        
        # Step 1: Recursive splitting
        raw_chunks = self.splitter.split_text(text)
        
        # Step 2: Merge small chunks for better coherence
        merged = self._merge_small_chunks(raw_chunks, min_chars=100)
        
        # Step 3: Create Chunk objects
        chunks = []
        source = metadata.get('source', 'doc')
        
        for i, chunk_text in enumerate(merged):
            chunk = Chunk(
                id=f"{source}_{i}",
                text=chunk_text,
                metadata={
                    **metadata,
                    "chunk_index": i,
                    "chunk_size": len(chunk_text),
                }
            )
            chunks.append(chunk)
        
        return chunks
    
    def _merge_small_chunks(self, chunks: List[str], min_chars: int) -> List[str]:
        """
        Merge chunks that are too small to maintain semantic coherence.
        
        Args:
            chunks: List of text chunks
            min_chars: Minimum chunk size
            
        Returns:
            List of merged chunks
        """
        if not chunks:
            return []
        
        result = []
        buffer = ""
        
        for chunk in chunks:
            if len(chunk) < min_chars:
                buffer += " " + chunk
            else:
                if buffer:
                    result.append(buffer.strip())
                    buffer = ""
                result.append(chunk)
        
        # Add remaining buffer
        if buffer:
            result.append(buffer.strip())
        
        return result
