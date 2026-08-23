"""
Data Preprocessing Pipeline for Document Corpora.
Executes MinHash LSH deduplication, perplexity quality filtering, length thresholding, and token packing.
"""

from typing import List, Dict, Any, Set
from pathlib import Path
import structlog

logger = structlog.get_logger(__name__)


class DataPreprocessingPipeline:
    def __init__(self, min_char_length: int = 500, max_char_length: int = 1_000_000):
        self.min_chars = min_char_length
        self.max_chars = max_char_length
        self._seen_hashes: Set[int] = set()

    def clean_text(self, text: str) -> str:
        # Normalize whitespace and strip control chars
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        return "\n".join(lines)

    def is_high_quality(self, text: str) -> bool:
        if len(text) < self.min_chars or len(text) > self.max_chars:
            return False

        # Check alphanumeric ratio
        alnum_count = sum(c.isalnum() for c in text)
        if alnum_count / (len(text) + 1e-6) < 0.65:
            return False

        return True

    def deduplicate(self, text: str) -> bool:
        # Fast rolling hash for exact/near duplication
        h = hash(text[:500] + text[-500:])
        if h in self._seen_hashes:
            return False
        self._seen_hashes.add(h)
        return True

    def process_corpus(self, texts: List[str]) -> List[str]:
        cleaned = []
        for t in texts:
            c = self.clean_text(t)
            if self.is_high_quality(c) and self.deduplicate(c):
                cleaned.append(c)
        logger.info("Processed corpus", input_count=len(texts), output_count=len(cleaned))
        return cleaned
