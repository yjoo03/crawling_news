"""Offline unit tests (no network, no API key needed).

Run from the project folder:  python -m pytest
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import excel_export  # noqa: E402
import news_collector  # noqa: E402
import pipeline  # noqa: E402


def test_split_title_source():
    headline, source = news_collector._split_title_source("K뷰티 수출 사상 최대 - 연합뉴스")
    assert headline == "K뷰티 수출 사상 최대"
    assert source == "연합뉴스"


def test_split_title_without_source():
    assert news_collector._split_title_source("제목만 있음") == ("제목만 있음", "")


def test_rss_url_has_day_filter_and_encoding():
    url = news_collector._build_rss_url("K뷰티", 7, "ko", "KR")
    assert url.startswith("https://news.google.com/rss/search?q=")
    assert "when%3A7d" in url
    assert "hl=ko&gl=KR&ceid=KR:ko" in url


def test_safe_filename_part():
    assert excel_export.safe_filename_part("AI/반도체 전망") == "AI_반도체_전망"
    assert excel_export.safe_filename_part("///") == "keyword"


def test_pipeline_returns_articles_without_api_key(monkeypatch):
    fake = [{"keyword": "k", "title": "t", "source": "s", "published": "p", "link": "l"}]
    monkeypatch.setattr(pipeline, "fetch_articles", lambda *a, **k: [dict(x) for x in fake])
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    result = pipeline.collect_and_summarize("k")

    assert len(result["articles"]) == 1
    assert result["summary_error"] is not None
    assert result["articles"][0]["gemini_summary"] == ""


def test_build_workbook_has_two_sheets():
    result = {
        "keyword": "k",
        "overall_summary": "- line 1\n- line 2",
        "articles": [{"title": "t", "source": "s", "published": "p", "link": "l", "gemini_summary": "g"}],
    }
    wb = excel_export.build_workbook(result)
    assert wb.sheetnames == ["기사목록", "종합요약"]
    assert wb["기사목록"]["B2"].value == "t"
