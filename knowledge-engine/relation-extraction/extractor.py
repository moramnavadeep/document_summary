"""
Relation Extractor module using REBEL / heuristic triplet parsing.
Extracts semantic triples between entities (e.g. (DocMind, improves_upon, Standard_RAG)).
"""

from typing import List, Optional
import structlog
from ..models import Entity, Relation

logger = structlog.get_logger(__name__)


class RelationExtractor:
    DEFAULT_RELATIONS = [
        "uses",
        "improves_upon",
        "outperforms",
        "trained_on",
        "evaluated_on",
        "achieves",
        "proposes",
        "cites",
        "part_of",
        "authored_by",
    ]

    def __init__(self, model_name: str = "Babelscape/rebel-large"):
        self.model_name = model_name
        self._pipeline = None

    def extract_relations_between_entities(
        self,
        text: str,
        entities: List[Entity],
        document_id: str,
    ) -> List[Relation]:
        relations: List[Relation] = []
        if len(entities) < 2:
            return relations

        # Look for co-occurrence in sentences or nearby text spans
        import re
        sentences = re.split(r"(?<=[.!?])\s+", text)

        for sentence in sentences:
            sentence_entities = [e for e in entities if e.entity_text in sentence]
            if len(sentence_entities) >= 2:
                for i in range(len(sentence_entities)):
                    for j in range(i + 1, len(sentence_entities)):
                        e1 = sentence_entities[i]
                        e2 = sentence_entities[j]

                        # Determine relation via pattern heuristics
                        s_lower = sentence.lower()
                        rel_type = "associated_with"

                        if any(w in s_lower for w in ["improves", "surpasses", "outperforms", "better than"]):
                            rel_type = "improves_upon"
                        elif any(w in s_lower for w in ["uses", "employs", "applies", "leverages"]):
                            rel_type = "uses"
                        elif any(w in s_lower for w in ["evaluated on", "tested on", "benchmark"]):
                            rel_type = "evaluated_on"
                        elif any(w in s_lower for w in ["trained on", "fine-tuned on", "dataset"]):
                            rel_type = "trained_on"
                        elif any(w in s_lower for w in ["achieves", "reaches", "obtains", "yields"]):
                            rel_type = "achieves"
                        elif any(w in s_lower for w in ["propose", "introduce", "present", "design"]):
                            rel_type = "proposes"

                        relations.append(
                            Relation(
                                document_id=document_id,
                                source_entity=e1.entity_text,
                                relation_type=rel_type,
                                target_entity=e2.entity_text,
                                confidence=0.85,
                                evidence_text=sentence.strip(),
                                page_number=e1.page_number,
                            )
                        )

        return relations
