"""Shared fixtures for Mint Condition tests."""

from __future__ import annotations

from io import BytesIO

import pytest
import torch
from PIL import Image
from torch import nn


class TinyGradeModel(nn.Module):
    """Small CNN that returns 5 grade logits and supports input gradients."""

    def __init__(self) -> None:
        super().__init__()
        self.conv = nn.Conv2d(3, 4, kernel_size=3, padding=1)
        self.head = nn.Linear(4, 5)

    def forward(self, batch: torch.Tensor) -> torch.Tensor:
        features = torch.relu(self.conv(batch)).mean(dim=(2, 3))
        return self.head(features)


@pytest.fixture
def rgb_image() -> Image.Image:
    image = Image.new("RGB", (80, 120), color=(180, 40, 40))
    return image


@pytest.fixture
def rgb_image_bytes(rgb_image: Image.Image) -> BytesIO:
    buffer = BytesIO()
    rgb_image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


@pytest.fixture
def grade_model() -> TinyGradeModel:
    torch.manual_seed(0)
    model = TinyGradeModel()
    model.eval()
    return model
