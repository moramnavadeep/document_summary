"""
Document Ingestion Pipeline Orchestrator.
Coordinates end-to-end ingestion:
PDF/Scan -> PyMuPDF / OCR -> Layout Analysis -> Tables & Figures -> Equations & References -> Segmentation -> Hierarchy -> Normalization.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Callable
import structlog
import uuid

from ..models import (
    DocumentMemoryTree,
    RawDocument,
    RawPage,
    ExtractedTable,
    ExtractedFigure,
    EquationSpan,
    Reference,
)
from ..pdf.parser import PDFParser
from ..ocr.engine import OCREngine
from ..layout.analyzer import LayoutAnalyzer
from ..tables.extractor import TableExtractor
from ..figures.extractor import FigureExtractor
from ..equations.detector import EquationDetector
from ..references.parser import ReferenceParser
from ..segmentation.segmenter import DocumentSegmenter
from ..hierarchy.builder import HierarchyBuilder
from ..normalization.normalizer import DocumentNormalizer

logger = structlog.get_logger(__name__)


class DocumentIngestionPipeline:
    def __init__(self, use_gpu_ocr: bool = False):
        self.pdf_parser = PDFParser()
        self.ocr_engine = OCREngine(use_gpu=use_gpu_ocr)
        self.layout_analyzer = LayoutAnalyzer()
        self.table_extractor = TableExtractor()
        self.figure_extractor = FigureExtractor()
        self.equation_detector = EquationDetector()
        self.reference_parser = ReferenceParser()
        self.segmenter = DocumentSegmenter()
        self.hierarchy_builder = HierarchyBuilder()
        self.normalizer = DocumentNormalizer()

    async def process_document(
        self,
        file_path: Path,
        document_id: Optional[str] = None,
        title: Optional[str] = None,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> DocumentMemoryTree:
        doc_id = document_id or str(uuid.uuid4())
        doc_title = title or file_path.stem

        if progress_callback:
            progress_callback(0.1, "Parsing PDF structure and geometry...")

        logger.info("Starting document parsing", doc_id=doc_id, file=str(file_path))

        # 1. Parse raw PDF
        raw_doc = self.pdf_parser.parse(file_path)

        if progress_callback:
            progress_callback(0.3, "Analyzing layout and reading order...")

        # 2. Analyze layout for each page
        for page in raw_doc.pages:
            page.blocks = self.layout_analyzer.analyze_page(page)

        if progress_callback:
            progress_callback(0.5, "Extracting structured tables & figures...")

        # 3. Extract tables
        all_tables: list[ExtractedTable] = []
        for page_idx in range(1, raw_doc.total_pages + 1):
            tables = self.table_extractor.extract_tables_from_pdf(file_path, page_idx)
            all_tables.extend(tables)

        # 4. Extract embedded figures
        all_figures: list[ExtractedFigure] = []
        for page_idx in range(1, raw_doc.total_pages + 1):
            figs = self.pdf_parser.extract_embedded_images(file_path, page_idx)
            all_figures.extend(figs)

        if progress_callback:
            progress_callback(0.7, "Detecting equations & bibliographic references...")

        # 5. Extract equations & references from full text stream
        all_equations: list[EquationSpan] = []
        all_references: list[Reference] = []

        full_doc_text = "\n".join(
            block.text for page in raw_doc.pages for block in page.blocks
        )
        normalized_full_text = self.normalizer.normalize(full_doc_text)

        for page in raw_doc.pages:
            page_text = "\n".join(b.text for b in page.blocks)
            eqs = self.equation_detector.detect_equations_in_text(page_text, page.page_number)
            all_equations.extend(eqs)

        # Parse bibliography sections if present
        for line in normalized_full_text.split("\n"):
            if len(line) > 30 and ("doi.org" in line or any(yr in line for yr in ["202", "201", "199", "198"])):
                ref = self.reference_parser.parse_reference_entry(line)
                if ref.authors or ref.year:
                    all_references.append(ref)

        if progress_callback:
            progress_callback(0.85, "Segmenting semantic sections and building DocumentMemoryTree...")

        # 6. Segment document into sections
        segmented_sections = self.segmenter.segment_document(raw_doc)

        # 7. Construct 4-tier Hierarchical Landmark Memory Tree
        doc_memory_tree = self.hierarchy_builder.build_memory_tree(
            document_id=doc_id,
            title=doc_title,
            raw_document=raw_doc,
            segmented_sections=segmented_sections,
            extracted_tables=all_tables,
            extracted_figures=all_figures,
            equations=all_equations,
            references=all_references,
        )

        if progress_callback:
            progress_callback(1.0, "Document ingestion and memory tree construction complete.")

        logger.info(
            "Document ingestion completed successfully",
            doc_id=doc_id,
            pages=doc_memory_tree.total_pages,
            sections=len(doc_memory_tree.sections),
            tokens=doc_memory_tree.total_tokens,
        )

        return doc_memory_tree
