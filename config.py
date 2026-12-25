import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY missing. Check your .env file."
    )

TARGET_COMPANIES = [
    "postman.com",
    "supabase.com",
    "vapi.ai"
]

MAX_PAGES_PER_DOMAIN = 8
PAGE_TIMEOUT = 30000
MAX_TEXT_CHARS = 18000