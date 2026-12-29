"""Tests for listing image download using mocked HTTP."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from mintcondition.ebay import download_listing_image
from mintcondition.http import UnsafeURLError


def test_download_listing_image_rejects_non_ebay_url() -> None:
    with pytest.raises(UnsafeURLError, match="eBay"):
        download_listing_image("https://example.com/listing")


def test_download_listing_image_reads_ebay_markup() -> None:
    html = "bigImage.src = 'https://i.ebayimg.com/images/g/abc/s-l1600.jpg';"
    image_bytes = b"fake-image-bytes"
    with (
        patch("mintcondition.ebay.fetch_text", return_value=html),
        patch("mintcondition.ebay.fetch_bytes", return_value=image_bytes),
    ):
        result = download_listing_image("https://www.ebay.com/itm/123")
    assert result.getvalue() == image_bytes


def test_download_listing_image_rejects_non_ebay_image_host() -> None:
    html = "bigImage.src = 'https://evil.example/card.jpg';"
    with (
        patch("mintcondition.ebay.fetch_text", return_value=html),
        pytest.raises(UnsafeURLError, match="eBay image host"),
    ):
        download_listing_image("https://www.ebay.com/itm/123")
