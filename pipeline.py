"""Pipeline shared by the web app and the CLI: collect articles, then summarize."""
import config  # noqa: F401  (loads .env first so GEMINI_API_KEY is available)
from news_collector import fetch_articles
from summarizer import MissingApiKeyError, summarize_articles


def collect_and_summarize(
    keyword: str,
    max_items: int = 20,
    days: int = 7,
    model: str = None,
):
    """Collect articles for one keyword and attach Gemini summaries.

    If summarization fails (no API key, quota exceeded, API error), the
    collected articles are still returned, and the reason is stored in
    `overall_summary` and `summary_error` (graceful degradation).
    """
    articles = fetch_articles(keyword, max_items=max_items, days=days)

    summary_error = None
    try:
        kwargs = {"model": model} if model else {}
        summary = summarize_articles(keyword, articles, **kwargs)
    except MissingApiKeyError as exc:
        summary_error = str(exc)
        summary = {"overall_summary": f"(요약 건너뜀) {exc}", "per_article": {}}
    except Exception as exc:  # noqa: BLE001  still show the articles on any Gemini error
        summary_error = f"Gemini 요약 중 오류: {exc}"
        summary = {"overall_summary": f"(요약 실패) {summary_error}", "per_article": {}}

    per_article = summary["per_article"]
    for i, article in enumerate(articles, start=1):
        article["gemini_summary"] = per_article.get(i, "")

    return {
        "keyword": keyword,
        "overall_summary": summary["overall_summary"],
        "articles": articles,
        "summary_error": summary_error,
    }
