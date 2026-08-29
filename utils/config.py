import os
from dotenv import load_dotenv

load_dotenv(override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
JSEARCH_API_KEY = os.getenv("JSEARCH_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "gemini")

def validate_config():
    if not GEMINI_API_KEY and not OPENAI_API_KEY:
        raise ValueError("At least one LLM API key (GEMINI_API_KEY or OPENAI_API_KEY) must be set in the .env file.")