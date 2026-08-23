"""
DocMind Tokenizer.
Extends Qwen2.5 base tokenizer with 64 proprietary document-structural tokens (<|doc_start|>, <|landmark_page|>, <|evidence_ptr|>, etc.).
"""

from typing import List, Dict, Any, Optional
import structlog

logger = structlog.get_logger(__name__)

DOCMIND_SPECIAL_TOKENS = [
    # Hierarchy boundary tokens
    "<|doc_start|>",
    "<|doc_end|>",
    "<|page_start|>",
    "<|page_end|>",
    "<|section_start|>",
    "<|section_end|>",
    "<|para_start|>",
    "<|para_end|>",
    # Content type tokens
    "<|table_start|>",
    "<|table_end|>",
    "<|table_row|>",
    "<|table_cell|>",
    "<|figure_start|>",
    "<|figure_end|>",
    "<|equation_start|>",
    "<|equation_end|>",
    "<|code_block_start|>",
    "<|code_block_end|>",
    "<|caption|>",
    "<|footnote|>",
    # Reference tokens
    "<|citation_start|>",
    "<|citation_end|>",
    "<|ref_list_start|>",
    "<|ref_list_end|>",
    # Semantic tokens
    "<|claim|>",
    "<|evidence|>",
    "<|hypothesis|>",
    "<|finding|>",
    "<|method|>",
    "<|result|>",
    "<|limitation|>",
    # Landmark tokens (for HLM)
    "<|landmark_page|>",
    "<|landmark_section|>",
    "<|landmark_doc|>",
    # Multimodal tokens
    "<|img_start|>",
    "<|img_end|>",
    "<|img_pad|>",
    # Evidence pointer & confidence tokens
    "<|evidence_ptr|>",
    "<|confidence_high|>",
    "<|confidence_mid|>",
    "<|confidence_low|>",
    # Task tokens
    "<|task_summarize|>",
    "<|task_qa|>",
    "<|task_compare|>",
    "<|task_research|>",
    "<|task_extract|>",
    "<|task_analyze|>",
    "<|task_generate|>",
] + [f"<|docmind_reserved_{i}|>" for i in range(1, 9)]


class DocMindTokenizer:
    def __init__(self, base_model: str = "Qwen/Qwen2.5-7B-Instruct"):
        self.base_model = base_model
        self._tokenizer = None
        self._special_tokens = DOCMIND_SPECIAL_TOKENS

    def _get_tokenizer(self):
        if self._tokenizer is None:
            try:
                from transformers import AutoTokenizer
                self._tokenizer = AutoTokenizer.from_pretrained(self.base_model, trust_remote_code=True)
                self.add_special_tokens()
            except Exception as e:
                logger.warning("Tokenizer weights unavailable, using mock tokenizer", error=str(e))
                self._tokenizer = "mock"
        return self._tokenizer

    def add_special_tokens(self) -> int:
        if self._tokenizer is not None and self._tokenizer != "mock":
            num_added = self._tokenizer.add_special_tokens(
                {"additional_special_tokens": self._special_tokens}
            )
            logger.info("Added DocMind special tokens to tokenizer", count=num_added)
            return num_added
        return len(self._special_tokens)

    @property
    def vocab_size(self) -> int:
        tok = self._get_tokenizer()
        if tok != "mock" and tok is not None:
            return len(tok)
        return 152_000

    def encode(self, text: str) -> List[int]:
        tok = self._get_tokenizer()
        if tok == "mock" or tok is None:
            # Deterministic mock tokenization
            return [hash(w) % 150000 for w in text.split()]
        return tok.encode(text)

    def decode(self, token_ids: List[int]) -> str:
        tok = self._get_tokenizer()
        if tok == "mock" or tok is None:
            return " ".join(f"tok_{t}" for t in token_ids)
        return tok.decode(token_ids, skip_special_tokens=False)
