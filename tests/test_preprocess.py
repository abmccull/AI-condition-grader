"""Tests for image preprocessing."""

from __future__ import annotations

from io import BytesIO

import torch
from mintcondition.preprocess import IMAGE_SIZE, load_and_preprocess_img, load_rgb_image
from PIL import Image


def test_load_rgb_image_converts_grayscale() -> None:
    gray = Image.new("L", (40, 60), color=128)
    rgb = load_rgb_image(gray)
    assert rgb.mode == "RGB"
    assert rgb.size == (40, 60)


def test_preprocess_returns_normalized_batch(rgb_image: Image.Image) -> None:
    batch = load_and_preprocess_img(rgb_image)
    assert isinstance(batch, torch.Tensor)
    assert tuple(batch.shape) == (1, 3, IMAGE_SIZE[1], IMAGE_SIZE[0])
    assert batch.dtype == torch.float32


def test_preprocess_accepts_bytes_and_paths(tmp_path, rgb_image: Image.Image) -> None:
    path = tmp_path / "card.png"
    rgb_image.save(path)
    from_path = load_and_preprocess_img(path)
    buffer = BytesIO()
    rgb_image.save(buffer, format="PNG")
    from_bytes = load_and_preprocess_img(buffer.getvalue())
    assert torch.allclose(from_path, from_bytes)
