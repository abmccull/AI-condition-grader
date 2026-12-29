"""Parse eBay listing URLs and extract a card image."""

from __future__ import annotations

import re
from io import BytesIO
from urllib.parse import urlparse

from mintcondition.http import UnsafeURLError, fetch_bytes, fetch_text

EBAY_HOST_SUFFIXES = (
    "ebay.com",
    "ebay.to",
    "ebayimg.com",
)

IMAGE_URL_PATTERNS = (
    re.compile(r"bigImage\.src\s{0,2}=\s{0,2}'(?P<url>https?://[^']+)'"),
    re.compile(r'"image"\s*:\s*"(?P<url>https?://[^"]+ebayimg[^"]+)"'),
    re.compile(r'property="og:image"\s+content="(?P<url>https?://[^"]+)"'),
    re.compile(r'content="(?P<url>https?://[^"]+)"\s+property="og:image"'),
)


def _hostname_allowed(hostname: str | None, suffixes: tuple[str, ...] = EBAY_HOST_SUFFIXES) -> bool:
    if not hostname:
        return False
    host = hostname.lower().rstrip(".")
    return any(host == suffix or host.endswith("." + suffix) for suffix in suffixes)


def is_ebay_listing_url(url: str) -> bool:
    parsed = urlparse(url.strip())
    return parsed.scheme in {"http", "https"} and _hostname_allowed(parsed.hostname)


def extract_image_url(html: str) -> str:
    """Return the first card image URL found in listing HTML."""
    for pattern in IMAGE_URL_PATTERNS:
        match = pattern.search(html)
        if match:
            return match.group("url")
    raise ValueError("could not find a card image on that listing page")


def download_listing_image(listing_url: str) -> BytesIO:
    """Fetch an eBay listing and return the card image bytes."""
    if not is_ebay_listing_url(listing_url):
        raise UnsafeURLError("only eBay listing URLs are supported")
    html = fetch_text(listing_url)
    image_url = extract_image_url(html)
    parsed_image = urlparse(image_url)
    if not _hostname_allowed(parsed_image.hostname):
        raise UnsafeURLError("listing image host is not an eBay image host")
    image_bytes = fetch_bytes(image_url)
    return BytesIO(image_bytes)
