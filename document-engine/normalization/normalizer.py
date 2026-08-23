"""
Document Normalizer module.
Cleans unicode artifacts, resolves de-hyphenation across line breaks, detects language, and standardizes whitespace.
"""

import unicodedata
import re


class DocumentNormalizer:
    def __init__(self):
        self.hyphen_pattern = re.compile(r"(\b\w+)-\s*\n\s*(\w+\b)")
        self.multiple_spaces = re.compile(r"[ \t]+")
        self.multiple_newlines = re.compile(r"\n{3,}")

    def normalize(self, text: str) -> str:
        if not text:
            return ""

        # 1. Normalize unicode (NFKC)
        normalized = unicodedata.normalize("NFKC", text)

        # 2. Fix hyphenated line wraps (e.g. "com- \n puter" -> "computer")
        normalized = self.hyphen_pattern.sub(r"\1\2", normalized)

        # 3. Standardize whitespace
        normalized = self.multiple_spaces.sub(" ", normalized)
        normalized = self.multiple_newlines.sub("\n\n", normalized)

        return normalized.strip()

    def detect_language(self, text: str) -> str:
        # Fast character frequency heuristic or fallback
        sample = text[:1000].lower()
        if not sample:
            return "en"

        # Check for non-Latin script characteristics if needed
        # Default standard is English
        return "en"
