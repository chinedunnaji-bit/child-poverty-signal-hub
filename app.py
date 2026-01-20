import os
from datetime import datetime

import pandas as pd
import streamlit as st

DATA_PATH = os.path.join("data", "records.csv")
SAMPLE_PATH = os.path.join("data", "sample_output.csv")


st.set_page_config(
    page_title="Child Poverty Signal Hub",
    page_icon="🧭",
    layout="wide",
)


def load_data(path: str) -> pd.DataFrame:
    if os.path.exists(path):
        return pd.read_csv(path)
    if os.path.exists(SAMPLE_PATH):
        return pd.read_csv(SAMPLE_PATH)
    return pd.DataFrame()


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Serif:wght@400;600&family=Space+Grotesk:wght@400;600;700&display=swap');

        :root {
            --ink: #0a1f1e;
            --accent: #e07a5f;
            --accent-2: #3d405b;
            --mist: #f4f1de;
            --fog: rgba(244, 241, 222, 0.6);
            --glow: rgba(224, 122, 95, 0.25);
        }

        .stApp {
            background: radial-gradient(circle at 20% 10%, rgba(244, 241, 222, 0.9), transparent 45%),
                        radial-gradient(circle at 90% 20%, rgba(61, 64, 91, 0.18), transparent 40%),
                        linear-gradient(120deg, #fdf6e3 0%, #f8f1da 45%, #f3eee0 100%);
            color: var(--ink);
            font-family: 'Space Grotesk', sans-serif;
        }

        h1, h2, h3, h4 {
            font-family: 'IBM Plex Serif', serif;
            letter-spacing: -0.02em;
            color: var(--ink);
        }

        .hero {
            padding: 2rem 2.5rem;
            background: rgba(255, 255, 255, 0.8);
            border-radius: 24px;
            box-shadow: 0 18px 45px rgba(10, 31, 30, 0.08);
            border: 1px solid rgba(10, 31, 30, 0.05);
        }

        .chip {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--accent-2);
            background: var(--fog);
            border: 1px solid rgba(61, 64, 91, 0.2);
        }

        .metric-card {
            background: white;
            padding: 1.25rem 1.5rem;
            border-radius: 18px;
            border: 1px solid rgba(10, 31, 30, 0.07);
            box-shadow: 0 12px 28px rgba(10, 31, 30, 0.08);
        }

        .section-card {
            background: white;
            border-radius: 20px;
            padding: 1.5rem;
            border: 1px solid rgba(10, 31, 30, 0.06);
            box-shadow: 0 12px 28px rgba(10, 31, 30, 0.06);
        }

        .section-title {
            font-size: 1.2rem;
            font-weight: 700;
            color: var(--accent-2);
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }

        .footer-note {
            color: rgba(10, 31, 30, 0.65);
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_styles()

st.markdown(
    """
    <div class="hero">
        <div class="chip">Dallas Focus</div>
        <h1>Child Poverty Signal Hub</h1>
        <p>
            A living pulse of early-warning signals, service availability, and policy shifts affecting
            children and families across Dallas. Built to help nonprofits act faster, allocate smarter,
            and report impact with clarity.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Data controls")
    source_filter = st.multiselect("Source", options=[])
    category_filter = st.multiselect("Category", options=[])
    data_type_filter = st.multiselect("Data type", options=[])
    search_term = st.text_input("Search title or summary")
    refresh = st.button("Reload data")

if refresh:
    st.experimental_rerun()

raw_df = load_data(DATA_PATH)

if raw_df.empty:
    st.warning("No data found yet. Run `python scrape.py` to generate records.")
    st.stop()

if "tags" not in raw_df.columns:
    raw_df["tags"] = ""

raw_df["published_at"] = pd.to_datetime(raw_df["published_at"], errors="coerce")
raw_df["fetched_at"] = pd.to_datetime(raw_df["fetched_at"], errors="coerce")

sources = sorted(raw_df["source_name"].dropna().unique().tolist())
categories = sorted(raw_df["category"].dropna().unique().tolist())
data_types = sorted(raw_df["data_type"].dropna().unique().tolist())

with st.sidebar:
    source_filter = st.multiselect("Source", options=sources, default=sources)
    category_filter = st.multiselect("Category", options=categories, default=categories)
    data_type_filter = st.multiselect("Data type", options=data_types, default=data_types)

filtered = raw_df[
    raw_df["source_name"].isin(source_filter)
    & raw_df["category"].isin(category_filter)
    & raw_df["data_type"].isin(data_type_filter)
]

if search_term:
    match = filtered["title"].fillna("") + " " + filtered["summary"].fillna("")
    filtered = filtered[match.str.contains(search_term, case=False, na=False)]

latest_fetch = filtered["fetched_at"].max()
latest_fetch_display = latest_fetch.strftime("%b %d, %Y") if pd.notna(latest_fetch) else "N/A"

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="section-title">Records</div>
            <h2>{len(filtered):,}</h2>
            <p class="footer-note">Signals indexed across Dallas sources.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="section-title">Sources</div>
            <h2>{filtered['source_name'].nunique():,}</h2>
            <p class="footer-note">Active feeds and portals monitored.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="section-title">Last Refresh</div>
            <h2>{latest_fetch_display}</h2>
            <p class="footer-note">Most recent ingestion timestamp.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div class='section-card' style='margin-top:1.5rem;'>", unsafe_allow_html=True)
st.markdown("<div class='section-title'>Weekly Impact Brief</div>", unsafe_allow_html=True)

now = pd.Timestamp.utcnow()
week_cutoff = now - pd.Timedelta(days=7)
week_df = filtered.copy()
week_df = week_df[(week_df["published_at"].notna()) & (week_df["published_at"] >= week_cutoff)]

top_categories = week_df["category"].value_counts().head(3)
recent_items = week_df.sort_values("published_at", ascending=False).head(5)
top_sources = week_df["source_name"].value_counts().head(3)

brief_col1, brief_col2, brief_col3 = st.columns([1.2, 1.4, 1.4])

with brief_col1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="section-title">New Signals</div>
            <h2>{len(week_df):,}</h2>
            <p class="footer-note">Published in the last 7 days.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with brief_col2:
    st.markdown(
        "<div class='metric-card'><div class='section-title'>Top Categories</div>",
        unsafe_allow_html=True,
    )
    if not top_categories.empty:
        for category, count in top_categories.items():
            st.markdown(f"<div class='chip'>{category} · {count}</div>", unsafe_allow_html=True)
    else:
        st.markdown("<p class='footer-note'>No recent items with dates.</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with brief_col3:
    st.markdown(
        "<div class='metric-card'><div class='section-title'>Top Sources</div>",
        unsafe_allow_html=True,
    )
    if not top_sources.empty:
        for source, count in top_sources.items():
            st.markdown(f"<div class='chip'>{source} · {count}</div>", unsafe_allow_html=True)
    else:
        st.markdown("<p class='footer-note'>No recent items with dates.</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

if not recent_items.empty:
    st.markdown("<div class='section-title' style='margin-top:1.2rem;'>Latest Signals</div>", unsafe_allow_html=True)
    for _, row in recent_items.iterrows():
        published = row["published_at"].strftime("%b %d, %Y") if pd.notna(row["published_at"]) else "N/A"
        title = row["title"] or "Untitled"
        summary = row["summary"] or ""
        st.markdown(
            f"""
            <div style="padding:0.6rem 0;">
                <strong>{title}</strong><br/>
                <span class="footer-note">{row['source_name']} · {published}</span><br/>
                <span class="footer-note">{summary}</span><br/>
                <a href="{row['url']}" target="_blank">Source</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("</div>", unsafe_allow_html=True)

left, right = st.columns([2, 1])

with left:
    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Signal Highlights</div>", unsafe_allow_html=True)

    display_df = filtered.sort_values("published_at", ascending=False).head(25)
    st.dataframe(
        display_df[[
            "title",
            "summary",
            "source_name",
            "category",
            "tags",
            "data_type",
            "published_at",
            "url",
        ]],
        use_container_width=True,
        hide_index=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Category Mix</div>", unsafe_allow_html=True)
    category_counts = filtered["category"].value_counts().reset_index()
    category_counts.columns = ["category", "count"]
    st.bar_chart(category_counts.set_index("category"))

    st.markdown("<div class='section-title' style='margin-top:1.5rem;'>Recent Sources</div>", unsafe_allow_html=True)
    recent_sources = (
        filtered.sort_values("fetched_at", ascending=False)
        .dropna(subset=["source_name"])
        .drop_duplicates("source_name")
        .head(6)
    )
    for _, row in recent_sources.iterrows():
        st.markdown(f"<div class='chip'>{row['source_name']}</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    f"<p class='footer-note'>Report generated {datetime.utcnow().strftime('%b %d, %Y %H:%M UTC')}</p>",
    unsafe_allow_html=True,
)
