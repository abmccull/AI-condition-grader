"""Vanilla gradient saliency maps for a predicted grade."""

from __future__ import annotations

from typing import Any

import numpy as np
import torch
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import gaussian_filter

from mintcondition.preprocess import (
    IMAGE_SIZE,
    ImageSource,
    load_and_preprocess_img,
    load_rgb_image,
)


def get_saliency_map(
    model: Any,
    source: ImageSource,
    grade_index: int,
    smooth_sigma: float = 10.0,
) -> tuple[NDArray[np.uint8], NDArray[np.floating]]:
    """Return (display RGB image, smoothed saliency map) for one card photo.

    Uses the max absolute input gradient across color channels, then a Gaussian
    blur. This replaces the unmaintained flashtorch Backprop helper while keeping
    the same visualization inputs the Streamlit app expects.
    """
    batch = load_and_preprocess_img(source)
    batch.requires_grad_(True)

    model.eval()
    with torch.set_grad_enabled(True):
        logits = model(batch)
        if grade_index < 0 or grade_index >= logits.shape[-1]:
            raise ValueError(f"grade_index {grade_index} is out of range for logits {tuple(logits.shape)}")
        score = logits[0, grade_index]
        model.zero_grad(set_to_none=True)
        if batch.grad is not None:
            batch.grad.zero_()
        score.backward()

    if batch.grad is None:
        raise RuntimeError("model did not produce input gradients for the saliency map")

    saliency = batch.grad.detach().abs().max(dim=1)[0][0].cpu().numpy()
    saliency = gaussian_filter(saliency, sigma=smooth_sigma)

    display = load_rgb_image(source).resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
    image_np = np.asarray(display, dtype=np.uint8)
    return image_np, saliency
