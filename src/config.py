"""Configuration management using pydantic-settings."""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # NVIDIA API Configuration
    nvidia_api_key: str = Field(..., alias="NVIDIA_API_KEY")
    nvidia_base_url: str = Field(
        default="https://integrate.api.nvidia.com/v1",
        alias="NVIDIA_BASE_URL"
    )
    
    # Model Configuration
    nvidia_llm_model: str = Field(
        default="nvidia/nemotron-mini-4b-instruct",
        alias="NVIDIA_LLM_MODEL"
    )
    nvidia_embedding_model: str = Field(
        default="nvidia/llama-nemotron-embed-1b-v2",
        alias="NVIDIA_EMBEDDING_MODEL"
    )
    nvidia_reranker_model: str = Field(
        default="nvidia/llama-nemotron-rerank-1b-v2",
        alias="NVIDIA_RERANKER_MODEL"
    )
    
    # Valkey Configuration
    valkey_host: str = Field(default="localhost", alias="VALKEY_HOST")
    valkey_port: int = Field(default=6379, alias="VALKEY_PORT")
    valkey_db: int = Field(default=0, alias="VALKEY_DB")
    valkey_password: str = Field(default="", alias="VALKEY_PASSWORD")
    
    # RAG Configuration
    confidence_threshold: float = Field(default=0.65, alias="CONFIDENCE_THRESHOLD")
    max_rewrite_attempts: int = Field(default=2, alias="MAX_REWRITE_ATTEMPTS")
    chunk_size: int = Field(default=512, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=64, alias="CHUNK_OVERLAP")
    top_k_retrieval: int = Field(default=10, alias="TOP_K_RETRIEVAL")
    top_k_final: int = Field(default=5, alias="TOP_K_FINAL")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
