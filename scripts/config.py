"""
Local Cognitive Architecture - Configuration
Centralized config for all system components.
"""
import os
from pydantic import BaseModel, Field
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class DatabaseConfig(BaseModel):
    # FalkorDB (Graph)
    falkor_host: str = Field(default="localhost")
    falkor_port: int = Field(default=6379)
    falkor_password: str = Field(default="localpass")
    falkor_graph_name: str = Field(default="intelligence_graph")

    # Qdrant (Vector)
    qdrant_host: str = Field(default="localhost")
    qdrant_port: int = Field(default=6333)
    qdrant_collection: str = Field(default="document_chunks")
    vector_size: int = Field(default=384)  # all-MiniLM-L6-v2

class LLMConfig(BaseModel):
    # Primary reasoning model (vLLM/Ollama/OpenAI-compatible)
    api_base: str = Field(default="http://localhost:11434/v1")  # Ollama default
    api_key: str = Field(default="ollama")
    model_name: str = Field(default="llama3.1:8b")  # Default local model

    # Embedding model
    embed_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    embed_api_base: Optional[str] = Field(default=None)

    # Context windows
    max_context: int = Field(default=8192)
    temperature: float = Field(default=0.1)
    request_timeout: int = Field(default=600)
    analyze_max_tokens: int = Field(default=768)
    query_context_chars: int = Field(default=6000)

class IngestionConfig(BaseModel):
    chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=128)
    supported_extensions: tuple = Field(default=(".txt", ".pdf", ".md", ".docx", ".html"))
    source_dir: str = Field(default="./source_documents")

class AgentConfig(BaseModel):
    max_iterations: int = Field(default=5)
    enable_self_correction: bool = Field(default=True)
    parallel_agents: int = Field(default=3)
    confidence_threshold: float = Field(default=0.85)

class SystemConfig(BaseModel):
    db: DatabaseConfig = Field(default_factory=DatabaseConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    ingestion: IngestionConfig = Field(default_factory=IngestionConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    debug: bool = Field(default=False)

# Global config instance
CONFIG = SystemConfig()
