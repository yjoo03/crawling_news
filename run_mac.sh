#!/bin/bash
# One-step launcher for macOS: create venv -> install packages -> start web app -> open browser
# Usage: cd into this folder, then run  bash run_mac.sh
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "[1/3] 가상환경(.venv) 만드는 중..."
  python3 -m venv .venv
fi
source .venv/bin/activate

echo "[2/3] 패키지 설치 확인 중..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo ""
  echo "  .env 파일을 새로 만들었어요. 열어서 GEMINI_API_KEY= 뒤에 발급받은 키를 넣어주세요."
  echo "  (키가 없어도 기사 검색은 되고, 요약만 건너뜁니다.)"
  echo ""
fi

PORT="${PORT:-5001}"
echo "[3/3] 웹앱 실행: http://127.0.0.1:${PORT}  (끄려면 Ctrl+C)"
( sleep 2 && open "http://127.0.0.1:${PORT}" ) &
PORT="$PORT" python app.py
