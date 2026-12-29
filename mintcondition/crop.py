"""Helpers for cropping PSA labels off downloaded card photos."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def crop_label_from_top(image: NDArray[np.uint8], top_fraction: float = 1.0 / 3.0) -> NDArray[np.uint8]:
    """Remove the top fraction of a card image, where PSA labels usually sit.

    `image` is a numpy array in (height, width, channels) order.
    """
    if image.ndim != 3:
        raise ValueError(f"expected a HxWxC image array, got shape {image.shape}")
    height, width, _channels = image.shape
    new_top = int(height * top_fraction)
    cropped = image[new_top:, :, :]
    cropped_height, cropped_width = cropped.shape[:2]
    if cropped_height <= cropped_width:
        raise ValueError("cropped image is not taller than it is wide; likely a multi-card lot")
    return cropped
