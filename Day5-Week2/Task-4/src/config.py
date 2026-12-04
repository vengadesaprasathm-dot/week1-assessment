import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5433/day5_customers"
)

API_KEY = os.getenv("API_KEY", "change-this-api-key")

WEBHOOK_SECRET = os.getenv(
    "WEBHOOK_SECRET",
    "change-this-webhook-secret"
)