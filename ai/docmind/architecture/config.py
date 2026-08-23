"""
DocMind Model Configuration Dataclass.
Contains verified architectural parameters for Qwen2.5 base + DocMind proprietary HLM, GC, EAD, and Multimodal modules.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
import json
from pathlib import Path


@dataclass
class DocMindConfig:
    # Model Identity
    model_id: str
    base_model: str

    # Transformer Decoder Core
    hidden_size: int
    num_layers: int
    num_attention_heads: int
    num_key_value_heads: int
    intermediate_size: int
    vocab_size: int = 152_000
    max_position_embeddings: int = 131_072
    rope_theta: float = 1_000_000.0
    rms_norm_eps: float = 1e-6

    # Hierarchical Landmark Memory (HLM)
    hlm_enabled: bool = True
    hlm_levels: int = 4
    hlm_window_size: int = 256  # Local paragraph sliding window size

    # Graph Conditioning (GC)
    gc_enabled: bool = True
    gc_rrwp_steps: int = 16
    gc_adapter_layers: List[int] = field(default_factory=list)
    gc_adapter_dim: int = 256

    # Evidence-Aware Decoder (EAD)
    ead_enabled: bool = True
    ead_pointer_dim: int = 256

    # Multimodal Vision & Table (DocMind-Vision)
    vision_enabled: bool = False
    vision_encoder: str = "google/siglip-so400m-patch14-384"
    vision_dim: int = 1152  # Verified SigLIP-SO400M output dim
    vision_proj_hidden: int = 0
    use_h_reducer: bool = False

    def __post_init__(self):
        if self.vision_proj_hidden == 0:
            self.vision_proj_hidden = self.hidden_size

    @property
    def head_dim(self) -> int:
        return self.hidden_size // self.num_attention_heads

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()

    def save(self, path: Path):
        path.write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: Path) -> "DocMindConfig":
        return cls(**json.loads(path.read_text()))
