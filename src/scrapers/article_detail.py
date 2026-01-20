from __future__ import annotations

import json
import re
from typing import Dict, Iterable, List

from src.utils import get_text

META_TAG_RE = re.compile(r"<meta\s+[^>]*>", re.IGNORECASE)
META_ATTR_RE = re.compile(r"(name|property|content)\s*=\s*['\"]([^'\"]+)['\"]", re.IGNORECASE)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)
JSON_LD_RE = re.compile(r"<script[^>]+type=['\"]application/ld\+json['\"][^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
DATE_IN_URL_RE = re.compile(r"/(20\d{2})/(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/")


META_DATE_KEYS = [
    "article:published_time",
    "article:modified_time",
    "og:updated_time",
    "date",
    "pubdate",
]

META_TITLE_KEYS = [
    "og:title",
    "twitter:title",
]

META_DESC_KEYS = [
    "og:description",
    "description",
    "twitter:description",
]

META_TAG_KEYS = [
    "article:section",
    "keywords",
]


def extract_meta(html: str) -> Dict[str, str]:
    meta: Dict[str, str] = {}

    for tag in META_TAG_RE.findall(html):
        attrs = dict(META_ATTR_RE.findall(tag))
        key = attrs.get("property") or attrs.get("name")
        value = attrs.get("content")
        if key and value and key.lower() not in meta:
            meta[key.lower()] = value.strip()

    title_match = TITLE_RE.search(html)
    if title_match:
        meta.setdefault("title", re.sub(r"\s+", " ", title_match.group(1)).strip())

    return meta


def extract_json_ld(html: str) -> Dict[str, str]:
    for raw in JSON_LD_RE.findall(html):
        raw = raw.strip()
        if not raw:
            continue
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            continue

        candidates = payload if isinstance(payload, list) else [payload]
        for candidate in candidates:
            if not isinstance(candidate, dict):
                continue
            if candidate.get("@type") in {"NewsArticle", "Article", "BlogPosting"}:
                return {
                    "title": candidate.get("headline", ""),
                    "summary": candidate.get("description", ""),
                    "published_at": candidate.get("datePublished", ""),
                    "tags": candidate.get("articleSection", "") or candidate.get("keywords", ""),
                }
    return {}


def extract_date_from_url(url: str) -> str:
    match = DATE_IN_URL_RE.search(url)
    if not match:
        return ""
    year, month, day = match.groups()
    return f"{year}-{month}-{day}"


def enrich_record(record: Dict[str, str]) -> Dict[str, str]:
    url = record.get("url")
    if not url:
        return record

    html = get_text(url)
    meta = extract_meta(html)
    json_ld = extract_json_ld(html)

    if json_ld.get("title"):
        record["title"] = json_ld.get("title")
    else:
        for key in META_TITLE_KEYS:
            if meta.get(key):
                record["title"] = meta.get(key)
                break
        else:
            if meta.get("title") and not record.get("title"):
                record["title"] = meta.get("title")

    if not record.get("summary"):
        record["summary"] = json_ld.get("summary") or ""
    if not record.get("summary"):
        for key in META_DESC_KEYS:
            if meta.get(key):
                record["summary"] = meta.get(key)
                break

    if not record.get("published_at"):
        record["published_at"] = json_ld.get("published_at") or ""
    if not record.get("published_at"):
        for key in META_DATE_KEYS:
            if meta.get(key):
                record["published_at"] = meta.get(key)
                break
    if not record.get("published_at"):
        record["published_at"] = extract_date_from_url(url)

    tags = record.get("tags", "")
    if not tags:
        tags = json_ld.get("tags") or ""
    if not tags:
        for key in META_TAG_KEYS:
            if meta.get(key):
                tags = meta.get(key)
                break
    if tags:
        record["tags"] = tags

    return record


def enrich_records(records: Iterable[Dict[str, str]], max_enrich: int = 10) -> List[Dict[str, str]]:
    output: List[Dict[str, str]] = []
    count = 0

    for record in records:
        if count >= max_enrich:
            output.append(record)
            continue

        try:
            enriched = enrich_record(record)
        except Exception:
            output.append(record)
            continue

        output.append(enriched)
        count += 1

    return output
