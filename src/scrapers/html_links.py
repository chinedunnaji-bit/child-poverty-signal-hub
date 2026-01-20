from __future__ import annotations

from html.parser import HTMLParser
from typing import Dict, List
from urllib.parse import urljoin, urlparse

from src.normalize import normalize_record
from src.utils import get_text


class LinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str]] = []
        self._current_href: str | None = None
        self._current_text_parts: list[str] = []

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

    def handle_endtag(self, tag: str) -> None:
        if tag != "a":
            return
        if self._current_href:
            text = " ".join(part.strip() for part in self._current_text_parts if part.strip())
            self.links.append({"href": self._current_href, "text": text})
        self._current_href = None
        self._current_text_parts = []

    def handle_data(self, data: str) -> None:
        if self._current_href is not None:
            self._current_text_parts.append(data)


def scrape_html_links(source: Dict[str, str]) -> List[Dict[str, str]]:
    url = source["url"]
    max_items = int(source.get("max_items", 20))
    same_domain_only = bool(source.get("same_domain_only", False))
    allowed_domains = set(source.get("allowed_domains", []))
    include_patterns = [pattern.lower() for pattern in source.get("include_patterns", [])]
    exclude_patterns = [pattern.lower() for pattern in source.get("exclude_patterns", [])]
    path_prefixes = source.get("path_prefixes", [])
    ignore_schemes = set(source.get("ignore_schemes", ["mailto", "tel"]))

    html = get_text(url)
    parser = LinkExtractor()
    parser.feed(html)

    records: List[Dict[str, str]] = []
    seen = set()
    base_domain = urlparse(url).netloc.lower()

    for link in parser.links:
        href = link.get("href", "")
        text = link.get("text", "").strip()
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
        haystack = f"{absolute} {text}".lower()
        if include_patterns and not any(pattern in haystack for pattern in include_patterns):
            continue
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
            "category": source.get("category", "reference"),
            "data_type": "link",
        }
        records.append(normalize_record(source["id"], source["name"], record))
        if len(records) >= max_items:
            break

    return records
