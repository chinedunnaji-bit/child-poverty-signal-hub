#!/usr/bin/env python3
import argparse
import csv
import json
import os
import sys
from typing import List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from src.normalize import SCHEMA_FIELDS, dedupe_records
from src.scrapers.rss import scrape_rss
from src.scrapers.socrata_catalog import scrape_socrata_catalog
from src.scrapers.socrata_search import scrape_socrata_search
from src.scrapers.html_links import scrape_html_links
from src.scrapers.news_links import scrape_news_links
from src.scrapers.ntfb_food_assistance import scrape_ntfb_food_assistance
from src.scrapers.site_monitor import scrape_site_monitor
from src.scrapers.dallas_isd_headless import scrape_dallas_isd_headless

SCRAPER_MAP = {
    "socrata_catalog": scrape_socrata_catalog,
    "socrata_search": scrape_socrata_search,
    "html_links": scrape_html_links,
    "news_links": scrape_news_links,
    "ntfb_food_assistance": scrape_ntfb_food_assistance,
    "rss": scrape_rss,
    "site_monitor": scrape_site_monitor,
    "dallas_isd_headless": scrape_dallas_isd_headless,
}


def load_sources(config_path: str) -> List[dict]:
    with open(config_path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return payload.get("sources", [])


def filter_sources(sources: List[dict], source_ids: List[str] | None, include_disabled: bool) -> List[dict]:
    filtered = []
    for source in sources:
        if source_ids and source.get("id") not in source_ids:
            continue
        if not include_disabled and not source.get("enabled", True):
            continue
        filtered.append(source)
    return filtered


def write_csv(path: str, records: List[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SCHEMA_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Child Poverty Signal Hub scraper")
    parser.add_argument("--config", default=os.path.join("config", "sources.json"))
    parser.add_argument("--output", default=os.path.join("data", "records.csv"))
    parser.add_argument("--sources", help="Comma-separated source ids to run")
    parser.add_argument("--include-disabled", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_ids = [item.strip() for item in args.sources.split(",")] if args.sources else None

    sources = load_sources(args.config)
    selected = filter_sources(sources, source_ids, args.include_disabled)

    if not selected:
        print("No sources selected. Check --sources or config.")
        return 1

    all_records = []
    errors = 0

    for source in selected:
        scraper = SCRAPER_MAP.get(source.get("type"))
        if not scraper:
            print(f"No scraper for source type: {source.get('type')}")
            errors += 1
            continue
        try:
            records = scraper(source)
            all_records.extend(records)
            print(f"{source.get('id')}: {len(records)} records")
        except Exception as exc:
            print(f"{source.get('id')}: failed with {exc}")
            errors += 1

    all_records = dedupe_records(all_records)
    write_csv(args.output, all_records)
    print(f"Wrote {len(all_records)} records to {args.output}")

    return 0 if errors == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
