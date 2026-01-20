from __future__ import annotations

from typing import Dict, List

import feedparser

from src.normalize import normalize_record
from src.utils import get_text


def scrape_rss(source: Dict[str, str]) -> List[Dict[str, str]]:
    feed_url = source["feed_url"]
    feed_content = get_text(feed_url)
    parsed = feedparser.parse(feed_content)
    records: List[Dict[str, str]] = []

    for entry in parsed.entries:
        record = {
            "item_id": entry.get("id") or entry.get("link") or "",
            "title": entry.get("title") or "",
            "summary": entry.get("summary") or "",
            "url": entry.get("link") or "",
            "published_at": entry.get("published") or entry.get("updated") or "",
            "location": "Texas",
            "category": "policy",
            "data_type": "news",
        }
        records.append(normalize_record(source["id"], source["name"], record))

    return records
