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
    # Gemini AI Settings
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')

    # Security: Allowed CORS origins for frontend requests
    ALLOWED_ORIGIN = os.getenv('ALLOWED_ORIGIN', 'http://localhost:5173,http://localhost:5174')

    # API Keys for external endpoints
    API_KEYS_RAW = os.getenv('API_KEYS', 'client_demo:key_demo_secret123')

    # Constraints
    MAX_CODE_CHARS = int(os.getenv('MAX_CODE_CHARS', 8000))
    PORT = int(os.getenv('PORT', 5001))
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')

    # Supported programming languages
    SUPPORTED_LANGUAGES = ['python', 'javascript', 'java', 'cpp', 'c']

    @classmethod
    def get_allowed_origins(cls):
        """
        Returns a list of allowed CORS origins.
        Parses comma-separated origins from ALLOWED_ORIGIN and always preserves localhost.
        """
        origins = set()
        raw = os.getenv('ALLOWED_ORIGIN', '')
        if raw:
            # Defensive clean-up in case of duplicated key prefix
            if 'ALLOWED_ORIGIN=' in raw:
                raw = raw.replace('ALLOWED_ORIGIN=', '')
            for item in raw.split(','):
                item = item.strip()
                if item:
                    origins.add(item)

        # Standard local development origins on common Vite development ports
        for port in ('5173', '5174', '5175'):
            origins.add(f"http://localhost:{port}")
            origins.add(f"http://127.0.0.1:{port}")

        return list(origins)
