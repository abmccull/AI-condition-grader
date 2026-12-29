"""Tests for crop helpers and experiment scoring."""

from __future__ import annotations

import numpy as np
import pytest
from mintcondition.crop import crop_label_from_top
from mintcondition.experiment import rating_change_direction


def test_crop_uses_height_not_width() -> None:
    image = np.zeros((90, 50, 3), dtype=np.uint8)
    image[:30] = 255
    cropped = crop_label_from_top(image)
    assert cropped.shape == (60, 50, 3)
    assert cropped.max() == 0


def test_crop_rejects_wide_lots() -> None:
    image = np.zeros((40, 80, 3), dtype=np.uint8)
    with pytest.raises(ValueError, match="taller"):
        crop_label_from_top(image)


def test_rating_change_direction() -> None:
    assert rating_change_direction(1, 1, 4) == "unchanged"
    assert rating_change_direction(1, 3, 4) == "toward"
    assert rating_change_direction(3, 1, 4) == "away"
    assert rating_change_direction(2, 4, 3) == "neither"
