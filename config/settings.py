import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "backend" / "models"
OUT_DIR = BASE_DIR / "backend" / "outputs"
DB_PATH = BASE_DIR / "database" / "instance" / "cdss.db"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "carerisk-dev-secret-key-change-in-prod")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    ADMIN_USER = os.environ.get("ADMIN_USER", "admin@carerisk.ai")
    ADMIN_PASS = os.environ.get("ADMIN_PASS", "Admin@123")
