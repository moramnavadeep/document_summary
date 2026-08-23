"""
Evidence-Aware Decoder (EAD) Module.
Integrates low-rank pointer projection (d_ptr=256) to dynamically select between freely generating next tokens vs citing exact document evidence spans.
"""

from typing import List, Dict, Any, Optional
import torch
import torch.nn as nn
import torch.nn.functional as F
from dataclasses import dataclass


@dataclass
class EADOutput:
    logits: torch.Tensor          # [vocab_size]
    ptr_scores: torch.Tensor      # [n_spans]
    gen_gate: torch.Tensor        # [1] scalar probability of generation vs copy
    evidence_spans: List[Dict[str, Any]]


class EvidenceAwareDecoder(nn.Module):
    def __init__(self, d_model: int, d_ptr: int = 256, vocab_size: int = 152_000):
        super().__init__()
        self.d_model = d_model
        self.d_ptr = d_ptr
        self.scale = d_ptr ** -0.5

        # Projections to low-rank pointer space
        self.W_ptr_down = nn.Linear(d_model, d_ptr, bias=False)
        self.W_ctx_down = nn.Linear(d_model, d_ptr, bias=False)
        self.W_gen = nn.Linear(d_model, 1, bias=True)

        # Standard vocabulary head
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)

    def precompute_span_keys(self, span_hidden_states: torch.Tensor) -> torch.Tensor:
        """Projects document evidence spans to pointer space. Precomputed once per query."""
        return self.W_ctx_down(span_hidden_states)  # [n_spans, d_ptr]

    def forward(
        self,
        hidden_state: torch.Tensor,       # [d_model]
        span_keys: Optional[torch.Tensor] = None, # [n_spans, d_ptr]
        evidence_spans: Optional[List[Dict[str, Any]]] = None,
    ) -> EADOutput:
        # 1. Standard vocabulary prediction
        logits = self.lm_head(hidden_state)

        # 2. Generation Gate
        gen_gate = torch.sigmoid(self.W_gen(hidden_state))

        # 3. Pointer Network Scores over evidence spans
        if span_keys is not None and span_keys.shape[0] > 0:
            h_ptr = self.W_ptr_down(hidden_state)  # [d_ptr]
            ptr_scores = F.softmax((h_ptr @ span_keys.T) * self.scale, dim=-1)  # [n_spans]
        else:
            ptr_scores = torch.zeros(0, device=hidden_state.device)

        return EADOutput(
            logits=logits,
            ptr_scores=ptr_scores,
            gen_gate=gen_gate,
            evidence_spans=evidence_spans or [],
        )
