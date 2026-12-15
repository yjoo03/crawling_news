"""Central place for paths and environment variables.

The project's .env is loaded and results are written to <project>/output/
no matter which directory the script is launched from.
"""
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH)
