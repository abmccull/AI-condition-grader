"""Nightly job: scrape recent ungraded eBay listings, grade them, and log results.

This script is historical research tooling. It is not scheduled by this repository.
Run it only with permission to access the target site, and never as a production
trading or purchasing workflow.
"""

from __future__ import annotations

import datetime
import sys
import time
from io import BytesIO
from pathlib import Path

import bs4

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mintcondition.ebay import extract_image_url
from mintcondition.http import fetch_bytes, fetch_text
from mintcondition.logging_db import connect, init_cron_log, log_cron_card
from mintcondition.model import load_model
from mintcondition.predict import predict_image

CRON_DIR = Path(__file__).resolve().parent
DB_PATH = CRON_DIR / "cron.db"
LISTING_INDEX_URL = (
    "https://www.ebay.com/b/Ungraded-Single-Baseball-Cards/213/bn_16986411?rt=nc&_sop=10"
)


def parse_listing_links(html: str) -> list[str]:
    soup = bs4.BeautifulSoup(html, "html.parser")
    links = soup.find_all("a", {"class": "s-item__link"})
    hrefs: list[str] = []
    for link in links:
        href = link.get("href")
        if href:
            hrefs.append(href)
    return hrefs


def parse_price(html: str) -> float:
    soup = bs4.BeautifulSoup(html, "html.parser")
    price_span = soup.find("span", {"id": "prcIsum"})
    if price_span is None or not price_span.has_attr("content"):
        raise ValueError("could not find listing price")
    return float(price_span["content"])


def parse_title(auction_url: str) -> str:
    return auction_url.split("/itm/")[1].split("/")[0]


def grade_listing(model, auction_url: str) -> tuple[int, str, float, float, str]:
    auction_html = fetch_text(auction_url)
    price = parse_price(auction_html)
    title = parse_title(auction_url)
    image_url = extract_image_url(auction_html)
    image_bytes = fetch_bytes(image_url)
    grade_index, grade_label, confidence = predict_image(model, BytesIO(image_bytes))
    return grade_index, grade_label, confidence, price, title


def run_cron(max_listings: int = 100, pause_seconds: float = 0.25) -> int:
    conn = connect(DB_PATH)
    init_cron_log(conn)
    model = load_model()

    html = fetch_text(LISTING_INDEX_URL)
    auction_links = parse_listing_links(html)[:max_listings]
    written = 0

    for auction_url in auction_links:
        try:
            grade_index, _grade_label, confidence, price, title = grade_listing(model, auction_url)
            log_cron_card(
                conn,
                url=auction_url,
                grade=grade_index,
                title=title,
                price=price,
                confidence=confidence,
                access_date_utc=datetime.datetime.now(datetime.UTC).timestamp(),
            )
            written += 1
            print(title)
        except Exception as exc:
            print(exc)
        time.sleep(pause_seconds)

    conn.close()
    return written


if __name__ == "__main__":
    run_cron()
