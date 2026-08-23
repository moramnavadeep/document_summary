"""
Core Data Models and Types for DocMind Document Engine.
Defines representation schemas for PDF extraction, layout structures, OCR, and the 4-tier DocumentMemoryTree.
"""

from enum import Enum
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from dataclasses import dataclass, field
import uuid


class BlockType(str, Enum):
    HEADER = "header"
    FOOTER = "footer"
    HEADING_1 = "heading_1"
    HEADING_2 = "heading_2"
    HEADING_3 = "heading_3"
    PARAGRAPH = "paragraph"
    TABLE = "table"
    FIGURE = "figure"
    CAPTION = "caption"
    PAGE_NUMBER = "page_number"
    EQUATION = "equation"
    LIST_ITEM = "list_item"
    CODE = "code"


class SectionType(str, Enum):
    TITLE = "title"
    ABSTRACT = "abstract"
    INTRODUCTION = "introduction"
    RELATED_WORK = "related_work"
    METHODOLOGY = "methodology"
    EXPERIMENTS = "experiments"
    RESULTS = "results"
    DISCUSSION = "discussion"
    CONCLUSION = "conclusion"
    REFERENCES = "references"
    APPENDIX = "appendix"
    LEGAL_CLAUSES = "legal_clauses"
    FINANCIAL_STATEMENTS = "financial_statements"
    GENERAL = "general"


class FigureType(str, Enum):
    CHART = "chart"
    DIAGRAM = "diagram"
    PHOTO = "photo"
    EQUATION_IMAGE = "equation_image"
    SCREENSHOT = "screenshot"
    UNKNOWN = "unknown"


class EquationType(str, Enum):
    INLINE = "inline"
    DISPLAY = "display"


class BoundingBox(BaseModel):
    x0: float
    y0: float
    x1: float
    y1: float

    def area(self) -> float:
        return max(0.0, self.x1 - self.x0) * max(0.0, self.y1 - self.y0)


class TextBlock(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    bbox: BoundingBox
    block_type: BlockType = BlockType.PARAGRAPH
    font_name: Optional[str] = None
    font_size: Optional[float] = None
    reading_order_idx: int = 0
    confidence: float = 1.0


class OCRResult(BaseModel):
    text: str
    confidence: float
    bbox: BoundingBox
    words: List[Dict[str, Any]] = []


class ExtractedTable(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    page_number: int
    bbox: BoundingBox
    markdown_representation: str
    matrix: List[List[str]]
    headers: List[str] = []
    num_rows: int
    num_cols: int
    caption: Optional[str] = None


class ExtractedFigure(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    page_number: int
    bbox: BoundingBox
    image_bytes: Optional[bytes] = None
    figure_type: FigureType = FigureType.UNKNOWN
    caption: Optional[str] = None
    minio_storage_url: Optional[str] = None


class EquationSpan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    page_number: int
    latex_code: str
    equation_type: EquationType = EquationType.DISPLAY
    bbox: Optional[BoundingBox] = None


class InlineCitation(BaseModel):
    raw_citation: str
    start_char: int
    end_char: int
    target_reference_id: Optional[str] = None


class Reference(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    raw_text: str
    title: Optional[str] = None
    authors: List[str] = []
    year: Optional[int] = None
    venue: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None


class RawPage(BaseModel):
    page_number: int
    width: float
    height: float
    blocks: List[TextBlock] = []
    is_scanned: bool = False


class RawDocument(BaseModel):
    filename: str
    total_pages: int
    pages: List[RawPage] = []
    metadata: Dict[str, Any] = {}


# --- 4-Tier Hierarchical Document Memory Tree ---

@dataclass
class ParagraphNode:
    paragraph_id: str
    page_number: int
    text: str
    token_count: int
    token_start_idx: int = 0
    token_end_idx: int = 0
    bbox: Optional[BoundingBox] = None
    chunk_type: BlockType = BlockType.PARAGRAPH


@dataclass
class TableNode:
    table_id: str
    page_number: int
    table: ExtractedTable


@dataclass
class FigureNode:
    figure_id: str
    page_number: int
    figure: ExtractedFigure


@dataclass
class PageNode:
    page_number: int
    landmark_token_index: int
    paragraphs: List[ParagraphNode] = field(default_factory=list)
    tables: List[TableNode] = field(default_factory=list)
    figures: List[FigureNode] = field(default_factory=list)
    equations: List[EquationSpan] = field(default_factory=list)


@dataclass
class SectionNode:
    section_id: str
    heading: str
    section_type: SectionType
    level: int
    pages: List[PageNode] = field(default_factory=list)
    landmark_token_index: int = 0


@dataclass
class DocumentMemoryTree:
    document_id: str
    title: str
    total_pages: int
    domain: str = "general"
    sections: List[SectionNode] = field(default_factory=list)
    references: List[Reference] = field(default_factory=list)
    document_landmark_index: int = 0
    total_tokens: int = 0
