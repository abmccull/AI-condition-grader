"""Tests for the Chalice API helpers."""

from __future__ import annotations

import pytest
from api.app import grade_url, index
from api.query import build_grade_url
from chalice import BadRequestError


def test_index_health_payload() -> None:
    assert index() == {"status": "ok", "service": "mintcondition"}


def test_legacy_path_route_is_rejected() -> None:
    with pytest.raises(BadRequestError, match="Path-style image URLs"):
        grade_url("https://example.com/card.jpg")


def test_build_grade_url_encodes_query() -> None:
    url = build_grade_url(
        "https://example.invalid/grade_url",
        "https://images.example.invalid/a b.jpg",
    )
    assert "image_url=" in url
    assert " " not in url
