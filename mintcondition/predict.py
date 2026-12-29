"""Run a grading model on a single card image."""

from __future__ import annotations

from typing import Any

import numpy as np
import torch

from mintcondition.grades import logits_to_prediction
from mintcondition.preprocess import ImageSource, load_and_preprocess_img


def predict_image(model: Any, source: ImageSource) -> tuple[int, str, float]:
    """Return (grade_index, grade_label, confidence_percent) for one image."""
    batch = load_and_preprocess_img(source)
    with torch.set_grad_enabled(False):
        output = model(batch)
        if isinstance(output, torch.Tensor):
            logits = output.detach().cpu().numpy()[0]
        else:
            logits = np.asarray(output)[0]
    return logits_to_prediction(logits)
