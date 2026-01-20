from __future__ import annotations

from typing import Dict, List

from src.normalize import normalize_record
from src.utils import get_json


def scrape_socrata_search(source: Dict[str, str]) -> List[Dict[str, str]]:
    base_url = source["base_url"]
    keywords = source.get("keywords", [])
    records: List[Dict[str, str]] = []
    seen_ids = set()

    for keyword in keywords:
        payload = {
            "q": keyword,
            "limit": 50,
            "page": 1,
        }
        response = get_json(base_url, params=payload)
        results = response.get("results", [])
        for result in results:
            resource = result.get("resource", {})
            item_id = resource.get("id") or result.get("id")
            if not item_id or item_id in seen_ids:
                continue
            seen_ids.add(item_id)
            record = {
                "item_id": item_id,
                "title": resource.get("name") or result.get("name") or "",
                "summary": resource.get("description") or result.get("description") or "",
                "url": result.get("link") or resource.get("link") or "",
                "published_at": resource.get("updatedAt") or "",
                "location": "Dallas, TX",
                "category": keyword,
                "data_type": "dataset",
            }
            records.append(normalize_record(source["id"], source["name"], record))

    return records
