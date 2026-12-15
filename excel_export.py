"""Build an Excel (.xlsx) report from a pipeline result (used by the web app and CLI)."""
import re

from openpyxl import Workbook

_UNSAFE_CHARS = re.compile(r'[\\/:*?"<>|\s]+')


def safe_filename_part(text: str) -> str:
    """Replace characters that are not allowed in file names with "_".

    Example: "AI/반도체" -> "AI_반도체"
    """
    return _UNSAFE_CHARS.sub("_", text).strip("_") or "keyword"


def build_workbook(result: dict) -> Workbook:
    """Sheet 1: article list with summaries. Sheet 2: overall trend summary."""
    wb = Workbook()
    ws = wb.active
    ws.title = "기사목록"
    ws.append(["번호", "제목", "Gemini 요약", "언론사", "발행일", "링크"])
    for i, a in enumerate(result["articles"], start=1):
        ws.append([i, a["title"], a.get("gemini_summary", ""), a["source"], a["published"], a["link"]])
    for col, width in zip("ABCDEF", (5, 45, 45, 15, 25, 50)):
        ws.column_dimensions[col].width = width

    ws2 = wb.create_sheet("종합요약")
    ws2.append(["키워드", result["keyword"]])
    ws2.append([])
    ws2.append(["전체 동향 요약"])
    for line in result["overall_summary"].splitlines():
        ws2.append([line])
    ws2.column_dimensions["A"].width = 90
    return wb
