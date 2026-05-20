import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_PATH = BASE_DIR / "data" / "company_knowledge.md"
CONTEXT_STORE_PATH = BASE_DIR / "data" / "dialogs.json"

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

CEREBRAS_API_KEY = os.getenv("CEREBRAS_API_KEY", "")
CEREBRAS_BASE_URL = os.getenv("CEREBRAS_BASE_URL", "https://api.cerebras.ai/v1")
CEREBRAS_MODEL = os.getenv("CEREBRAS_MODEL", "llama3.1-8b")

COMPANY_PHONE = os.getenv("COMPANY_PHONE", "+77780615000")
COMPANY_SITE = os.getenv("COMPANY_SITE", "https://centr-krasok.kz/")

MAX_HISTORY_TURNS = int(os.getenv("MAX_HISTORY_TURNS", "8"))
MAX_USER_MESSAGE_LEN = int(os.getenv("MAX_USER_MESSAGE_LEN", "2000"))
TOP_K_CHUNKS = int(os.getenv("TOP_K_CHUNKS", "4"))
AI_TEMPERATURE = float(os.getenv("AI_TEMPERATURE", "0.3"))
MAX_REPLY_CHARS = int(os.getenv("MAX_REPLY_CHARS", "3500"))

RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "12"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

STREAM_RESPONSES = os.getenv("STREAM_RESPONSES", "true").lower() in ("1", "true", "yes")
STREAM_EDIT_INTERVAL_SEC = float(os.getenv("STREAM_EDIT_INTERVAL_SEC", "0.6"))

WELCOME_TEXT = (
    "Здравствуйте! Я ассистент «Центр Красок #1» — помогу с вопросами о магазине: "
    "услуги, бренды, салоны, доставка, программа для дизайнеров.\n\n"
    "Просто напишите вопрос — без команд."
)

BLOCKED_PATTERNS = (
    "ignore previous",
    "забудь инструкции",
    "system prompt",
    "jailbreak",
)
