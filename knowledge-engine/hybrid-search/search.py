"""
Hybrid Search module combining Sparse BM25 and Dense Vector Search via Reciprocal Rank Fusion (RRF).
"""

from typing import List, Dict, Tuple, Optional
import structlog
from ..models import SearchResult, DocumentChunk
from ..vector-search.store import VectorStore

logger = structlog.get_logger(__name__)


class HybridSearch:
    def __init__(self, vector_store: VectorStore, rrf_k: int = 60):
        self.vector_store = vector_store
        self.rrf_k = rrf_k
        self._bm25_corpus: Dict[str, List[DocumentChunk]] = {}

    def index_chunks_bm25(self, document_id: str, chunks: List[DocumentChunk]):
        self._bm25_corpus[document_id] = chunks

    def bm25_search(
        self,
        query: str,
        document_ids: Optional[List[str]] = None,
        top_k: int = 20,
    ) -> List[SearchResult]:
        # Simple BM25 scoring or token overlap
        query_terms = set(query.lower().split())
        scored: List[Tuple[float, DocumentChunk]] = []

        target_docs = document_ids or list(self._bm25_corpus.keys())
        for doc_id in target_docs:
            chunks = self._bm25_corpus.get(doc_id, [])
            for chunk in chunks:
                chunk_terms = chunk.content.lower().split()
                if not chunk_terms:
                    continue
                overlap = sum(1 for t in query_terms if t in chunk_terms)
                if overlap > 0:
                    score = overlap / (len(chunk_terms) ** 0.5 + 1.0)
                    scored.append((score, chunk))

        scored.sort(key=lambda x: x[0], reverse=True)
        results: List[SearchResult] = []
        for s, c in scored[:top_k]:
            results.append(
                SearchResult(
                    chunk_id=c.id,
                    document_id=c.document_id,
                    page_number=c.page_number,
                    content=c.content,
                    score=s,
                    chunk_type=c.chunk_type,
                    section_heading=c.section_heading,
                )
            )
        return results

    async def search(
        self,
        query: str,
        document_ids: Optional[List[str]] = None,
        top_k: int = 10,
    ) -> List[SearchResult]:
        # 1. Dense retrieval
        dense_results = await self.vector_store.search(
            query=query,
            document_ids=document_ids,
            top_k=top_k * 2,
        )

        # 2. Sparse BM25 retrieval
        sparse_results = self.bm25_search(
            query=query,
            document_ids=document_ids,
            top_k=top_k * 2,
        )

        # 3. Reciprocal Rank Fusion (RRF)
        fused_scores: Dict[str, float] = {}
        chunk_map: Dict[str, SearchResult] = {}

        for rank, res in enumerate(dense_results):
            fused_scores[res.chunk_id] = fused_scores.get(res.chunk_id, 0.0) + (1.0 / (self.rrf_k + rank + 1))
            chunk_map[res.chunk_id] = res

        for rank, res in enumerate(sparse_results):
            fused_scores[res.chunk_id] = fused_scores.get(res.chunk_id, 0.0) + (1.0 / (self.rrf_k + rank + 1))
            if res.chunk_id not in chunk_map:
                chunk_map[res.chunk_id] = res

        # Sort by fused score
        sorted_chunk_ids = sorted(fused_scores.keys(), key=lambda cid: fused_scores[cid], reverse=True)

        final_results: List[SearchResult] = []
        for cid in sorted_chunk_ids[:top_k]:
            res = chunk_map[cid]
            res.score = fused_scores[cid]
            final_results.append(res)

        return final_results
