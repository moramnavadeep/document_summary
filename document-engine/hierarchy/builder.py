"""
Hierarchy Builder module.
Builds the 4-tier DocumentMemoryTree (Document -> Section -> Page -> Paragraph) and assigns Hierarchical Landmark Memory (HLM) token coordinates.
"""

from typing import List, Dict, Any, Tuple
import uuid
import structlog
from ..models import (
    DocumentMemoryTree,
    SectionNode,
    PageNode,
    ParagraphNode,
    TableNode,
    FigureNode,
    EquationSpan,
    Reference,
    RawDocument,
    ExtractedTable,
    ExtractedFigure,
    SectionType,
    BlockType,
)

logger = structlog.get_logger(__name__)


class HierarchyBuilder:
    def build_memory_tree(
        self,
        document_id: str,
        title: str,
        raw_document: RawDocument,
        segmented_sections: List[Dict[str, Any]],
        extracted_tables: List[ExtractedTable],
        extracted_figures: List[ExtractedFigure],
        equations: List[EquationSpan],
        references: List[Reference],
    ) -> DocumentMemoryTree:
        # Group tables/figures/equations by page
        tables_by_page: Dict[int, List[ExtractedTable]] = {}
        for t in extracted_tables:
            tables_by_page.setdefault(t.page_number, []).append(t)

        figures_by_page: Dict[int, List[ExtractedFigure]] = {}
        for f in extracted_figures:
            figures_by_page.setdefault(f.page_number, []).append(f)

        eqs_by_page: Dict[int, List[EquationSpan]] = {}
        for eq in equations:
            eqs_by_page.setdefault(eq.page_number, []).append(eq)

        sections: List[SectionNode] = []
        token_counter = 0

        # Document Landmark Token at start
        doc_landmark_idx = token_counter
        token_counter += 1

        for sec_idx, sec_data in enumerate(segmented_sections):
            sec_id = f"{document_id}_sec_{sec_idx}"
            sec_heading = sec_data["heading"]
            sec_type = sec_data["section_type"]
            sec_level = sec_data["level"]

            sec_landmark_idx = token_counter
            token_counter += 1

            # Build page nodes for this section
            pages_in_section: Dict[int, PageNode] = {}
            for block in sec_data["blocks"]:
                # Estimate block page from reading order or block context
                page_num = getattr(block, "page_number", 1)

                if page_num not in pages_in_section:
                    page_landmark_idx = token_counter
                    token_counter += 1

                    page_node = PageNode(
                        page_number=page_num,
                        landmark_token_index=page_landmark_idx,
                        tables=[TableNode(table_id=t.id, page_number=page_num, table=t) for t in tables_by_page.get(page_num, [])],
                        figures=[FigureNode(figure_id=f.id, page_number=page_num, figure=f) for f in figures_by_page.get(page_num, [])],
                        equations=eqs_by_page.get(page_num, []),
                    )
                    pages_in_section[page_num] = page_node

                # Approximate token count (1 token ≈ 4 chars)
                p_tokens = max(1, len(block.text) // 4)
                start_tok = token_counter
                token_counter += p_tokens

                para_node = ParagraphNode(
                    paragraph_id=block.id,
                    page_number=page_num,
                    text=block.text,
                    token_count=p_tokens,
                    token_start_idx=start_tok,
                    token_end_idx=token_counter,
                    bbox=block.bbox,
                    chunk_type=block.block_type,
                )
                pages_in_section[page_num].paragraphs.append(para_node)

            section_node = SectionNode(
                section_id=sec_id,
                heading=sec_heading,
                section_type=sec_type,
                level=sec_level,
                pages=list(pages_in_section.values()),
                landmark_token_index=sec_landmark_idx,
            )
            sections.append(section_node)

        return DocumentMemoryTree(
            document_id=document_id,
            title=title,
            total_pages=raw_document.total_pages,
            domain="general",
            sections=sections,
            references=references,
            document_landmark_index=doc_landmark_idx,
            total_tokens=token_counter,
        )
