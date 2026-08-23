"""
H-Reducer Table Encoder Module (from DocOwl 1.5).
Preserves horizontal row integrity and cell relationships for dense document tables.
"""

import torch
import torch.nn as nn


class HReducer(nn.Module):
    def __init__(self, d_visual: int = 1152, d_model: int = 3584, stride: int = 2):
        super().__init__()
        self.conv = nn.Conv1d(
            in_channels=d_visual,
            out_channels=d_visual,
            kernel_size=stride,
            stride=stride,
            padding=0,
        )
        self.projector = nn.Sequential(
            nn.Linear(d_visual, d_model),
            nn.GELU(),
            nn.Linear(d_model, d_model),
        )

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        # features: [n_tokens, d_visual]
        n, d = features.shape
        x = features.T.unsqueeze(0)  # [1, d, n]
        reduced = self.conv(x).squeeze(0).T  # [n//stride, d]
        return self.projector(reduced)
