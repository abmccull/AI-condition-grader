"""HTTP helpers with timeouts and SSRF protections."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests

DEFAULT_TIMEOUT_SECONDS = 10
MAX_DOWNLOAD_BYTES = 15 * 1024 * 1024
MAX_REDIRECTS = 5
ALLOWED_SCHEMES = {"http", "https"}
REDIRECT_STATUS_CODES = {301, 302, 303, 307, 308}


class UnsafeURLError(ValueError):
    """Raised when a URL is not safe to fetch from the grading app."""


def _is_public_ip(ip_text: str) -> bool:
    ip = ipaddress.ip_address(ip_text)
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_public_http_url(url: str) -> str:
    """Reject non-HTTP URLs and hosts that resolve to private or local addresses."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ALLOWED_SCHEMES:
        raise UnsafeURLError("URL must start with http:// or https://")
    if not parsed.hostname:
        raise UnsafeURLError("URL is missing a hostname")
    if parsed.username or parsed.password:
        raise UnsafeURLError("URL must not include credentials")

    hostname = parsed.hostname
    try:
        addrinfo = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror as exc:
        raise UnsafeURLError(f"could not resolve host {hostname}") from exc

    for info in addrinfo:
        ip_text = str(info[4][0])
        if not _is_public_ip(ip_text):
            raise UnsafeURLError("URL resolves to a private or local address")
    return url.strip()


def _read_response_bytes(response: requests.Response) -> bytes:
    chunks: list[bytes] = []
    total = 0
    for chunk in response.iter_content(chunk_size=64 * 1024):
        if not chunk:
            continue
        total += len(chunk)
        if total > MAX_DOWNLOAD_BYTES:
            raise UnsafeURLError("download exceeded the maximum allowed size")
        chunks.append(chunk)
    return b"".join(chunks)


def fetch_bytes(url: str, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> bytes:
    """GET a public HTTP(S) URL and return the response body.

    Redirects are followed manually so each hop is validated before the next
    request is issued.
    """
    current_url = validate_public_http_url(url)
    for _ in range(MAX_REDIRECTS + 1):
        response = requests.get(
            current_url,
            timeout=timeout,
            allow_redirects=False,
            stream=True,
        )
        try:
            if response.status_code in REDIRECT_STATUS_CODES:
                location = response.headers.get("Location")
                if not location:
                    raise UnsafeURLError("redirect response is missing a Location header")
                current_url = validate_public_http_url(urljoin(current_url, location))
                continue
            response.raise_for_status()
            return _read_response_bytes(response)
        finally:
            response.close()
    raise UnsafeURLError("too many redirects")


def fetch_text(url: str, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> str:
    """GET a public HTTP(S) URL and return decoded text."""
    return fetch_bytes(url, timeout=timeout).decode("utf-8", errors="replace")
