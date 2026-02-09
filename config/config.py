import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

# -------------------------
# Active Environment
# -------------------------
ACTIVE_ENV = os.getenv("ACTIVE_ENV", "dev").lower()

ENV_CONFIG = {
    "dev": {
        "base_url": os.getenv("DEV_BASE_URL", "https://dev-backend.barie.ai/api"),
        "email": os.getenv("DEV_EMAIL", ""),
        "password": os.getenv("DEV_PASSWORD", "")
    },
    "staging": {
        "base_url": os.getenv("STAGING_BASE_URL", "https://staging-backend.barie.ai/api"),
        "email": os.getenv("STAGING_EMAIL", ""),
        "password": os.getenv("STAGING_PASSWORD", "")
    },
    "prod": {
        "base_url": os.getenv("PROD_BASE_URL", "https://api.barie.ai/api"),
        "email": os.getenv("PROD_EMAIL", ""),
        "password": os.getenv("PROD_PASSWORD", "")
    }
}

if ACTIVE_ENV not in ENV_CONFIG:
    raise ValueError(f"Invalid ACTIVE_ENV: {ACTIVE_ENV}. Must be one of: dev, staging, prod")

CURRENT_CONFIG = ENV_CONFIG[ACTIVE_ENV]
BASE_URL = CURRENT_CONFIG["base_url"]

# -------------------------
# API Endpoints
# -------------------------
ENDPOINTS = {
    "login": f"{BASE_URL}/login",
    "read_connectors": f"{BASE_URL}/config_connector/read",
    "update_connector": f"{BASE_URL}/connector/update/{{connector_id}}",
    "chat_prompts": f"{BASE_URL}/chat/prompts",
    "chats": f"{BASE_URL}/chats"
}

# -------------------------
# Credentials
# -------------------------
CREDENTIALS = {
    "email": CURRENT_CONFIG["email"],
    "password": CURRENT_CONFIG["password"]
}

# -------------------------
# Polling Configuration
# -------------------------
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "5"))
MAX_POLL_ATTEMPTS = int(os.getenv("MAX_POLL_ATTEMPTS", "12"))

# -------------------------
# File Paths
# -------------------------
DATA_DIR = Path("data")
REPORTS_DIR = Path("reports")
CONFIG_DIR = Path("config")

PROMPTS_INPUT_CSV = DATA_DIR / "prompts_input.csv"
RESULTS_OUTPUT_CSV = REPORTS_DIR / "barie_chat.csv"
TOKEN_FILE = CONFIG_DIR / f"access_token_{ACTIVE_ENV}.json"

# Ensure directories exist
for folder in [DATA_DIR, REPORTS_DIR, CONFIG_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# -------------------------
# Token Management
# -------------------------
def save_token(token: str):
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_FILE, "w") as f:
        json.dump({"access_token": token}, f)

def get_saved_token() -> str | None:
    if TOKEN_FILE.exists():
        try:
            return json.load(open(TOKEN_FILE)).get("access_token")
        except json.JSONDecodeError:
            return None
    return None

# -------------------------
# Session Helper
# -------------------------
def get_session() -> requests.Session:
    session = requests.Session()
    token = get_saved_token()
    if token:
        session.headers.update({"Authorization": f"Bearer {token}"})
    session.headers.update({"Content-Type": "application/json"})
    return session
