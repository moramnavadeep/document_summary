"""
Figure Extractor and Classifier.
Detects chart/diagram/image regions and organizes figure metadata with MinIO storage keys.
"""

from typing import List
from pathlib import Path
import structlog
from ..models import RawPage, ExtractedFigure, FigureType, BoundingBox

logger = structlog.get_logger(__name__)


class FigureExtractor:
    def __init__(self, min_image_dim_px: int = 60):
        self.min_dim = min_image_dim_px

    def classify_figure(self, figure_bytes: bytes, caption_text: str = "") -> FigureType:
        caption_lower = caption_text.lower()
        if any(w in caption_lower for w in ["chart", "plot", "graph", "histogram", "curve"]):
            return FigureType.CHART
        elif any(w in caption_lower for w in ["diagram", "architecture", "flowchart", "schematic"]):
            return FigureType.DIAGRAM
        elif any(w in caption_lower for w in ["screenshot", "interface", "ui"]):
            return FigureType.SCREENSHOT
        elif any(w in caption_lower for w in ["photo", "photograph", "specimen"]):
            return FigureType.PHOTO
        return FigureType.UNKNOWN

    def generate_storage_key(self, document_id: str, page_number: int, figure_idx: int) -> str:
        return f"figures/{document_id}/page_{page_number}_fig_{figure_idx}.png"
