"""Tests for grade label mapping and logit conversion."""

from __future__ import annotations

import numpy as np
import pytest
from mintcondition.grades import GRADE_LABELS, grade_index_to_label, logits_to_prediction


def test_grade_labels_cover_five_classes() -> None:
    assert set(GRADE_LABELS) == {0, 1, 2, 3, 4}
    assert grade_index_to_label(4) == "Mint (PSA 9)"
    assert grade_index_to_label(0) == "Poor (PSA 1)"


def test_invalid_grade_index_raises() -> None:
    with pytest.raises(ValueError, match="grade index"):
        grade_index_to_label(9)


def test_logits_to_prediction_picks_argmax_and_confidence() -> None:
    logits = np.array([0.1, 0.2, 0.3, 0.4, 4.0])
    grade_index, label, confidence = logits_to_prediction(logits)
    assert grade_index == 4
    assert label == "Mint (PSA 9)"
    assert 50.0 < confidence <= 100.0


def test_logits_to_prediction_rejects_wrong_width() -> None:
    with pytest.raises(ValueError, match="expected 5 logits"):
        logits_to_prediction(np.array([1.0, 2.0]))
