# Google News Trend Summarizer (구글뉴스 트렌드 요약기)

[English](README.md) | **한국어**

키워드(예: "K뷰티")를 입력하면 최근 구글뉴스 기사를 모으고, **Gemini API**로 **전체 동향 요약**과 **기사별 한 줄 요약**을 만듭니다. 결과는 웹페이지에서 보거나 엑셀 파일로 내려받을 수 있습니다.

Python, Flask, 구글뉴스 RSS, Gemini로 만들었습니다.

## 주요 기능

- **키워드 뉴스 검색:** 구글뉴스 RSS에서 제목·언론사·발행일·링크를 가져옵니다. 최근 *N*일 이내로 범위를 정할 수 있습니다.
- **AI 요약:** Gemini가 JSON으로 답합니다. 동향 요약 3~6줄(근거 기사를 `[3]`처럼 번호로 표시)과 기사별 한 문장 요약이 들어 있습니다.
- **두 가지 실행 방식:** 검색창이 있는 Flask 웹앱과 터미널 CLI.
- **엑셀 저장:** 기사 목록·요약 시트와 전체 동향 요약 시트로 나뉩니다.
- **실패해도 동작:** API 키가 없거나 Gemini 호출이 실패해도 기사 목록은 그대로 보여주고, 실패 이유를 알려줍니다.

## 구조

```mermaid
flowchart LR
    A[키워드] --> B[news_collector.py<br/>구글뉴스 RSS]
    B --> C[pipeline.py]
    C --> D[summarizer.py<br/>Gemini API, JSON 응답]
    D --> C
    C --> E[app.py<br/>Flask 웹페이지]
    C --> F[cli.py<br/>터미널]
    E --> G[excel_export.py<br/>엑셀 보고서]
    F --> G
```

| 파일 | 역할 |
|---|---|
| `news_collector.py` | RSS 검색 주소를 만들고, 결과를 받아 기사별 dict로 정리 |
| `summarizer.py` | Gemini에 JSON 형식으로 요약을 요청하고 응답을 해석 |
| `pipeline.py` | 웹앱과 CLI가 같이 쓰는 "수집 → 요약" 단계 |
| `excel_export.py` | 엑셀 보고서와 안전한 파일 이름 생성 |
| `config.py` | 프로젝트 폴더 기준 경로 계산, `.env` 읽기 |
| `app.py`, `templates/index.html` | Flask 웹앱 |
| `cli.py` | 터미널 실행 버전 (`output/`에 저장) |
| `tests/test_core.py` | 인터넷·API 키 없이 도는 단위 테스트 |

## 설계에서 신경 쓴 점

- **제목만으로 요약.** RSS에는 기사 본문이 없어서 기사별 요약은 한 문장으로 제한하고, 제목에 없는 사실을 지어내지 말라고 프롬프트에 적었습니다. 여러 기사를 묶은 동향 요약에서 더 많은 인사이트가 나옵니다.
- **구조화된 응답.** `response_mime_type="application/json"`과 낮은 temperature(0.3)를 쓰고, JSON 해석에 실패하면 원문 텍스트를 그대로 보여줍니다.
- **키는 내 컴퓨터에만.** API 키는 `.env`에서 읽고, `.env`는 `.gitignore`에 들어 있어 GitHub에 올라가지 않습니다. 형식은 `.env.example`에 있습니다.
- **어느 폴더에서 실행해도 동작.** 경로를 프로젝트 폴더 기준으로 계산해서 `.env`와 `output/`이 항상 같은 곳을 가리킵니다.
- **맥 환경 고려.** 맥의 AirPlay 수신 기능이 5000번 포트를 쓰기 때문에 기본 포트를 5001로 했습니다.

## 빠른 실행 (맥)

```bash
git clone https://github.com/yjoo03/crawling_news.git
cd crawling_news
bash run_mac.sh
```

가상환경을 만들고 패키지를 설치한 뒤 `http://127.0.0.1:5001`을 엽니다. 끄려면 `Ctrl+C`를 누르세요.

### Gemini API 키

1. [Google AI Studio](https://aistudio.google.com/)에서 키를 발급받습니다.
2. 템플릿을 복사하고 `GEMINI_API_KEY=` 뒤에 키를 붙여넣습니다.

```bash
cp .env.example .env
open -e .env
```

키가 없어도 뉴스 검색은 되고, 요약만 건너뜁니다.

## 직접 실행 (Python 3.9 이상)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python app.py                              # 웹앱
python cli.py "K뷰티" --days 7 --max 20     # CLI -> output/구글뉴스_K뷰티_YYYYMMDD_HHMM.xlsx
```

| 옵션 | 뜻 |
|---|---|
| `--days` | 최근 *n*일 이내 기사만 (기본 7, 웹은 최대 30) |
| `--max` | 최대 기사 수 (기본 20, 웹은 최대 50) |
| `--out` | 엑셀 저장 경로 직접 지정 |
| `GEMINI_MODEL` (환경변수) | 사용할 Gemini 모델 (기본 `gemini-2.5-flash`) |
| `PORT` (환경변수) | 웹앱 포트 (기본 5001) |

## 테스트

```bash
pip install -r requirements-dev.txt
python -m pytest
```

제목 분리, 검색 주소 생성, 파일 이름 정리, 엑셀 구성, API 키가 없을 때의 동작을 확인합니다.

## 한계와 다음 단계

- 요약은 제목만 보고 만듭니다. 본문까지 가져오면 더 깊이 요약할 수 있지만, 언론사마다 페이지 구조가 달라 따로 처리해야 합니다.
- 구글뉴스 링크는 브라우저에서 원문으로 넘어가는 리다이렉트 링크이고, 언론사 원래 주소는 아닙니다.
- 다음에 해볼 것: 키워드 여러 개 비교, 키워드 추이 추적, 매일 자동 보고서.

## 만든 사람

전영주 (YoungJoo Chun), University of Wisconsin–Madison 데이터사이언스 전공
