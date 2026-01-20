from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Dict, List
from urllib.parse import urljoin, urlparse

from src.normalize import normalize_record
from src.scrapers.article_detail import enrich_records
from src.utils import get_text

DATE_PATTERNS = [
    re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s+\d{4}\b", re.IGNORECASE),
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),
]


class LinkContextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str]] = []
        self._current_href: str | None = None
        self._current_text_parts: list[str] = []
        self._last_text: str = ""
        self._current_context: str = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = None
        for key, value in attrs:
            if key == "href":
                href = value
                break
        if href:
            self._current_href = href
            self._current_text_parts = []
            self._current_context = self._last_text

    def handle_endtag(self, tag: str) -> None:
        if tag != "a":
            return
        if self._current_href:
            text = " ".join(part.strip() for part in self._current_text_parts if part.strip())
            self.links.append({
                "href": self._current_href,
                "text": text,
                "context": self._current_context,
            })
        self._current_href = None
        self._current_text_parts = []
        self._current_context = ""

    def handle_data(self, data: str) -> None:
        cleaned = data.strip()
        if cleaned:
            self._last_text = cleaned
        if self._current_href is not None:
            self._current_text_parts.append(data)


def extract_date(value: str) -> str:
    for pattern in DATE_PATTERNS:
        match = pattern.search(value)
        if match:
            return match.group(0)
    return ""


def scrape_news_links(source: Dict[str, str]) -> List[Dict[str, str]]:
    url = source["url"]
    max_items = int(source.get("max_items", 25))
    enrich = bool(source.get("enrich", False))
    max_enrich = int(source.get("max_enrich", 10))
    same_domain_only = bool(source.get("same_domain_only", False))
    allowed_domains = set(source.get("allowed_domains", []))
    include_patterns = [pattern.lower() for pattern in source.get("include_patterns", [])]
    exclude_patterns = [pattern.lower() for pattern in source.get("exclude_patterns", [])]
    exclude_urls = {item.rstrip("/") for item in source.get("exclude_urls", [])}
    path_prefixes = source.get("path_prefixes", [])
    ignore_schemes = set(source.get("ignore_schemes", ["mailto", "tel"]))

    html = get_text(url)
    parser = LinkContextExtractor()
    parser.feed(html)

    records: List[Dict[str, str]] = []
    seen = set()
    base_domain = urlparse(url).netloc.lower()

    for link in parser.links:
        href = link.get("href", "")
        text = link.get("text", "").strip()
        context = link.get("context", "").strip()
        if not href or href.startswith("#"):
            continue
        absolute = urljoin(url, href)
        parsed = urlparse(absolute)
        if parsed.scheme in ignore_schemes:
            continue
        if same_domain_only and parsed.netloc and parsed.netloc.lower() != base_domain:
            continue
        if allowed_domains and parsed.netloc and parsed.netloc.lower() not in allowed_domains:
            continue
        if path_prefixes and not any(parsed.path.startswith(prefix) for prefix in path_prefixes):
            continue
        haystack = f"{absolute} {text} {context}".lower()
        if include_patterns and not any(pattern in haystack for pattern in include_patterns):
            continue
        if exclude_patterns and any(pattern in haystack for pattern in exclude_patterns):
            continue
        if exclude_urls and absolute.rstrip("/") in exclude_urls:
            continue
        if absolute in seen:
            continue
        seen.add(absolute)

        published_at = extract_date(f"{text} {context}")
        record = {
            "item_id": absolute,
            "title": text or source.get("name", ""),
            "summary": context,
            "url": absolute,
            "published_at": published_at,
            "location": source.get("location", "Dallas, TX"),
            "category": source.get("category", "reference"),
            "data_type": source.get("data_type", "news_link"),
        }
        records.append(normalize_record(source["id"], source["name"], record))
        if len(records) >= max_items:
            break

    if enrich and records:
        return enrich_records(records, max_enrich=max_enrich)
    return records
