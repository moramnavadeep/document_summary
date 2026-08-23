"""
DocMind Model Registry.
Registers model family variants: DocMind-S (3B), DocMind-M (7B), DocMind-L (14B), DocMind-Research (14B), DocMind-Vision (7B).
"""

from typing import Dict, List
from .config import DocMindConfig


DOCMIND_S = DocMindConfig(
    model_id="docmind-s",
    base_model="Qwen/Qwen2.5-3B-Instruct",
    hidden_size=2048,
    num_layers=36,
    num_attention_heads=16,
    num_key_value_heads=8,
    intermediate_size=11008,
    max_position_embeddings=32768,
    gc_adapter_layers=[7, 15, 23, 31],
)

DOCMIND_M = DocMindConfig(
    model_id="docmind-m",
    base_model="Qwen/Qwen2.5-7B-Instruct",
    hidden_size=3584,
    num_layers=28,
    num_attention_heads=28,
    num_key_value_heads=4,
    intermediate_size=18944,
    max_position_embeddings=131072,
    gc_adapter_layers=[7, 15, 23],
)

DOCMIND_L = DocMindConfig(
    model_id="docmind-l",
    base_model="Qwen/Qwen2.5-14B-Instruct",
    hidden_size=5120,
    num_layers=48,
    num_attention_heads=40,
    num_key_value_heads=8,
    intermediate_size=13824,
    max_position_embeddings=131072,
    gc_adapter_layers=[7, 15, 23, 31, 39, 47],
)

DOCMIND_RESEARCH = DocMindConfig(
    model_id="docmind-research",
    base_model="Qwen/Qwen2.5-14B-Instruct",
    hidden_size=5120,
    num_layers=48,
    num_attention_heads=40,
    num_key_value_heads=8,
    intermediate_size=13824,
    max_position_embeddings=131072,
    gc_adapter_layers=[7, 15, 23, 31, 39, 47],
)

DOCMIND_VISION = DocMindConfig(
    model_id="docmind-vision",
    base_model="Qwen/Qwen2.5-7B-Instruct",
    hidden_size=3584,
    num_layers=28,
    num_attention_heads=28,
    num_key_value_heads=4,
    intermediate_size=18944,
    max_position_embeddings=131072,
    vision_enabled=True,
    use_h_reducer=True,
    gc_adapter_layers=[7, 15, 23],
)


class ModelRegistry:
    _CONFIGS: Dict[str, DocMindConfig] = {
        "docmind-s": DOCMIND_S,
        "docmind-m": DOCMIND_M,
        "docmind-l": DOCMIND_L,
        "docmind-research": DOCMIND_RESEARCH,
        "docmind-vision": DOCMIND_VISION,
    }

    @classmethod
    def get(cls, model_id: str) -> DocMindConfig:
        if model_id not in cls._CONFIGS:
            raise KeyError(f"Model ID '{model_id}' not found in registry. Available: {list(cls._CONFIGS.keys())}")
        return cls._CONFIGS[model_id]

    @classmethod
    def list_models(cls) -> List[str]:
        return list(cls._CONFIGS.keys())

    @classmethod
    def get_for_task(cls, task: str, doc_token_count: int = 0) -> str:
        task_lower = task.lower()
        if any(w in task_lower for w in ["vision", "image", "chart", "table", "scan"]):
            return "docmind-vision"
        elif any(w in task_lower for w in ["research", "paper", "scientific", "hypothesis"]):
            return "docmind-research"
        elif doc_token_count > 50_000:
            return "docmind-l"
        elif doc_token_count > 10_000:
            return "docmind-m"
        else:
            return "docmind-s"
