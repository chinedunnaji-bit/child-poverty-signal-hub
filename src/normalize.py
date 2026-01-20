from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Iterable

SCHEMA_FIELDS = [
    "source_id",
    "source_name",
    "item_id",
    "title",
    "summary",
    "url",
    "published_at",
    "location",
    "category",
    "tags",
    "data_type",
    "fetched_at",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_record(source_id: str, source_name: str, item: Dict[str, str]) -> Dict[str, str]:
    record = {field: "" for field in SCHEMA_FIELDS}
    record["source_id"] = source_id
    record["source_name"] = source_name
    record["fetched_at"] = utc_now_iso()

    for field in SCHEMA_FIELDS:
        if field in item and item[field] is not None:
            record[field] = str(item[field])

    return record


def dedupe_records(records: Iterable[Dict[str, str]]) -> list[Dict[str, str]]:
    seen = set()
    output = []
    for record in records:
        key = (record.get("source_id"), record.get("item_id"))
        if key in seen:
            continue
        seen.add(key)
        output.append(record)
    return output
