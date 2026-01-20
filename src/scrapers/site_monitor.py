from __future__ import annotations

import re
from typing import Dict, List

from src.normalize import normalize_record
from src.utils import get_text

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def scrape_site_monitor(source: Dict[str, str]) -> List[Dict[str, str]]:
    url = source["url"]
    html = get_text(url)

    title_match = TITLE_RE.search(html)
    title = ""
    if title_match:
        title = re.sub(r"\s+", " ", title_match.group(1)).strip()

    record = {
        "item_id": source.get("id"),
        "title": title or source.get("name", ""),
        "summary": f"Site monitor for {source.get('name', '')}",
        "url": url,
        "published_at": "",
        "location": source.get("location", "Dallas, TX"),
        "category": source.get("category", "reference"),
        "data_type": "site_status",
    }

    return [normalize_record(source["id"], source["name"], record)]
