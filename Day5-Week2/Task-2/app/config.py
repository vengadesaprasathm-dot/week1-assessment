import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY", "replace-with-your-day4-api-key")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./customers.db")
