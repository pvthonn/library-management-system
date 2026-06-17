import os
from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).resolve().parent.parent
    SECRET_KEY = os.environ.get("SECRET_KEY", "library-dev-secret-key-2026")

    MYSQL_HOST = os.environ.get("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "123456")
    MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "library_db")

    UPLOAD_FOLDER = BASE_DIR / "uploads"
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB

    ALLOWED_IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    ALLOWED_VIDEO_EXT = {".mp4", ".webm", ".mov"}
    ALLOWED_FILE_EXT = {".pdf", ".epub", ".doc", ".docx", ".txt"}

    BORROW_DAYS_DEFAULT = 30
    RESERVE_DAYS_DEFAULT = 7
    FINE_PER_DAY = 0.5
