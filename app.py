"""Flask web app: enter a keyword to see Google News results with Gemini summaries.

Run: python app.py  ->  open http://127.0.0.1:5001
(Default port is 5001 because macOS AirPlay Receiver uses port 5000.)
"""
import io
import os
import traceback

import config  # noqa: F401  (loads .env first)
from flask import Flask, render_template, request, send_file

from excel_export import build_workbook, safe_filename_part
from pipeline import collect_and_summarize

app = Flask(__name__)


def _parse_params(args):
    """Read keyword/days/max from the query string and clamp them to safe ranges."""
    keyword = (args.get("keyword") or "").strip()
    try:
        days = int(args.get("days", 7))
    except ValueError:
        days = 7
    try:
        max_items = int(args.get("max", 20))
    except ValueError:
        max_items = 20
    max_items = max(1, min(max_items, 50))
    days = max(1, min(days, 30))
    return keyword, days, max_items


@app.route("/")
def index():
    keyword, days, max_items = _parse_params(request.args)

    result = None
    error = None

    if keyword:
        try:
            result = collect_and_summarize(keyword, max_items=max_items, days=days)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            error = f"구글뉴스 검색 중 오류: {exc} (인터넷 연결을 확인해 주세요)"

    return render_template(
        "index.html",
        keyword=keyword,
        days=days,
        max_items=max_items,
        result=result,
        error=error,
    )


@app.route("/export.xlsx")
def export_xlsx():
    """Re-run the search and return the result as an Excel download."""
    keyword, days, max_items = _parse_params(request.args)
    if not keyword:
        return "keyword 파라미터가 필요합니다.", 400

    result = collect_and_summarize(keyword, max_items=max_items, days=days)

    buf = io.BytesIO()
    build_workbook(result).save(buf)
    buf.seek(0)

    return send_file(
        buf,
        as_attachment=True,
        download_name=f"구글뉴스_{safe_filename_part(keyword)}_요약.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    print(f"\n  브라우저에서 열기: http://127.0.0.1:{port}\n  끄려면 Ctrl+C\n")
    app.run(host="127.0.0.1", port=port, debug=debug)
