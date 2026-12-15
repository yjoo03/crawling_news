"""Command-line version: collect Google News + summarize with Gemini -> save .xlsx.

Usage:
    python cli.py "K뷰티" --days 7 --max 20

The file is saved to <project>/output/ unless --out is given.
"""
import argparse
import datetime as dt
from pathlib import Path

from config import OUTPUT_DIR
from excel_export import build_workbook, safe_filename_part
from pipeline import collect_and_summarize


def main():
    parser = argparse.ArgumentParser(description="구글뉴스 키워드 검색 + Gemini 요약")
    parser.add_argument("keyword", help="검색 키워드 (예: K뷰티)")
    parser.add_argument("--days", type=int, default=7, help="최근 n일 이내 (기본 7)")
    parser.add_argument("--max", type=int, default=20, help="최대 기사 수 (기본 20)")
    parser.add_argument("--out", default=None, help="저장할 xlsx 경로 (기본: output/ 폴더에 자동 생성)")
    args = parser.parse_args()

    print(f"[1/2] '{args.keyword}' 구글뉴스 검색 및 수집 중...")
    result = collect_and_summarize(args.keyword, max_items=args.max, days=args.days)
    print(f"  -> {len(result['articles'])}건 수집")
    if result["summary_error"]:
        print(f"  -> 요약은 건너뜀: {result['summary_error']}")
    else:
        print("  -> Gemini 요약 완료")

    if args.out:
        out_path = Path(args.out)
    else:
        stamp = dt.datetime.now().strftime("%Y%m%d_%H%M")
        out_path = OUTPUT_DIR / f"구글뉴스_{safe_filename_part(args.keyword)}_{stamp}.xlsx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    build_workbook(result).save(out_path)
    print(f"[2/2] 저장 완료: {out_path.resolve()}")

    print("\n=== 전체 동향 요약 ===")
    print(result["overall_summary"])


if __name__ == "__main__":
    main()
