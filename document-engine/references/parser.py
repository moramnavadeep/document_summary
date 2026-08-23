"""
Reference & Citation Parser module.
Extracts bibliographic references (APA, IEEE, Vancouver, Bracketed [N]), extracts DOIs, authors, publication years, and marks inline citations with DocMind tokens.
"""

from typing import List, Tuple, Optional
import re
from ..models import Reference, InlineCitation


class ReferenceParser:
    def __init__(self):
        self.doi_pattern = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
        self.year_pattern = re.compile(r"\b(19\d\d|20\d\d)\b")
        self.inline_citation_pattern = re.compile(r"(\[\d+(?:,\s*\d+)*\]|\([A-Za-z]+(?:\s+et\s+al\.)?,\s*\d{4}\))")

    def parse_reference_entry(self, raw_entry: str) -> Reference:
        text = raw_entry.strip()

        # Extract DOI
        doi_match = self.doi_pattern.search(text)
        doi = doi_match.group(0) if doi_match else None

        # Extract Year
        year_matches = self.year_pattern.findall(text)
        year = int(year_matches[-1]) if year_matches else None

        # Extract Authors heuristic
        authors: List[str] = []
        author_part = text.split(".")[0] if "." in text else text
        if "," in author_part or "and" in author_part:
            raw_authors = re.split(r",\s*|\s+and\s+", author_part)
            authors = [a.strip() for a in raw_authors if len(a.strip()) > 2][:5]

        # Extract Title heuristic
        title = None
        parts = text.split(".")
        if len(parts) >= 3:
            title = parts[1].strip()

        return Reference(
            raw_text=text,
            title=title,
            authors=authors,
            year=year,
            doi=doi,
        )

    def extract_inline_citations(self, paragraph_text: str) -> List[InlineCitation]:
        citations: List[InlineCitation] = []
        for match in self.inline_citation_pattern.finditer(paragraph_text):
            citations.append(
                InlineCitation(
                    raw_citation=match.group(1),
                    start_char=match.start(),
                    end_char=match.end(),
                )
            )
        return citations

    def format_with_citation_tokens(self, text: str) -> str:
        # Wrap inline citations with <|citation_start|> ... <|citation_end|>
        return self.inline_citation_pattern.sub(r"<|citation_start|>\1<|citation_end|>", text)
