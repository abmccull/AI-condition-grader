"""Tests for URL validation and download helpers."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from mintcondition.http import UnsafeURLError, fetch_bytes, validate_public_http_url


def test_validate_rejects_credentials_and_missing_host() -> None:
    with pytest.raises(UnsafeURLError, match="credentials"):
        validate_public_http_url("https://user:pass@example.com/card.jpg")
    with pytest.raises(UnsafeURLError, match="hostname"):
        validate_public_http_url("https:///no-host")


def test_validate_rejects_unresolvable_host() -> None:
    with pytest.raises(UnsafeURLError):
        validate_public_http_url("https://this-host-should-not-exist.invalid/card.jpg")


def test_fetch_bytes_rejects_oversized_download() -> None:
    response = MagicMock()
    response.url = "https://example.com/card.jpg"
    response.iter_content.return_value = [b"x" * (16 * 1024 * 1024)]
    response.raise_for_status.return_value = None

    with (
        patch("mintcondition.http.validate_public_http_url", side_effect=lambda url: url),
        patch("mintcondition.http.requests.get", return_value=response),
        pytest.raises(UnsafeURLError, match="maximum allowed size"),
    ):
        fetch_bytes("https://example.com/card.jpg")
