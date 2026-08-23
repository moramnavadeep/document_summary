"""
Evidence Grounding & Factuality Verification Engine.
Maps generated claims to exact document source spans (page, paragraph) and calculates factuality confidence scores.
"""

from typing import List, Optional
import structlog
from ..models import EvidenceResult, VerificationResult
from ..vector-search.store import VectorStore

logger = structlog.get_logger(__name__)


class EvidenceEngine:
    def __init__(self, vector_store: VectorStore, confidence_threshold: float = 0.65):
        self.vector_store = vector_store
        self.confidence_threshold = confidence_threshold

    async def ground_claim(
        self,
        claim_text: str,
        document_ids: Optional[List[str]] = None,
        top_k: int = 3,
    ) -> List[EvidenceResult]:
        # Search for closest evidence chunks in vector store
        chunks = await self.vector_store.search(
            query=claim_text,
            document_ids=document_ids,
            top_k=top_k,
        )

        evidence_list: List[EvidenceResult] = []
        for idx, c in enumerate(chunks):
            citation_label = f"[Page {c.page_number}, Paragraph {c.metadata.get('chunk_index', idx + 1)}]"
            evidence_list.append(
                EvidenceResult(
                    chunk_id=c.chunk_id,
                    document_id=c.document_id,
                    page_number=c.page_number,
                    paragraph_index=c.metadata.get("chunk_index", idx + 1),
                    text_snippet=c.content[:300] + "..." if len(c.content) > 300 else c.content,
                    similarity_score=c.score,
                    citation_label=citation_label,
                )
            )

        return evidence_list

    async def verify_claim_support(
        self,
        claim_text: str,
        document_ids: Optional[List[str]] = None,
    ) -> VerificationResult:
        evidence = await self.ground_claim(claim_text, document_ids=document_ids, top_k=3)

        if not evidence:
            return VerificationResult(
                claim=claim_text,
                is_supported=False,
                confidence_score=0.0,
                supporting_evidence=[],
                contradicting_evidence=[],
            )

        best_score = max(e.similarity_score for e in evidence)
        is_supported = best_score >= self.confidence_threshold

        return VerificationResult(
            claim=claim_text,
            is_supported=is_supported,
            confidence_score=best_score,
            supporting_evidence=[e for e in evidence if e.similarity_score >= self.confidence_threshold],
            contradicting_evidence=[],
        )
