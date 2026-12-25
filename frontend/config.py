
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_ENV_FILE = Path(__file__).resolve().parent / ".env"

class Settings(BaseSettings):

    API_BASE_URL: str 

    model_config = SettingsConfigDict(
        env_file=(BASE_DIR / ".env", FRONTEND_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()


