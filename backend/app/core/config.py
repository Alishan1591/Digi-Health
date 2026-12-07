
from pathlib import Path
import os

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Load .env from project root
load_dotenv(BASE_DIR / ".env")


class Settings:

    SECRET_KEY: str = os.getenv("SECRET_KEY", "")

    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )

    def __init__(self):
        if not self.SECRET_KEY:
            raise ValueError(
                "SECRET_KEY is missing. Please configure it in root .env file."
            )


# Create settings object
settings = Settings()
