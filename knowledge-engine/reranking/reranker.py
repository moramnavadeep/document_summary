"""
Cross-Encoder Reranking module using BAAI/bge-reranker-v2-m3.
Rescores retrieved chunks for fine-grained semantic relevance.
"""

from typing import List
import structlog
from ..models import SearchResult

logger = structlog.get_logger(__name__)


class Reranker:
    def __init__(self, model_name: str = "BAAI/bge-reranker-v2-m3", device: str = "cpu"):
        self.model_name = model_name
        self.device = device
        self._model = None

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder(self.model_name, device=self.device)
            except Exception as e:
                logger.warning("CrossEncoder model unavailable, using passthrough reranker", error=str(e))
                self._model = "mock"
        return self._model

    def rerank(self, query: str, results: List[SearchResult], top_k: int = 5) -> List[SearchResult]:
        if not results:
            return []

        model = self._get_model()
        if model == "mock" or model is None:
            # Sort by original score
            return sorted(results, key=lambda x: x.score, reverse=True)[:top_k]

        try:
            pairs = [[query, r.content] for r in results]
            scores = model.predict(pairs)

            scored_results = []
            for r, score in zip(results, scores):
                r.score = float(score)
                scored_results.append(r)

            return sorted(scored_results, key=lambda x: x.score, reverse=True)[:top_k]
        except Exception as e:
            logger.error("Reranking failed", error=str(e))
            return results[:top_k]
