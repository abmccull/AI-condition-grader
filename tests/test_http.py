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
    response.status_code = 200
    response.iter_content.return_value = [b"x" * (16 * 1024 * 1024)]
    response.raise_for_status.return_value = None

    with (
        patch("mintcondition.http.validate_public_http_url", side_effect=lambda url: url),
        patch("mintcondition.http.requests.get", return_value=response),
        pytest.raises(UnsafeURLError, match="maximum allowed size"),
    ):
        fetch_bytes("https://example.com/card.jpg")
    response.close.assert_called()


def test_fetch_bytes_validates_redirect_before_following() -> None:
    redirect = MagicMock()
    redirect.status_code = 302
    redirect.headers = {"Location": "http://127.0.0.1/secret"}

    def fake_validate(url: str) -> str:
        if "127.0.0.1" in url:
            raise UnsafeURLError("URL resolves to a private or local address")
        return url

    with (
        patch("mintcondition.http.validate_public_http_url", side_effect=fake_validate),
        patch("mintcondition.http.requests.get", return_value=redirect) as get_mock,
        pytest.raises(UnsafeURLError, match="private or local"),
    ):
        fetch_bytes("https://example.com/card.jpg")

    get_mock.assert_called_once()
    redirect.close.assert_called()


def test_fetch_bytes_follows_validated_redirect() -> None:
    redirect = MagicMock()
    redirect.status_code = 302
    redirect.headers = {"Location": "https://cdn.example.com/card.jpg"}

    final = MagicMock()
    final.status_code = 200
    final.iter_content.return_value = [b"image-bytes"]
    final.raise_for_status.return_value = None

    with (
        patch("mintcondition.http.validate_public_http_url", side_effect=lambda url: url),
        patch("mintcondition.http.requests.get", side_effect=[redirect, final]) as get_mock,
    ):
        assert fetch_bytes("https://example.com/card.jpg") == b"image-bytes"

    assert get_mock.call_count == 2
    assert get_mock.call_args_list[1].args[0] == "https://cdn.example.com/card.jpg"
