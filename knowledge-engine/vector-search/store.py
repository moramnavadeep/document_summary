"""
Vector Store module for Qdrant.
Performs dense embeddings (BGE-M3 1024-dim), batch chunk indexing, and cosine similarity vector retrieval.
"""

from typing import List, Dict, Any, Optional
import os
import structlog
from ..models import DocumentChunk, SearchResult

logger = structlog.get_logger(__name__)


class VectorStore:
    COLLECTION_NAME = "doc_chunks"
    EMBEDDING_DIM = 1024

    def __init__(self, qdrant_url: str = None, api_key: str = None):
        self.url = qdrant_url or os.getenv("QDRANT_URL", "http://localhost:6333")
        self.api_key = api_key
        self._client = None
        self._embedder = None

    def _get_client(self):
        if self._client is None:
            try:
                from qdrant_client import QdrantClient
                self._client = QdrantClient(url=self.url, api_key=self.api_key)
            except Exception as e:
                logger.warning("Qdrant client initialization failed, using in-memory mock", error=str(e))
                self._client = "mock"
        return self._client

    def _get_embedder(self):
        if self._embedder is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._embedder = SentenceTransformer("BAAI/bge-m3")
            except Exception as e:
                logger.warning("BGE-M3 model not loaded, using deterministic mock embedder", error=str(e))
                self._embedder = "mock"
        return self._embedder

    def embed_text(self, text: str) -> List[float]:
        embedder = self._get_embedder()
        if embedder == "mock" or embedder is None:
            # Deterministic pseudo-embedding for testing
            import hashlib
            h = hashlib.sha256(text.encode()).digest()
            return [(b / 255.0) * 2 - 1 for b in (h * 32)[:self.EMBEDDING_DIM]]
        return embedder.encode(text, normalize_embeddings=True).tolist()

    async def upsert_chunks(self, chunks: List[DocumentChunk]) -> int:
        client = self._get_client()
        if not chunks:
            return 0

        if client == "mock" or client is None:
            logger.info("Mock upserted chunks", count=len(chunks))
            return len(chunks)

        from qdrant_client.http.models import PointStruct

        points = []
        for c in chunks:
            vector = self.embed_text(c.content)
            payload = {
                "document_id": c.document_id,
                "workspace_id": c.workspace_id,
                "page_number": c.page_number,
                "chunk_index": c.chunk_index,
                "chunk_type": c.chunk_type,
                "section_heading": c.section_heading,
                "content": c.content,
                "token_count": c.token_count,
            }
            points.append(PointStruct(id=c.id, vector=vector, payload=payload))

        client.upsert(collection_name=self.COLLECTION_NAME, points=points)
        logger.info("Upserted points to Qdrant", count=len(points))
        return len(points)

    async def search(
        self,
        query: str,
        document_ids: Optional[List[str]] = None,
        top_k: int = 10,
        score_threshold: float = 0.4,
    ) -> List[SearchResult]:
        client = self._get_client()
        query_vector = self.embed_text(query)

        if client == "mock" or client is None:
            # Return empty or placeholder
            return []

        from qdrant_client.http.models import Filter, FieldCondition, MatchAny

        query_filter = None
        if document_ids:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchAny(any=document_ids),
                    )
                ]
            )

        hits = client.search(
            collection_name=self.COLLECTION_NAME,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=top_k,
            score_threshold=score_threshold,
        )

        results: List[SearchResult] = []
        for hit in hits:
            payload = hit.payload or {}
            results.append(
                SearchResult(
                    chunk_id=str(hit.id),
                    document_id=payload.get("document_id", ""),
                    page_number=payload.get("page_number", 1),
                    content=payload.get("content", ""),
                    score=float(hit.score),
                    chunk_type=payload.get("chunk_type", "paragraph"),
                    section_heading=payload.get("section_heading"),
                    metadata=payload,
                )
            )

        return results
