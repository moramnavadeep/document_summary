"""
DocMind Context Manager.
Assembles Context = Local Tokens + Document Memory (HLM) + Graph Memory (GC) + Retrieval chunks.
"""

from typing import List, Dict, Any, Optional
import torch
from dataclasses import dataclass
from ..attention.hlm_attention import HLMAttentionMask
from ..graph.conditioning import GraphConditioningInput
from ..tokenizer.docmind_tokenizer import DocMindTokenizer


@dataclass
class AssembledContext:
    token_ids: List[int]
    hlm_mask: Optional[HLMAttentionMask]
    gc_input: Optional[GraphConditioningInput]
    span_keys: Optional[torch.Tensor]
    evidence_spans: List[Dict[str, Any]]
    total_tokens: int


class DocMindContextManager:
    def __init__(self, tokenizer: DocMindTokenizer, max_context_len: int = 131_072):
        self.tokenizer = tokenizer
        self.max_context_len = max_context_len

    def assemble(
        self,
        query: str,
        retrieved_context: str = "",
        task_token: str = "<|task_qa|>",
        graph_input: Optional[GraphConditioningInput] = None,
    ) -> AssembledContext:
        full_text = f"{task_token}\n\n{retrieved_context}\n\nQuestion: {query}\nAnswer:"
        token_ids = self.tokenizer.encode(full_text)

        if len(token_ids) > self.max_context_len:
            token_ids = token_ids[:self.max_context_len]

        return AssembledContext(
            token_ids=token_ids,
            hlm_mask=None,
            gc_input=graph_input,
            span_keys=None,
            evidence_spans=[],
            total_tokens=len(token_ids),
        )
