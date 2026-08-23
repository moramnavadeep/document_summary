"""
OCR Engine module using PaddleOCR with fallback heuristics.
Processes scanned pages, extracting text spans, bounding boxes, and recognition confidence scores.
"""

from typing import List, Dict, Any, Optional
import numpy as np
import structlog
from ..models import OCRResult, BoundingBox

logger = structlog.get_logger(__name__)


class OCREngine:
    def __init__(self, lang: str = "en", use_gpu: bool = False, min_confidence: float = 0.5):
        self.lang = lang
        self.use_gpu = use_gpu
        self.min_confidence = min_confidence
        self._ocr = None

    def _get_ocr_model(self):
        if self._ocr is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr = PaddleOCR(use_angle_cls=True, lang=self.lang, use_gpu=self.use_gpu, show_log=False)
            except Exception as e:
                logger.warning("PaddleOCR not available or failed to load, using mock OCR", error=str(e))
                self._ocr = "mock"
        return self._ocr

    def process_page_image(self, image_array: np.ndarray) -> List[OCRResult]:
        ocr_model = self._get_ocr_model()
        results: List[OCRResult] = []

        if ocr_model == "mock" or ocr_model is None:
            return results

        try:
            # PaddleOCR result: list of [box, (text, score)]
            # box is 4 points: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
            raw_results = ocr_model.ocr(image_array, cls=True)
            if not raw_results or not raw_results[0]:
                return results

            for line in raw_results[0]:
                box = line[0]
                text, score = line[1][0], float(line[1][1])

                if score < self.min_confidence or not text.strip():
                    continue

                x_coords = [p[0] for p in box]
                y_coords = [p[1] for p in box]
                bbox = BoundingBox(
                    x0=min(x_coords),
                    y0=min(y_coords),
                    x1=max(x_coords),
                    y1=max(y_coords),
                )

                results.append(
                    OCRResult(
                        text=text.strip(),
                        confidence=score,
                        bbox=bbox,
                    )
                )
        except Exception as e:
            logger.error("OCR execution failed", error=str(e))

        return results
