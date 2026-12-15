"""Summarize collected Google News headlines with the Gemini API."""
import json
import os

from google import genai
from google.genai import types

FALLBACK_MODEL = "gemini-2.5-flash"


class MissingApiKeyError(RuntimeError):
    """Raised when GEMINI_API_KEY is not set in .env."""


def default_model() -> str:
    # Read on every call so the value is checked after .env has been loaded.
    return os.environ.get("GEMINI_MODEL") or FALLBACK_MODEL


# The prompt is in Korean because the target news is Korean. It asks for JSON
# only, and tells the model not to invent facts beyond the headline.
_PROMPT_TEMPLATE = """다음은 "{keyword}" 키워드로 구글뉴스에서 검색된 기사 목록입니다.
각 항목은 구글뉴스 검색결과에 나온 "제목", "언론사", "발행일"만 제공됩니다(기사 원문 본문은 없습니다).

기사 목록:
{article_block}

아래 JSON 형식으로만 답변하세요. 다른 설명이나 마크다운 코드블록 표시는 쓰지 마세요.
{{
  "overall_summary": "전체 기사들을 종합해서 파악되는 핵심 동향을 한국어 불릿(- 로 시작) 3~6개로 작성. 특정 기사를 근거로 들 때는 번호(예: [3])로 표시.",
  "articles": [
    {{"index": 1, "summary": "해당 기사 제목을 바탕으로 한 1문장 핵심 요약(제목에 없는 새로운 사실을 추측해서 덧붙이지 말 것)"}},
    ...
  ]
}}
"articles" 배열에는 입력된 기사 수와 동일한 개수의 항목을 모두 포함하세요.
"""


def _build_article_block(articles):
    """Number each article as [1], [2], ... so the model can cite them."""
    lines = []
    for i, a in enumerate(articles, start=1):
        lines.append(f"[{i}] 제목: {a['title']} | 언론사: {a['source']} | 발행일: {a['published']}")
    return "\n".join(lines)


def _get_client() -> genai.Client:
    """Create a Gemini client, or raise MissingApiKeyError if no real key is set."""
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key or api_key == "your_api_key_here":
        raise MissingApiKeyError(
            "GEMINI_API_KEY가 설정되어 있지 않습니다. 프로젝트 폴더의 .env 파일에 "
            "GEMINI_API_KEY=발급받은키 를 넣어주세요."
        )
    return genai.Client(api_key=api_key)


def summarize_articles(keyword: str, articles: list, model: str = None) -> dict:
    """Send the articles to Gemini and get an overall trend summary plus a
    one-line summary per article.

    Returns: {"overall_summary": str, "per_article": {1: "...", 2: "...", ...}}
    """
    if not articles:
        return {"overall_summary": "수집된 기사가 없습니다.", "per_article": {}}

    prompt = _PROMPT_TEMPLATE.format(
        keyword=keyword, article_block=_build_article_block(articles)
    )

    client = _get_client()
    model = model or default_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",  # structured output
            temperature=0.3,  # low temperature keeps summaries factual
        ),
    )

    text = (response.text or "").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Fall back to the raw text instead of failing the whole request.
        return {"overall_summary": text or "(응답을 파싱할 수 없습니다)", "per_article": {}}

    per_article = {}
    for item in data.get("articles", []):
        idx = item.get("index")
        summary = item.get("summary", "")
        if idx is not None:
            per_article[int(idx)] = summary

    return {
        "overall_summary": data.get("overall_summary", ""),
        "per_article": per_article,
    }
