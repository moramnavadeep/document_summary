"""
Qdrant Collection Initialization & Schema Management for DocMind.
Sets up dense vector collections with optimized HNSW indexing and payload filters.
"""

from qdrant_client import QdrantClient
from qdrant_client.http.models import (
    Distance,
    VectorParams,
    PayloadSchemaType,
    HnswConfigDiff,
    OptimizersConfigDiff,
)
import structlog
import os

logger = structlog.get_logger(__name__)

# Constants
CHUNKS_COLLECTION = "doc_chunks"
ENTITIES_COLLECTION = "entities"
SEMANTIC_CACHE_COLLECTION = "query_cache"

EMBEDDING_DIM_TEXT = 1024  # BGE-M3 text embedding dimension
EMBEDDING_DIM_GRAPH = 256  # RotatE / GNN graph embedding dimension


def init_qdrant_collections(url: str = None, api_key: str = None):
    qdrant_url = url or os.getenv("QDRANT_URL", "http://localhost:6333")
    client = QdrantClient(url=qdrant_url, api_key=api_key)

    logger.info("Initializing Qdrant collections", url=qdrant_url)

    # 1. Document Chunks Collection
    if not client.collection_exists(CHUNKS_COLLECTION):
        client.create_collection(
            collection_name=CHUNKS_COLLECTION,
            vectors_config=VectorParams(
                size=EMBEDDING_DIM_TEXT,
                distance=Distance.COSINE,
            ),
            hnsw_config=HnswConfigDiff(
                m=16,
                ef_construct=128,
                full_scan_threshold=1000,
            ),
            optimizers_config=OptimizersConfigDiff(
                indexing_threshold=10000,
            ),
        )
        logger.info("Created collection", name=CHUNKS_COLLECTION)

        # Create payload indexes for fast filtering
        for field, schema in [
            ("document_id", PayloadSchemaType.KEYWORD),
            ("workspace_id", PayloadSchemaType.KEYWORD),
            ("chunk_type", PayloadSchemaType.KEYWORD),
            ("page_number", PayloadSchemaType.INTEGER),
            ("section_level", PayloadSchemaType.INTEGER),
        ]:
            client.create_payload_index(
                collection_name=CHUNKS_COLLECTION,
                field_name=field,
                field_schema=schema,
            )

    # 2. Extracted Entities Collection
    if not client.collection_exists(ENTITIES_COLLECTION):
        client.create_collection(
            collection_name=ENTITIES_COLLECTION,
            vectors_config=VectorParams(
                size=EMBEDDING_DIM_GRAPH,
                distance=Distance.COSINE,
            ),
        )
        logger.info("Created collection", name=ENTITIES_COLLECTION)

        for field, schema in [
            ("document_id", PayloadSchemaType.KEYWORD),
            ("entity_type", PayloadSchemaType.KEYWORD),
            ("canonical_id", PayloadSchemaType.KEYWORD),
        ]:
            client.create_payload_index(
                collection_name=ENTITIES_COLLECTION,
                field_name=field,
                field_schema=schema,
            )

    # 3. Query Semantic Cache Collection
    if not client.collection_exists(SEMANTIC_CACHE_COLLECTION):
        client.create_collection(
            collection_name=SEMANTIC_CACHE_COLLECTION,
            vectors_config=VectorParams(
                size=EMBEDDING_DIM_TEXT,
                distance=Distance.COSINE,
            ),
        )
        logger.info("Created collection", name=SEMANTIC_CACHE_COLLECTION)

        client.create_payload_index(
            collection_name=SEMANTIC_CACHE_COLLECTION,
            field_name="document_ids",
            field_schema=PayloadSchemaType.KEYWORD,
        )

    logger.info("Qdrant collections setup complete.")


if __name__ == "__main__":
    init_qdrant_collections()
