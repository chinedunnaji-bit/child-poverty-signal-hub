from __future__ import annotations

from typing import Dict, List

from src.normalize import normalize_record


def scrape_dallas_isd_headless(source: Dict[str, str]) -> List[Dict[str, str]]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run: pip install -r requirements-headless.txt && playwright install"
        ) from exc

    url = source["url"]
    max_items = int(source.get("max_items", 20))
    exclude_patterns = [pattern.lower() for pattern in source.get("exclude_patterns", [])]

    records: List[Dict[str, str]] = []
    seen = set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")

        links = page.query_selector_all("a[href*='/news/']")
        for link in links:
            href = link.get_attribute("href") or ""
            text = link.inner_text().strip()
            if not href:
                continue
            absolute = href if href.startswith("http") else f"https://www.dallasisd.org{href}"
            haystack = f"{absolute} {text}".lower()
            if exclude_patterns and any(pattern in haystack for pattern in exclude_patterns):
                continue
            if absolute in seen:
                continue
            seen.add(absolute)

            record = {
                "item_id": absolute,
                "title": text or source.get("name", ""),
                "summary": "",
                "url": absolute,
                "published_at": "",
                "location": source.get("location", "Dallas, TX"),
                "category": source.get("category", "schools"),
                "tags": "news",
                "data_type": "news_link",
            }
            records.append(normalize_record(source["id"], source["name"], record))
            if len(records) >= max_items:
                break

        browser.close()

    return records
