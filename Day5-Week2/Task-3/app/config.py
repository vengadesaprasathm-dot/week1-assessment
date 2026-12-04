import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
