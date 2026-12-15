"""Collect search results from the Google News (news.google.com) RSS feed."""
import html
import re
from urllib.parse import quote

import feedparser
import requests

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# Google News titles look like "Headline - Publisher"; split on the last " - ".
_TITLE_SOURCE_RE = re.compile(r"^(.*)\s-\s([^-]+)$")


def _build_rss_url(keyword: str, days: int, lang: str, country: str) -> str:
    """Build the RSS search URL. `when:Nd` limits results to the last N days."""
    query = keyword if not days else f"{keyword} when:{days}d"
    q = quote(query)
    return f"https://news.google.com/rss/search?q={q}&hl={lang}&gl={country}&ceid={country}:{lang}"


def _split_title_source(raw_title: str):
    """Split a Google News title into (headline, publisher)."""
    raw_title = html.unescape(raw_title).strip()
    m = _TITLE_SOURCE_RE.match(raw_title)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return raw_title, ""


def fetch_articles(
    keyword: str,
    max_items: int = 20,
    days: int = 7,
    lang: str = "ko",
    country: str = "KR",
):
    """Search Google News RSS for `keyword` and return a list of article dicts.

    Each dict has: keyword, title, source, published, link.

    Note: RSS links point to a news.google.com redirect page. The jump to the
    publisher's URL happens in JavaScript, so it cannot be resolved with a plain
    HTTP request. The redirect link works fine in a browser, so it is kept as is.
    """
    url = _build_rss_url(keyword, days, lang, country)
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)

    articles = []
    for entry in feed.entries[:max_items]:
        headline, source_from_title = _split_title_source(entry.get("title", ""))

        # Prefer the feed's <source> tag; fall back to the name parsed from the title.
        source_name = source_from_title
        source_field = entry.get("source")
        if isinstance(source_field, dict) and source_field.get("title"):
            source_name = source_field["title"]

        link = entry.get("link", "")

        articles.append(
            {
                "keyword": keyword,
                "title": headline,
                "source": source_name,
                "published": entry.get("published", ""),
                "link": link,
            }
        )
    return articles
