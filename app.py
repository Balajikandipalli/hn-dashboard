"""
app.py — Hacker News Top Stories Dashboard
Run with: streamlit run app.py
"""

import requests
from bs4 import BeautifulSoup
import streamlit as st
import pandas as pd
from datetime import datetime

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="HN Dashboard",
    page_icon="📰",
    layout="wide"
)

# ── Scraper ───────────────────────────────────────────────────────────────────

def scrape_hn(pages=3):
    """
    Scrape the top stories from Hacker News.
    pages = how many pages to scrape (30 stories per page)
    Returns a list of dicts with title, url, score, comments, rank.
    """
    stories = []

    for page in range(1, pages + 1):
        url = f"https://news.ycombinator.com/news?p={page}"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            st.warning(f"Could not fetch page {page}: {e}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        # Each story row has class "athing"
        story_rows = soup.find_all("tr", class_="athing")

        for row in story_rows:
            # Get rank
            rank_tag = row.find("span", class_="rank")
            rank = int(rank_tag.text.strip(".")) if rank_tag else 0

            # Get title and URL
            title_tag = row.find("span", class_="titleline")
            if not title_tag:
                continue
            link_tag = title_tag.find("a")
            if not link_tag:
                continue

            title = link_tag.text.strip()
            link  = link_tag.get("href", "")

            # Some links are relative (e.g. Ask HN posts)
            if link.startswith("item?"):
                link = "https://news.ycombinator.com/" + link

            # The score and comments are in the NEXT sibling row
            subtext = row.find_next_sibling("tr")
            score    = 0
            comments = 0

            if subtext:
                score_tag = subtext.find("span", class_="score")
                if score_tag:
                    score = int(score_tag.text.split()[0])

                comment_links = subtext.find_all("a")
                for a in comment_links:
                    if "comment" in a.text:
                        try:
                            comments = int(a.text.split()[0])
                        except ValueError:
                            comments = 0

            stories.append({
                "rank":     rank,
                "title":    title,
                "url":      link,
                "score":    score,
                "comments": comments,
            })

    return stories


# ── UI ────────────────────────────────────────────────────────────────────────

st.title("📰 Hacker News Dashboard")
st.caption(f"Live top stories from news.ycombinator.com — refreshed at {datetime.now().strftime('%H:%M:%S')}")

# Sidebar controls
st.sidebar.header("Filters")
min_score   = st.sidebar.slider("Minimum score", 0, 500, 50, step=10)
pages       = st.sidebar.slider("Pages to scrape", 1, 5, 2)
show_count  = st.sidebar.slider("Stories to show", 10, 90, 30, step=10)
refresh_btn = st.sidebar.button("🔄 Refresh")

# Scrape data (cached so it doesn't re-scrape on every interaction)
@st.cache_data(ttl=300)  # cache for 5 minutes
def get_stories(pages):
    return scrape_hn(pages)

if refresh_btn:
    st.cache_data.clear()

with st.spinner("Fetching stories..."):
    stories = get_stories(pages)

if not stories:
    st.error("No stories found. Check your internet connection.")
    st.stop()

# Convert to DataFrame
df = pd.DataFrame(stories)

# Apply filters
df = df[df["score"] >= min_score].head(show_count)

# ── Metrics row ───────────────────────────────────────────────────────────────

col1, col2, col3 = st.columns(3)
col1.metric("Stories shown",   len(df))
col2.metric("Avg score",       int(df["score"].mean()) if len(df) else 0)
col3.metric("Highest score",   int(df["score"].max())  if len(df) else 0)

st.divider()

# ── Story cards ───────────────────────────────────────────────────────────────

if df.empty:
    st.info("No stories match your filters. Try lowering the minimum score.")
else:
    for _, row in df.iterrows():
        with st.container():
            c1, c2 = st.columns([6, 1])
            with c1:
                st.markdown(f"**[{row['title']}]({row['url']})**")
                st.caption(f"🔗 {row['url'][:60]}...")
            with c2:
                st.metric("Score",    row["score"])
                st.caption(f"💬 {row['comments']} comments")
        st.divider()

# ── Raw data table ────────────────────────────────────────────────────────────

with st.expander("Show raw data table"):
    st.dataframe(
        df[["rank", "title", "score", "comments"]],
        use_container_width=True,
        hide_index=True
    )
