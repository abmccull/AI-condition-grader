"""Grade labels and conversion from model logits to a prediction."""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from numpy.typing import NDArray
from scipy.special import softmax

# Inference mapping used by the Streamlit app and nightly cron job.
# Index 4 is the highest grade the 5-class model emits.
GRADE_LABELS: Mapping[int, str] = {
    4: "Mint (PSA 9)",
    3: "Near Mint (PSA 7)",
    2: "Excellent (PSA 5)",
    1: "Very Good (PSA 3)",
    0: "Poor (PSA 1)",
}

NUM_GRADES = len(GRADE_LABELS)


def grade_index_to_label(grade_index: int) -> str:
    """Return the human-readable label for a 0-4 grade index."""
    try:
        return GRADE_LABELS[int(grade_index)]
    except KeyError as exc:
        raise ValueError(f"grade index must be in 0-{NUM_GRADES - 1}, got {grade_index}") from exc


def logits_to_prediction(logits: NDArray[np.floating]) -> tuple[int, str, float]:
    """Convert a 1-D logit vector into (index, label, confidence percent)."""
    logits_1d = np.asarray(logits, dtype=np.float64).reshape(-1)
    if logits_1d.size != NUM_GRADES:
        raise ValueError(f"expected {NUM_GRADES} logits, got {logits_1d.size}")
    probs = softmax(logits_1d)
    grade_index = int(np.argmax(probs))
    confidence = float(100.0 * np.max(probs))
    return grade_index, grade_index_to_label(grade_index), confidence
