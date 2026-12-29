"""Example client for the grading API. Does not call the network unless run directly."""

from __future__ import annotations

from urllib.parse import quote

BASE_URL = "https://example.invalid/grade_url"
SAMPLE_IMAGE_URL = "https://images.example.invalid/sample-card.jpg"


def build_grade_url(base_url: str = BASE_URL, image_url: str = SAMPLE_IMAGE_URL) -> str:
    return f"{base_url}?image_url={quote(image_url, safe='')}"


if __name__ == "__main__":
    print(build_grade_url())
