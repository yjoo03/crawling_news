# Google News Trend Summarizer

**English** | [한국어](README.ko.md)

Type a keyword (e.g. "K뷰티", K-beauty) and the app collects recent Google News articles, then uses the **Gemini API** to write an **overall trend summary** and a **one-line summary for each article**. Results can be viewed in a web page or downloaded as an Excel file.

Built with Python, Flask, the Google News RSS feed and Gemini.

## Features

- **Keyword news search:** pulls title, publisher, date and link from the Google News RSS feed, limited to the last *N* days.
- **AI summaries:** Gemini returns a JSON response with 3–6 trend bullets (each citing article numbers such as `[3]`) and a one-sentence summary per article.
- **Two ways to run:** a Flask web app with a search form, and a command-line tool.
- **Excel export:** one sheet with the article list and summaries, one sheet with the overall trend summary.
- **Graceful degradation:** if the API key is missing or Gemini fails, the article list is still shown and the reason is reported.

## How it works

```mermaid
flowchart LR
    A[Keyword] --> B[news_collector.py<br/>Google News RSS]
    B --> C[pipeline.py]
    C --> D[summarizer.py<br/>Gemini API, JSON output]
    D --> C
    C --> E[app.py<br/>Flask web page]
    C --> F[cli.py<br/>terminal]
    E --> G[excel_export.py<br/>.xlsx report]
    F --> G
```

| File | Role |
|---|---|
| `news_collector.py` | Builds the RSS search URL, fetches it and parses each entry into a dict |
| `summarizer.py` | Prompts Gemini for structured JSON and parses the reply |
| `pipeline.py` | Shared collect → summarize step used by both the web app and the CLI |
| `excel_export.py` | Creates the Excel report and safe file names |
| `config.py` | Resolves paths from the project folder and loads `.env` |
| `app.py`, `templates/index.html` | Flask web app |
| `cli.py` | Command-line version that saves to `output/` |
| `tests/test_core.py` | Offline unit tests (no network or API key needed) |

## Design notes

- **Headline-only input.** The RSS feed has no article body, so per-article summaries are kept to one sentence, and the prompt tells the model not to add facts that are not in the headline. Most of the insight comes from the cross-article trend summary.
- **Structured output.** The request sets `response_mime_type="application/json"` and a low temperature (0.3), and the code falls back to the raw text if the JSON cannot be parsed.
- **Secrets stay local.** The API key is read from `.env`, which is listed in `.gitignore`. `.env.example` shows the format.
- **Runs from any folder.** Paths are resolved from the project folder, so `.env` and `output/` work no matter where the script is launched.
- **macOS friendly.** The default port is 5001 because macOS AirPlay Receiver uses port 5000.

## Quick start (macOS)

```bash
git clone https://github.com/yjoo03/crawling_news.git
cd crawling_news
bash run_mac.sh
```

The script creates a virtual environment, installs the packages and opens `http://127.0.0.1:5001`. Press `Ctrl+C` to stop.

### Gemini API key

1. Get a key from [Google AI Studio](https://aistudio.google.com/).
2. Copy the template and paste the key after `GEMINI_API_KEY=`:

```bash
cp .env.example .env
open -e .env
```

Without a key, news search still works and only the summaries are skipped.

## Manual setup (Python 3.9+)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python app.py                              # web app
python cli.py "K뷰티" --days 7 --max 20     # CLI -> output/구글뉴스_K뷰티_YYYYMMDD_HHMM.xlsx
```

| Option | Meaning |
|---|---|
| `--days` | Only articles from the last *n* days (default 7; web max 30) |
| `--max` | Maximum number of articles (default 20; web max 50) |
| `--out` | Custom path for the Excel file |
| `GEMINI_MODEL` (env) | Gemini model to use (default `gemini-2.5-flash`) |
| `PORT` (env) | Web app port (default 5001) |

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover title parsing, URL building, file-name cleaning, the Excel layout and the no-API-key fallback.

## Limitations and next steps

- Summaries are based on headlines only. Fetching article bodies would allow deeper summaries but needs per-publisher parsing.
- Google News links are redirect links that resolve in the browser, not the publisher's direct URL.
- Possible next steps: compare keywords side by side, track a keyword over time, and schedule a daily report.

## Author

YoungJoo Chun, Data Science, University of Wisconsin–Madison
