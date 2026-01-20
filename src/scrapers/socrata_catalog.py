from __future__ import annotations

from typing import Dict, List

from src.normalize import normalize_record
from src.utils import get_json


MAX_PER_KEYWORD = 50


def scrape_socrata_catalog(source: Dict[str, str]) -> List[Dict[str, str]]:
    base_url = source["base_url"]
    keywords = source.get("keywords", [])
    domains = source.get("domains", [])
    search_context = source.get("search_context")

    records: List[Dict[str, str]] = []
    seen_ids = set()

    for keyword in keywords:
        params = {
            "q": keyword,
            "limit": MAX_PER_KEYWORD,
        }
        if domains:
            params["domains"] = ",".join(domains)
        if search_context:
            params["search_context"] = search_context

        response = get_json(base_url, params=params)
        results = response.get("results", [])

        for result in results:
            resource = result.get("resource", {})
            item_id = resource.get("id") or result.get("id")
            if not item_id or item_id in seen_ids:
                continue
            seen_ids.add(item_id)

            link = resource.get("permalink") or ""
            record = {
                "item_id": item_id,
                "title": resource.get("name") or "",
                "summary": resource.get("description") or "",
                "url": link,
                "published_at": resource.get("updatedAt") or "",
                "location": "Dallas, TX",
                "category": keyword,
                "data_type": resource.get("type") or "dataset",
            }
            records.append(normalize_record(source["id"], source["name"], record))

    return records
