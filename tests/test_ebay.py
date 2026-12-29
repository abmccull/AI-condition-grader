"""Tests for eBay URL parsing and HTML image extraction."""

from __future__ import annotations

import pytest
from mintcondition.ebay import extract_image_url, is_ebay_listing_url
from mintcondition.http import UnsafeURLError, validate_public_http_url

LISTING_HTML = """
<html>
  <script>
    bigImage.src = 'https://i.ebayimg.com/images/g/abc/s-l1600.jpg';
  </script>
</html>
"""


def test_is_ebay_listing_url_accepts_ebay_hosts() -> None:
    assert is_ebay_listing_url("https://www.ebay.com/itm/123")
    assert is_ebay_listing_url("https://ebay.to/abc")
    assert not is_ebay_listing_url("https://example.com/itm/123")
    assert not is_ebay_listing_url("file:///etc/passwd")


def test_extract_image_url_from_legacy_markup() -> None:
    assert extract_image_url(LISTING_HTML) == "https://i.ebayimg.com/images/g/abc/s-l1600.jpg"


def test_extract_image_url_from_open_graph() -> None:
    html = '<meta property="og:image" content="https://i.ebayimg.com/images/g/xyz/s-l500.jpg">'
    assert extract_image_url(html).endswith("s-l500.jpg")


def test_extract_image_url_missing_raises() -> None:
    with pytest.raises(ValueError, match="could not find"):
        extract_image_url("<html></html>")


def test_validate_public_http_url_rejects_localhost() -> None:
    with pytest.raises(UnsafeURLError):
        validate_public_http_url("http://127.0.0.1/secret")
    with pytest.raises(UnsafeURLError):
        validate_public_http_url("file:///etc/passwd")
