"""
PDF Parser module using PyMuPDF (fitz).
Extracts text layout blocks, font sizes, bounding boxes, embedded raster figures, and evaluates scan density.
"""

from pathlib import Path
from typing import List, Tuple
import fitz  # PyMuPDF
import structlog
from ..models import (
    RawDocument,
    RawPage,
    TextBlock,
    BoundingBox,
    BlockType,
    ExtractedFigure,
    FigureType,
)

logger = structlog.get_logger(__name__)


class PDFParser:
    def __init__(self, min_text_chars_for_scanned: int = 50):
        self.min_text_chars = min_text_chars_for_scanned

    def parse(self, file_path: Path) -> RawDocument:
        doc = fitz.open(file_path)
        raw_pages: List[RawPage] = []

        for page_idx in range(len(doc)):
            page = doc[page_idx]
            raw_page = self.extract_page(page, page_idx + 1)
            raw_pages.append(raw_page)

        metadata = doc.metadata or {}
        doc.close()

        return RawDocument(
            filename=file_path.name,
            total_pages=len(raw_pages),
            pages=raw_pages,
            metadata=metadata,
        )

    def extract_page(self, page: fitz.Page, page_number: int) -> RawPage:
        rect = page.rect
        page_width, page_height = rect.width, rect.height

        blocks_data = page.get_text("blocks")
        text_blocks: List[TextBlock] = []
        total_text_len = 0

        for idx, block in enumerate(blocks_data):
            # block format: (x0, y0, x1, y1, "text", block_no, block_type)
            # block_type 0 = text, 1 = image
            if block[6] == 0:
                text = block[4].strip()
                if not text:
                    continue
                total_text_len += len(text)
                bbox = BoundingBox(x0=block[0], y0=block[1], x1=block[2], y1=block[3])

                # Approximate header/footer or regular block
                block_type = BlockType.PARAGRAPH
                if block[1] < page_height * 0.08:
                    block_type = BlockType.HEADER
                elif block[3] > page_height * 0.92:
                    block_type = BlockType.FOOTER

                text_blocks.append(
                    TextBlock(
                        text=text,
                        bbox=bbox,
                        block_type=block_type,
                        reading_order_idx=idx,
                    )
                )

        is_scanned = total_text_len < self.min_text_chars

        return RawPage(
            page_number=page_number,
            width=page_width,
            height=page_height,
            blocks=text_blocks,
            is_scanned=is_scanned,
        )

    def extract_embedded_images(self, file_path: Path, page_number: int) -> List[ExtractedFigure]:
        doc = fitz.open(file_path)
        if page_number > len(doc) or page_number < 1:
            doc.close()
            return []

        page = doc[page_number - 1]
        image_list = page.get_images(full=True)
        figures: List[ExtractedFigure] = []

        for img_idx, img_info in enumerate(image_list):
            xref = img_info[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]

            rects = page.get_image_rects(xref)
            bbox = BoundingBox(x0=0, y0=0, x1=page.rect.width, y1=page.rect.height)
            if rects:
                r = rects[0]
                bbox = BoundingBox(x0=r.x0, y0=r.y0, x1=r.x1, y1=r.y1)

            figures.append(
                ExtractedFigure(
                    page_number=page_number,
                    bbox=bbox,
                    image_bytes=image_bytes,
                    figure_type=FigureType.UNKNOWN,
                )
            )

        doc.close()
        return figures
