"""
DocMind Graph Conditioning (GC) Module.
Integrates knowledge graph topologies directly into Transformer attention via:
1. Relative Random Walk Probabilities (RRWP) attention bias (GRIT-style)
2. Periodic Cross-Attention Graph Adapters
3. Entity Embedding Gating
"""

from typing import List, Tuple, Optional, Dict
import torch
import torch.nn as nn
from dataclasses import dataclass
from ..architecture.config import DocMindConfig


@dataclass
class GraphConditioningInput:
    node_embeddings: Optional[torch.Tensor] = None  # [N_graph, 256]
    rrwp_matrix: Optional[torch.Tensor] = None      # [N_graph, N_graph, 16]
    entity_positions: List[Tuple[int, int]] = None  # (start_token, end_token)
    entity_embeddings: Optional[torch.Tensor] = None # [N_entities, 256]


class RRWPAttentionBias(nn.Module):
    def __init__(self, rrwp_steps: int = 16, num_heads: int = 28):
        super().__init__()
        self.mlp = nn.Sequential(
            nn.Linear(rrwp_steps, 64),
            nn.GELU(),
            nn.Linear(64, num_heads),
        )

    def forward(self, rrwp_matrix: torch.Tensor) -> torch.Tensor:
        # rrwp_matrix: [N, N, steps] -> bias: [N, N, heads] -> [heads, N, N]
        bias = self.mlp(rrwp_matrix)
        return bias.permute(2, 0, 1)


class GraphCrossAttentionAdapter(nn.Module):
    def __init__(self, d_model: int, d_attn: int = 256):
        super().__init__()
        self.d_attn = d_attn
        self.scale = d_attn ** -0.5
        self.graph_proj = nn.Linear(256, d_model, bias=False)
        self.W_Q = nn.Linear(d_model, d_attn, bias=False)
        self.W_K = nn.Linear(d_model, d_attn, bias=False)
        self.W_V = nn.Linear(d_model, d_attn, bias=False)
        self.W_O = nn.Linear(d_attn, d_model, bias=False)
        self.layer_norm = nn.LayerNorm(d_model)

    def forward(self, doc_tokens: torch.Tensor, graph_nodes: Optional[torch.Tensor]) -> torch.Tensor:
        if graph_nodes is None or graph_nodes.shape[0] == 0:
            return doc_tokens

        graph_hidden = self.graph_proj(graph_nodes)
        q = self.W_Q(doc_tokens)
        k = self.W_K(graph_hidden)
        v = self.W_V(graph_hidden)

        attn_weights = torch.softmax((q @ k.T) * self.scale, dim=-1)
        attn_out = attn_weights @ v
        projected = self.W_O(attn_out)

        return self.layer_norm(doc_tokens + projected)


class EntityEmbeddingGating(nn.Module):
    def __init__(self, d_model: int, d_entity: int = 256):
        super().__init__()
        self.W_gate = nn.Linear(d_entity, d_model, bias=False)
        self.alpha = nn.Parameter(torch.zeros(1))

    def forward(
        self,
        hidden_states: torch.Tensor,
        entity_positions: Optional[List[Tuple[int, int]]],
        entity_embeddings: Optional[torch.Tensor],
    ) -> torch.Tensor:
        if not entity_positions or entity_embeddings is None:
            return hidden_states

        output = hidden_states.clone()
        gate = torch.sigmoid(self.alpha)

        for i, (start, end) in enumerate(entity_positions):
            if i >= entity_embeddings.shape[0]:
                break
            e_proj = self.W_gate(entity_embeddings[i])
            output[start:end] = output[start:end] + gate * e_proj.unsqueeze(0)

        return output


class GraphConditioning(nn.Module):
    def __init__(self, config: DocMindConfig):
        super().__init__()
        self.config = config
        self.rrwp_bias = RRWPAttentionBias(
            rrwp_steps=config.gc_rrwp_steps,
            num_heads=config.num_attention_heads,
        )
        self.adapters = nn.ModuleDict({
            str(layer): GraphCrossAttentionAdapter(config.hidden_size, config.gc_adapter_dim)
            for layer in config.gc_adapter_layers
        })
        self.entity_gating = EntityEmbeddingGating(config.hidden_size)

    def apply_adapter(self, layer_idx: int, hidden_states: torch.Tensor, gc_input: Optional[GraphConditioningInput]) -> torch.Tensor:
        key = str(layer_idx)
        if key not in self.adapters or gc_input is None or gc_input.node_embeddings is None:
            return hidden_states
        return self.adapters[key](hidden_states, gc_input.node_embeddings)
