"""
Table Extractor module using pdfplumber.
Extracts table grids, formats markdown representations with DocMind structural tokens (<|table_start|>, <|table_end|>), and generates dense matrix schemas.
"""

from pathlib import Path
from typing import List, Optional
import pdfplumber
import structlog
from ..models import ExtractedTable, BoundingBox

logger = structlog.get_logger(__name__)


class TableExtractor:
    def extract_tables_from_pdf(self, pdf_path: Path, page_number: int) -> List[ExtractedTable]:
        tables: List[ExtractedTable] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if page_number > len(pdf.pages) or page_number < 1:
                    return []

                page = pdf.pages[page_number - 1]
                extracted = page.extract_tables()

                for table_matrix in extracted:
                    if not table_matrix or len(table_matrix) < 2:
                        continue

                    # Clean matrix cells
                    cleaned_matrix: List[List[str]] = []
                    for row in table_matrix:
                        cleaned_row = [str(cell).strip().replace("\n", " ") if cell is not None else "" for cell in row]
                        cleaned_matrix.append(cleaned_row)

                    headers = cleaned_matrix[0]
                    markdown_str = self.matrix_to_markdown(cleaned_matrix)

                    # Wrap with DocMind tokens
                    formatted_markdown = f"<|table_start|>\n{markdown_str}\n<|table_end|>"

                    tables.append(
                        ExtractedTable(
                            page_number=page_number,
                            bbox=BoundingBox(x0=0, y0=0, x1=float(page.width), y1=float(page.height)),
                            markdown_representation=formatted_markdown,
                            matrix=cleaned_matrix,
                            headers=headers,
                            num_rows=len(cleaned_matrix),
                            num_cols=len(headers),
                        )
                    )
        except Exception as e:
            logger.warning("Table extraction error", error=str(e), page=page_number)

        return tables

    def matrix_to_markdown(self, matrix: List[List[str]]) -> str:
        if not matrix:
            return ""

        headers = matrix[0]
        header_line = "| " + " | ".join(headers) + " |"
        sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"

        rows = []
        for row in matrix[1:]:
            # Match header column length
            padded_row = row + [""] * (len(headers) - len(row))
            rows.append("| " + " | ".join(padded_row[:len(headers)]) + " |")

        return "\n".join([header_line, sep_line] + rows)
