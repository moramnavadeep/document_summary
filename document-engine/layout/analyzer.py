"""
Layout Analyzer module.
Performs reading order determination, multi-column detection, and block classification (header, footer, heading, paragraph, list).
"""

from typing import List, Tuple
import re
from ..models import RawPage, TextBlock, BlockType, BoundingBox


class LayoutAnalyzer:
    def __init__(self):
        self.heading_patterns = [
            re.compile(r"^(?:[0-9]+\.)+\s+[A-Z]"),  # 1.1 Introduction
            re.compile(r"^(?:I|II|III|IV|V|VI|VII|VIII|IX|X)\.\s+[A-Z]"), # Section roman
            re.compile(r"^(?:Abstract|Introduction|Methods|Results|Discussion|Conclusion|References)$", re.IGNORECASE),
        ]

    def analyze_page(self, raw_page: RawPage) -> List[TextBlock]:
        if not raw_page.blocks:
            return []

        # 1. Classify multi-column vs single column
        columns = self.detect_columns(raw_page.blocks, raw_page.width)

        # 2. Sort blocks by reading order
        ordered_blocks = self.order_reading_blocks(raw_page.blocks, columns)

        # 3. Classify blocks (headings vs paragraphs vs captions)
        classified_blocks = []
        for idx, block in enumerate(ordered_blocks):
            classified_block = self.classify_block(block, raw_page.height)
            classified_block.reading_order_idx = idx
            classified_blocks.append(classified_block)

        return classified_blocks

    def detect_columns(self, blocks: List[TextBlock], page_width: float) -> int:
        if len(blocks) < 4:
            return 1

        midpoint = page_width / 2.0
        left_count = 0
        right_count = 0

        for b in blocks:
            # Check if strictly in left half or right half
            if b.bbox.x1 < midpoint + 20:
                left_count += 1
            elif b.bbox.x0 > midpoint - 20:
                right_count += 1

        if left_count >= 2 and right_count >= 2:
            return 2
        return 1

    def order_reading_blocks(self, blocks: List[TextBlock], num_columns: int) -> List[TextBlock]:
        if num_columns == 1:
            # Sort primarily by top-to-bottom y0
            return sorted(blocks, key=lambda b: (b.bbox.y0, b.bbox.x0))

        # 2-column layout: sort into column 1 and column 2, then sort each top-to-bottom
        midpoint = sum(b.bbox.x0 for b in blocks) / len(blocks)
        col1 = [b for b in blocks if (b.bbox.x0 + b.bbox.x1) / 2.0 <= midpoint]
        col2 = [b for b in blocks if (b.bbox.x0 + b.bbox.x1) / 2.0 > midpoint]

        col1_sorted = sorted(col1, key=lambda b: b.bbox.y0)
        col2_sorted = sorted(col2, key=lambda b: b.bbox.y0)

        return col1_sorted + col2_sorted

    def classify_block(self, block: TextBlock, page_height: float) -> TextBlock:
        text = block.text.strip()
        updated_type = block.block_type

        # Check for headers/footers based on y bounds
        if block.bbox.y1 < page_height * 0.07:
            updated_type = BlockType.HEADER
        elif block.bbox.y0 > page_height * 0.93:
            if re.match(r"^(?:Page\s+)?[0-9]+(?:\s+of\s+[0-9]+)?$", text, re.IGNORECASE):
                updated_type = BlockType.PAGE_NUMBER
            else:
                updated_type = BlockType.FOOTER
        elif len(text) < 120:
            # Check for headings
            for pat in self.heading_patterns:
                if pat.search(text):
                    updated_type = BlockType.HEADING_1
                    break

            if text.lower().startswith("table ") or text.lower().startswith("tab. "):
                updated_type = BlockType.CAPTION
            elif text.lower().startswith("figure ") or text.lower().startswith("fig. "):
                updated_type = BlockType.CAPTION
        elif text.startswith("• ") or text.startswith("- ") or re.match(r"^[0-9]+\)\s+", text):
            updated_type = BlockType.LIST_ITEM

        return TextBlock(
            id=block.id,
            text=block.text,
            bbox=block.bbox,
            block_type=updated_type,
            font_name=block.font_name,
            font_size=block.font_size,
            reading_order_idx=block.reading_order_idx,
            confidence=block.confidence,
        )
