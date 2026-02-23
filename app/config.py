from pathlib import Path

DATA_DIR = Path("data")
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "app.db"
SECRET_KEY = "change-me-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".pdf"}
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024
