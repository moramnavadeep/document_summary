"""
Equation Detector module.
Extracts mathematical formulas, LaTeX spans, and formats them with DocMind tokens (<|equation_start|>, <|equation_end|>).
"""

from typing import List
import re
from ..models import EquationSpan, EquationType


class EquationDetector:
    def __init__(self):
        # Patterns for inline and display LaTeX equations
        self.display_eq_pattern = re.compile(r"(\$\$.*?\$\$|\\\[.*?\\\]|\\begin\{equation\}.*?\\end\{equation\})", re.DOTALL)
        self.inline_eq_pattern = re.compile(r"(\$(?!\$).*?\$|\\\(.*?\\\))")

    def detect_equations_in_text(self, text: str, page_number: int) -> List[EquationSpan]:
        equations: List[EquationSpan] = []

        # 1. Display equations
        for match in self.display_eq_pattern.finditer(text):
            raw_eq = match.group(1).strip()
            clean_latex = self.clean_latex(raw_eq)
            equations.append(
                EquationSpan(
                    page_number=page_number,
                    latex_code=clean_latex,
                    equation_type=EquationType.DISPLAY,
                )
            )

        # 2. Inline equations
        for match in self.inline_eq_pattern.finditer(text):
            raw_eq = match.group(1).strip()
            clean_latex = self.clean_latex(raw_eq)
            equations.append(
                EquationSpan(
                    page_number=page_number,
                    latex_code=clean_latex,
                    equation_type=EquationType.INLINE,
                )
            )

        return equations

    def clean_latex(self, raw_eq: str) -> str:
        # Strip $$ or $ or \[ \]
        cleaned = raw_eq
        if cleaned.startswith("$$") and cleaned.endswith("$$"):
            cleaned = cleaned[2:-2]
        elif cleaned.startswith("$") and cleaned.endswith("$"):
            cleaned = cleaned[1:-1]
        elif cleaned.startswith("\\[") and cleaned.endswith("\\]"):
            cleaned = cleaned[2:-2]
        return cleaned.strip()

    def format_with_tokens(self, latex_code: str) -> str:
        return f"<|equation_start|>{latex_code}<|equation_end|>"
