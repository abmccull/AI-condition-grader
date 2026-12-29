"""Tests for model prediction and saliency."""

from __future__ import annotations

from mintcondition.predict import predict_image
from mintcondition.saliency import get_saliency_map
from PIL import Image


def test_predict_image_returns_label_and_confidence(grade_model, rgb_image: Image.Image) -> None:
    grade_index, label, confidence = predict_image(grade_model, rgb_image)
    assert grade_index in {0, 1, 2, 3, 4}
    assert "PSA" in label
    assert 0.0 <= confidence <= 100.0


def test_saliency_map_matches_image_size(grade_model, rgb_image: Image.Image) -> None:
    image_np, saliency = get_saliency_map(grade_model, rgb_image, grade_index=0)
    assert image_np.shape == (255, 255, 3)
    assert saliency.shape == (255, 255)
