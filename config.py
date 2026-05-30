"""
Configuration settings for Lewin Music
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Database
DATA_DIR = Path(os.environ.get("DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(exist_ok=True)
DATABASE_URL = f"sqlite:///{DATA_DIR}/lewin_music.db"

# JWT Settings
SECRET_KEY = os.environ.get("SECRET_KEY", "lewin-music-super-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# App settings
APP_NAME = "Lewin Music"
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
