from __future__ import annotations

import re
from typing import Dict, List
from urllib.parse import urljoin

from src.normalize import normalize_record
from src.utils import get_text

PDF_RE = re.compile(r"href=['\"]([^'\"]+\.pdf)['\"]", re.IGNORECASE)
LINK_RE = re.compile(r"href=['\"]([^'\"]+)['\"]", re.IGNORECASE)


def scrape_ntfb_food_assistance(source: Dict[str, str]) -> List[Dict[str, str]]:
    url = source["url"]
    html = get_text(url)

    records: List[Dict[str, str]] = []

    # Base record for the page itself
    records.append(
        normalize_record(
            source["id"],
            source["name"],
            {
                "item_id": url,
                "title": source.get("title", source.get("name", "")),
                "summary": source.get("summary", ""),
                "url": url,
                "published_at": "",
                "location": source.get("location", "North Texas"),
                "category": source.get("category", "food"),
                "tags": source.get("tags", ""),
                "data_type": source.get("data_type", "service_page"),
            },
        )
    )

    # Surface downloadable schedules or PDFs linked on the page.
    for match in PDF_RE.findall(html):
        pdf_url = urljoin(url, match)
        records.append(
            normalize_record(
                source["id"],
                source["name"],
                {
                    "item_id": pdf_url,
                    "title": "Schedule PDF",
                    "summary": "Schedule or resource document",
                    "url": pdf_url,
                    "published_at": "",
                    "location": source.get("location", "North Texas"),
                    "category": source.get("category", "food"),
                    "tags": "schedule",
                    "data_type": "schedule_pdf",
                },
            )
        )

    # Capture additional service links that mention pantry or distribution in the URL.
    for match in LINK_RE.findall(html):
        absolute = urljoin(url, match)
        if "pantry" not in absolute and "distribution" not in absolute:
            continue
        records.append(
            normalize_record(
                source["id"],
                source["name"],
                {
                    "item_id": absolute,
                    "title": "Service Link",
                    "summary": "Food assistance link",
                    "url": absolute,
                    "published_at": "",
                    "location": source.get("location", "North Texas"),
                    "category": source.get("category", "food"),
                    "tags": "food_assistance",
                    "data_type": "service_link",
                },
            )
        )

    return records
