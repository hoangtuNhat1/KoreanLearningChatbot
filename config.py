import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / ".env")

# API Keys & Bot Config
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# File Paths
DATA_DIR = BASE_DIR / "data"
VOCAB_FILE_PATH = DATA_DIR / "vocab.json"

# Make sure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Basic validation (warning if not loaded)
if not TELEGRAM_BOT_TOKEN:
    print("[WARNING] TELEGRAM_BOT_TOKEN is not set in environment or .env file.")
if not GEMINI_API_KEY:
    print("[WARNING] GEMINI_API_KEY is not set in environment or .env file.")
