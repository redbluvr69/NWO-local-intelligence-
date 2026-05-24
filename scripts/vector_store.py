"""
Local Cognitive Architecture - Vector Store
Qdrant wrapper for semantic document chunk retrieval.
"""
import uuid
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from scripts.config import CONFIG

class VectorStore:
    """Manages document embeddings in Qdrant."""

    def __init__(self):
        self.config = CONFIG.db
        self.client = QdrantClient(
            host=self.config.qdrant_host,
            port=self.config.qdrant_port
        )
        self.embedder = SentenceTransformer(CONFIG.llm.embed_model)
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if it doesn't exist."""
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.config.qdrant_collection not in collection_names:
            self.client.create_collection(
                collection_name=self.config.qdrant_collection,
                vectors_config=VectorParams(
                    size=self.config.vector_size,
                    distance=Distance.COSINE
                )
            )
            print(f"[VectorStore] Created collection: {self.config.qdrant_collection}")

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding vector for text."""
        return self.embedder.encode(text, normalize_embeddings=True).tolist()

    def add_chunks(self, chunks: List[Dict[str, Any]], source_id: str):
        """Add document chunks to vector store."""
        points = []
        for chunk in chunks:
            chunk_id = str(uuid.uuid4())
            vector = self.embed_text(chunk["text"])

            points.append(PointStruct(
                id=chunk_id,
                vector=vector,
                payload={
                    "text": chunk["text"],
                    "source_id": source_id,
                    "chunk_index": chunk.get("index", 0),
                    "metadata": chunk.get("metadata", {})
                }
            ))

        self.client.upsert(
            collection_name=self.config.qdrant_collection,
            points=points
        )
        return len(points)

    def search(self, query: str, limit: int = 10, filter_conditions: Dict = None) -> List[Dict]:
        """Semantic search over document chunks using Qdrant 1.18+ API."""
        query_vector = self.embed_text(query)

        try:
            # Try Qdrant 1.18+ API (query_points)
            from qdrant_client.models import SearchRequest
            results = self.client.query_points(
                collection_name=self.config.qdrant_collection,
                query=query_vector,
                limit=limit,
                query_filter=filter_conditions
            ).points
        except (AttributeError, ImportError):
            # Fallback to older API (search)
            results = self.client.search(
                collection_name=self.config.qdrant_collection,
                query_vector=query_vector,
                limit=limit,
                query_filter=filter_conditions
            )

        return [{
            "id": r.id,
            "score": r.score,
            "text": r.payload["text"],
            "source_id": r.payload["source_id"],
            "metadata": r.payload.get("metadata", {})
        } for r in results]

    def get_by_source(self, source_id: str) -> List[Dict]:
        """Retrieve all chunks for a specific source document."""
        try:
            # Try Qdrant 1.18+ API
            from qdrant_client.models import Filter, FieldCondition, MatchValue
            filter_obj = Filter(
                must=[FieldCondition(key="source_id", match=MatchValue(value=source_id))]
            )
            results = self.client.scroll(
                collection_name=self.config.qdrant_collection,
                scroll_filter=filter_obj,
                limit=1000
            )
            points = results[0] if isinstance(results, tuple) else results.points
        except Exception:
            # Fallback
            results = self.client.scroll(
                collection_name=self.config.qdrant_collection,
                limit=1000
            )
            points = results[0] if isinstance(results, tuple) else results.points

        return [{
            "id": r.id,
            "text": r.payload["text"],
            "metadata": r.payload.get("metadata", {})
        } for r in points]

    def delete_source(self, source_id: str):
        """Remove all chunks for a source document."""
        try:
            from qdrant_client.models import Filter, FieldCondition, MatchValue
            filter_obj = Filter(
                must=[FieldCondition(key="source_id", match=MatchValue(value=source_id))]
            )
            self.client.delete(
                collection_name=self.config.qdrant_collection,
                points_selector=filter_obj
            )
        except Exception as e:
            print(f"[VectorStore] Delete warning: {e}")

    def get_stats(self) -> Dict:
        """Get collection statistics."""
        info = self.client.get_collection(self.config.qdrant_collection)
        vectors = getattr(info, "vectors_count", None) or info.points_count or 0
        indexed = getattr(info, "indexed_vectors_count", None) or vectors
        return {
            "vectors_count": vectors,
            "indexed_vectors_count": indexed,
            "dimension": info.config.params.vectors.size,
        }
