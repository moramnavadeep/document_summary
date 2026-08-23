"""
PyTorch Fully Sharded Data Parallel (FSDP) Configuration.
Provides memory-sharded data parallelism for 14B+ models.
"""

from typing import Dict, Any
import torch


def get_fsdp_policy(hidden_size: int = 3584) -> Dict[str, Any]:
    return {
        "sharding_strategy": "FULL_SHARD",
        "mixed_precision": {
            "param_dtype": torch.bfloat16,
            "reduce_dtype": torch.bfloat16,
            "buffer_dtype": torch.bfloat16,
        },
        "activation_checkpointing": True,
        "cpu_offload": False,
    }
