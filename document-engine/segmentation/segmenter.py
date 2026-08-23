"""
Document Segmenter module.
Splits a document's stream of blocks into logical semantic sections (Abstract, Introduction, Methods, Results, References, etc.).
"""

from typing import List, Dict, Any, Tuple
import re
from ..models import RawDocument, RawPage, TextBlock, BlockType, SectionType


class DocumentSegmenter:
    def __init__(self):
        self.section_keywords: Dict[SectionType, List[str]] = {
            SectionType.ABSTRACT: ["abstract", "summary", "executive summary"],
            SectionType.INTRODUCTION: ["introduction", "background", "motivation"],
            SectionType.RELATED_WORK: ["related work", "prior art", "literature review"],
            SectionType.METHODOLOGY: ["method", "methodology", "model architecture", "experimental setup", "approach", "proposed method"],
            SectionType.EXPERIMENTS: ["experiments", "evaluation", "empirical study", "datasets"],
            SectionType.RESULTS: ["results", "findings", "performance comparison"],
            SectionType.DISCUSSION: ["discussion", "analysis", "ablation study", "limitations"],
            SectionType.CONCLUSION: ["conclusion", "conclusions", "future work", "summary and conclusion"],
            SectionType.REFERENCES: ["references", "bibliography", "works cited"],
            SectionType.APPENDIX: ["appendix", "supplementary", "supplementary material"],
        }

    def classify_heading(self, heading_text: str) -> SectionType:
        text_lower = heading_text.lower().strip()
        # Clean numeric prefixes e.g. "1. Introduction" -> "Introduction"
        cleaned = re.sub(r"^[0-9\.\s]+", "", text_lower).strip()

        for sec_type, keywords in self.section_keywords.items():
            for kw in keywords:
                if kw == cleaned or cleaned.startswith(kw + ":") or cleaned.startswith(kw + " "):
                    return sec_type

        return SectionType.GENERAL

    def segment_document(self, raw_document: RawDocument) -> List[Dict[str, Any]]:
        sections: List[Dict[str, Any]] = []
        current_section = {
            "heading": "Document Start",
            "section_type": SectionType.TITLE,
            "level": 1,
            "blocks": [],
            "start_page": 1,
        }

        for page in raw_document.pages:
            for block in page.blocks:
                if block.block_type in (BlockType.HEADING_1, BlockType.HEADING_2, BlockType.HEADING_3):
                    # Start a new section if current has blocks
                    if current_section["blocks"]:
                        sections.append(current_section)

                    sec_type = self.classify_heading(block.text)
                    current_section = {
                        "heading": block.text.strip(),
                        "section_type": sec_type,
                        "level": 1 if block.block_type == BlockType.HEADING_1 else 2,
                        "blocks": [block],
                        "start_page": page.page_number,
                    }
                else:
                    current_section["blocks"].append(block)

        if current_section["blocks"]:
            sections.append(current_section)

        return sections
