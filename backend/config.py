import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the root backend directory and load .env file
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / '.env'

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    load_dotenv()

class Config:
    """Application configuration loaded from environment variables."""
    # Gemini AI Settings (Used in Phase 4)
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')

    # Security: Allowed CORS origins for frontend requests
    # In development: http://localhost:5173
    ALLOWED_ORIGIN = os.getenv('ALLOWED_ORIGIN', 'http://localhost:5173')

    # API Keys for external endpoints (Used in Phase 8)
    API_KEYS_RAW = os.getenv('API_KEYS', 'client_demo:key_demo_secret123')

    # Constraints
    MAX_CODE_CHARS = int(os.getenv('MAX_CODE_CHARS', 8000))
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')

    # Supported programming languages
    SUPPORTED_LANGUAGES = ['python', 'javascript', 'java', 'cpp', 'c']
