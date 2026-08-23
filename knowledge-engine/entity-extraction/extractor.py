"""
Entity Extractor module using GLiNER (Generalist and Lightweight Model for Named Entity Recognition).
Extracts arbitrary domain entities: Person, Organization, Method, Dataset, Metric, Technology, Location, Date.
"""

from typing import List, Dict, Any, Optional
import structlog
from ..models import Entity

logger = structlog.get_logger(__name__)


class EntityExtractor:
    DEFAULT_LABELS = [
        "Person",
        "Organization",
        "Method",
        "Algorithm",
        "Dataset",
        "Metric",
        "Technology",
        "Location",
        "Date",
        "Legal Clause",
        "Financial Indicator",
    ]

    def __init__(self, model_name: str = "urchade/gliner_medium-v2.1", threshold: float = 0.5):
        self.model_name = model_name
        self.threshold = threshold
        self._model = None

    def _get_model(self):
        if self._model is None:
            try:
                from gliner import GLiNER
                self._model = GLiNER.from_pretrained(self.model_name)
            except Exception as e:
                logger.warning("GLiNER not installed or weights unavailable, using heuristic extractor", error=str(e))
                self._model = "heuristic"
        return self._model

    def extract_entities(
        self,
        text: str,
        document_id: str,
        page_number: int = 1,
        custom_labels: Optional[List[str]] = None,
    ) -> List[Entity]:
        labels = custom_labels or self.DEFAULT_LABELS
        model = self._get_model()
        entities: List[Entity] = []

        if model == "heuristic" or model is None:
            # Fallback heuristic extraction for capitalized spans
            import re
            for m in re.finditer(r"\b[A-Z][a-zA-Z0-9_-]+(?:\s+[A-Z][a-zA-Z0-9_-]+)*\b", text):
                span_text = m.group(0)
                if len(span_text) > 3 and span_text.lower() not in ["the", "this", "that", "with", "from", "when", "then"]:
                    entities.append(
                        Entity(
                            document_id=document_id,
                            page_number=page_number,
                            entity_type="Concept",
                            entity_text=span_text,
                            start_char=m.start(),
                            end_char=m.end(),
                            confidence=0.7,
                        )
                    )
            return entities

        try:
            predictions = model.predict_entities(text, labels, threshold=self.threshold)
            for p in predictions:
                entities.append(
                    Entity(
                        document_id=document_id,
                        page_number=page_number,
                        entity_type=p["label"],
                        entity_text=p["text"],
                        start_char=p["start"],
                        end_char=p["end"],
                        confidence=float(p["score"]),
                    )
                )
        except Exception as e:
            logger.error("Entity extraction failed", error=str(e))

        return entities
