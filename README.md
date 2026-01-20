# Child Poverty Signal Hub

A working, open-source scraping pipeline tailored for Dallas-area child poverty signals. It prioritizes public, permitted sources and normalizes outputs into a single CSV for analysis, dashboards, or data portals.

## What it does
- Scrapes Dallas Open Data search results for child poverty, housing, and related keywords.
- Ingests Texas HHS news via RSS.
- Monitors key Dallas-area service sites for availability and status.
- Extracts curated news and policy links with dates where available.
- Normalizes results into a consistent schema for downstream use.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scrape.py --output data/records.csv
```

## Streamlit dashboard
```bash
streamlit run app.py
```

## Headless Dallas ISD news
The Dallas ISD news page is JS-rendered. Use Playwright to scrape it:
```bash
pip install -r requirements-headless.txt
playwright install
```

## Project structure
- `scrape.py` CLI entrypoint
- `config/sources.json` source definitions and keywords
- `src/` scrapers and normalization
- `data/` outputs (includes `sample_output.csv`)

## Output schema
Fields written to `data/records.csv`:
- `source_id`
- `source_name`
- `item_id`
- `title`
- `summary`
- `url`
- `published_at`
- `location`
- `category`
- `tags`
- `data_type`
- `fetched_at`

## Adding sources
Add a new source in `config/sources.json` and implement a scraper in `src/scrapers/`. The `site_monitor` scraper provides a minimal baseline (title + status) while richer source-specific scrapers are added.

## Notes
- Always verify source terms and rate limits.
- Some sources (e.g., findhelp.org) may block automated access; keep them disabled until permission is granted.
- JS-heavy pages may return 0 items with `html_links` until a headless browser scraper is added.
- The `news_links` scraper is designed for policy/news listings and applies keyword filters plus basic date extraction.
- Enable `enrich` on a source to fetch article pages and fill missing titles, summaries, and dates.
- The `dallas_isd_headless` scraper requires Playwright (see headless instructions above).
- This repo is intentionally minimal to keep it easy to audit and extend.

## Sample output
A sample dataset is included at `data/sample_output.csv` for open-source viewing.
