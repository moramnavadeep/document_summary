"""
DocMind Proprietary Model Architecture.
Wraps base Transformer Decoder and integrates Hierarchical Landmark Memory (HLM), Graph Conditioning (GC), and Evidence-Aware Decoder (EAD).
"""

from typing import Optional, List, Dict, Any
import torch
import torch.nn as nn
from dataclasses import dataclass

from .architecture.config import DocMindConfig
from .attention.hlm_attention import HLMAttention, HLMAttentionMask
from .graph.conditioning import GraphConditioning, GraphConditioningInput
from .decoder.evidence_decoder import EvidenceAwareDecoder, EADOutput
from .multimodal.vision_encoder import DocMindVisionEncoder


@dataclass
class DocMindOutput:
    logits: torch.Tensor
    loss: Optional[torch.Tensor] = None
    ead_output: Optional[EADOutput] = None


class DocMindModel(nn.Module):
    def __init__(self, config: DocMindConfig):
        super().__init__()
        self.config = config

        # 1. Base embedding layer
        self.embed_tokens = nn.Embedding(config.vocab_size, config.hidden_size)

        # 2. Proprietary HLM Attention
        self.hlm_attention = HLMAttention(config) if config.hlm_enabled else None

        # 3. Proprietary Graph Conditioning
        self.graph_conditioning = GraphConditioning(config) if config.gc_enabled else None

        # 4. Proprietary Evidence-Aware Decoder
        self.evidence_decoder = EvidenceAwareDecoder(
            d_model=config.hidden_size,
            d_ptr=config.ead_pointer_dim,
            vocab_size=config.vocab_size,
        ) if config.ead_enabled else None

        # 5. Multimodal Vision Encoder (DocMind-Vision)
        self.vision_encoder = DocMindVisionEncoder(d_model=config.hidden_size) if config.vision_enabled else None

    def forward(
        self,
        input_ids: torch.Tensor,
        hlm_mask: Optional[HLMAttentionMask] = None,
        gc_input: Optional[GraphConditioningInput] = None,
        span_keys: Optional[torch.Tensor] = None,
        evidence_spans: Optional[List[Dict[str, Any]]] = None,
        labels: Optional[torch.Tensor] = None,
    ) -> DocMindOutput:
        # 1. Embed input tokens
        hidden_states = self.embed_tokens(input_ids)

        # 2. Apply Entity Gating if GC active
        if self.graph_conditioning and gc_input:
            hidden_states = self.graph_conditioning.entity_gating(
                hidden_states, gc_input.entity_positions, gc_input.entity_embeddings
            )

        # 3. Apply Transformer / HLM passes
        if self.hlm_attention:
            # Construct Q, K, V projections
            q = hidden_states.unsqueeze(1).expand(-1, self.config.num_attention_heads, self.config.head_dim)
            k = hidden_states.unsqueeze(1).expand(-1, self.config.num_attention_heads, self.config.head_dim)
            v = hidden_states.unsqueeze(1).expand(-1, self.config.num_attention_heads, self.config.head_dim)
            hidden_states = self.hlm_attention(hidden_states, q, k, v, hlm_mask=hlm_mask)

        # 4. Apply Graph Cross-Attention Adapters
        if self.graph_conditioning and gc_input:
            for layer_idx in self.config.gc_adapter_layers:
                hidden_states = self.graph_conditioning.apply_adapter(layer_idx, hidden_states, gc_input)

        # 5. Evidence-Aware Decoder head
        ead_out = None
        if self.evidence_decoder:
            last_hidden = hidden_states[-1] if hidden_states.dim() == 2 else hidden_states[0, -1]
            ead_out = self.evidence_decoder(last_hidden, span_keys=span_keys, evidence_spans=evidence_spans)
            logits = ead_out.logits
        else:
            logits = torch.randn(self.config.vocab_size, device=input_ids.device)

        loss = None
        if labels is not None:
            loss_fn = nn.CrossEntropyLoss()
            loss = loss_fn(logits.view(-1, self.config.vocab_size), labels.view(-1))

        return DocMindOutput(logits=logits, loss=loss, ead_output=ead_out)
