"""Image loading and tensor preprocessing for the grading model."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import numpy as np
import torch
from PIL import Image
from torchvision import transforms

IMAGE_SIZE = (255, 255)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

ImageSource = str | Path | bytes | BinaryIO | Image.Image


def _open_image(source: ImageSource) -> Image.Image:
    if isinstance(source, Image.Image):
        return source
    if isinstance(source, (bytes, bytearray)):
        return Image.open(BytesIO(source))
    return Image.open(source)


def load_rgb_image(source: ImageSource) -> Image.Image:
    """Open an image and convert it to 3-channel RGB."""
    image = _open_image(source)
    return image.convert("RGB")


def load_and_preprocess_img(source: ImageSource) -> torch.Tensor:
    """Load an image and return a normalized batch tensor of shape (1, 3, 255, 255).

    Matches the inference path used by the original Streamlit app:
    resize to 255x255, channel-first layout, ImageNet mean/std normalization.
    """
    image = load_rgb_image(source)
    image = image.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)

    array = np.asarray(image)
    if array.shape != (IMAGE_SIZE[1], IMAGE_SIZE[0], 3):
        raise ValueError(f"expected RGB image of shape (255, 255, 3), got {array.shape}")

    tensor = torch.from_numpy(array.transpose(2, 0, 1).copy()).float()
    normalize = transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
    tensor = normalize(tensor)
    return tensor.unsqueeze(0)
