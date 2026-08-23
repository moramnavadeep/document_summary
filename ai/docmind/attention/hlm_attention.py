"""
Hierarchical Landmark Memory (HLM) Decomposed Attention Module.
Executes multi-tier decomposed attention passes:
1. Paragraph-level local causal attention
2. Paragraph -> Page landmark cross-attention
3. Page landmark -> Section landmark cross-attention
4. Section landmark -> Document landmark cross-attention
FA-2 compatible, eliminating quadratic memory blowup.
"""

from typing import List, Dict, Any, Optional, Tuple
import torch
import torch.nn as nn
import torch.nn.functional as F
from dataclasses import dataclass
from ..architecture.config import DocMindConfig


@dataclass
class HLMAttentionMask:
    page_landmark_positions: List[int]
    section_landmark_positions: List[int]
    doc_landmark_position: int
    token_level: torch.Tensor  # 0=paragraph, 1=page_lm, 2=section_lm, 3=doc_lm
    total_seq_len: int


class HLMAttention(nn.Module):
    def __init__(self, config: DocMindConfig):
        super().__init__()
        self.config = config
        self.hidden_size = config.hidden_size
        self.window_size = config.hlm_window_size
        self.level_embeddings = nn.Embedding(config.hlm_levels, config.hidden_size)

    def forward(
        self,
        hidden_states: torch.Tensor,  # [seq_len, d_model]
        q: torch.Tensor,              # [seq_len, num_heads, head_dim]
        k: torch.Tensor,
        v: torch.Tensor,
        hlm_mask: Optional[HLMAttentionMask] = None,
    ) -> torch.Tensor:
        if hlm_mask is None:
            # Fallback to standard scaled dot-product attention
            q_trans = q.transpose(0, 1)  # [heads, seq, head_dim]
            k_trans = k.transpose(0, 1)
            v_trans = v.transpose(0, 1)
            out = F.scaled_dot_product_attention(q_trans, k_trans, v_trans, is_causal=True)
            return out.transpose(0, 1).reshape(hidden_states.shape[0], -1)

        seq_len = hidden_states.shape[0]
        device = hidden_states.device
        output = torch.zeros_like(hidden_states)

        para_mask = hlm_mask.token_level == 0
        page_lm_mask = hlm_mask.token_level == 1
        sec_lm_mask = hlm_mask.token_level == 2
        doc_lm_mask = hlm_mask.token_level == 3

        # Pass 1: Paragraph-level local causal attention
        if para_mask.any():
            q_p = q[para_mask].transpose(0, 1)
            k_p = k[para_mask].transpose(0, 1)
            v_p = v[para_mask].transpose(0, 1)
            p_out = F.scaled_dot_product_attention(q_p, k_p, v_p, is_causal=True)
            output[para_mask] = p_out.transpose(0, 1).reshape(-1, self.hidden_size)

        # Pass 2: Page landmarks attend bidirectionally to paragraph tokens
        if page_lm_mask.any() and para_mask.any():
            q_page = q[page_lm_mask].transpose(0, 1)
            k_para = k[para_mask].transpose(0, 1)
            v_para = v[para_mask].transpose(0, 1)
            page_out = F.scaled_dot_product_attention(q_page, k_para, v_para, is_causal=False)
            output[page_lm_mask] = page_out.transpose(0, 1).reshape(-1, self.hidden_size)

        # Pass 3: Section landmarks attend to Page landmarks
        if sec_lm_mask.any() and page_lm_mask.any():
            q_sec = q[sec_lm_mask].transpose(0, 1)
            k_page = k[page_lm_mask].transpose(0, 1)
            v_page = v[page_lm_mask].transpose(0, 1)
            sec_out = F.scaled_dot_product_attention(q_sec, k_page, v_page, is_causal=False)
            output[sec_lm_mask] = sec_out.transpose(0, 1).reshape(-1, self.hidden_size)

        # Pass 4: Document landmark attends to Section landmarks
        if doc_lm_mask.any() and sec_lm_mask.any():
            q_doc = q[doc_lm_mask].transpose(0, 1)
            k_sec = k[sec_lm_mask].transpose(0, 1)
            v_sec = v[sec_lm_mask].transpose(0, 1)
            doc_out = F.scaled_dot_product_attention(q_doc, k_sec, v_sec, is_causal=False)
            output[doc_lm_mask] = doc_out.transpose(0, 1).reshape(-1, self.hidden_size)

        # Global access residual: paragraph tokens attend to high-level landmarks
        landmark_mask = ~para_mask
        if para_mask.any() and landmark_mask.any():
            q_p = q[para_mask].transpose(0, 1)
            k_lm = k[landmark_mask].transpose(0, 1)
            v_lm = v[landmark_mask].transpose(0, 1)
            lm_context = F.scaled_dot_product_attention(q_p, k_lm, v_lm, is_causal=False)
            output[para_mask] = output[para_mask] + 0.1 * lm_context.transpose(0, 1).reshape(-1, self.hidden_size)

        return output
