import os

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

SAMPLES_DIR = BASE_DIR / "samples"

# ==========================================
# ENVIRONMENT
# ==========================================

load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")


# ==========================================
# APPLICATION SETTINGS
# ==========================================

APP_NAME = "Meeting Summary"
APP_VERSION = "1.0"

SUPPORTED_FILE_TYPES = ["txt", "md"]

AUDIENCES = [
    "executive",
    "manager",
    "team"
]

SUMMARY_LENGTHS = [
    "short",
    "medium",
    "detailed"
]

DEFAULT_AUDIENCE = "manager"
DEFAULT_LENGTH = "medium"


# ==========================================
# LLM CONFIGURATION
# ==========================================

BASE_URL = "https://openrouter.ai/api/v1"

MODEL = "qwen/qwen3-30b-a3b-instruct-2507"

REQUEST_TIMEOUT = 60.0
MAX_RETRIES = 2


# ==========================================
# TOKEN MANAGEMENT
# ==========================================

CONTEXT_WINDOW = 32000
SAFETY_BUFFER = 1000

TOKEN_LIMITS = {
    "short": 1200,
    "medium": 2000,
    "detailed": 3500
}


# ==========================================
# COST MANAGEMENT
# ==========================================

# Estimated USD per million tokens

MODEL_PRICING = {
    "input": 0.09,
    "output": 0.30
}

MAX_REQUEST_COST = 0.01