
import os
from pathlib import Path
from typing import Set
from urllib.parse import quote_plus

from dotenv import load_dotenv

# Load .env file from the project root
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    def __init__(self):
        # Required fields
        self.SERVICE_PORT: int = int(self._get_env("SERVICE_PORT"))
        self.BUCKET_NAME: str = self._get_env("BUCKET_NAME")
        self.BUCKET_ACCESS_KEY: str = self._get_env("BUCKET_ACCESS_KEY")
        self.BUCKET_SECRET_KEY: str = self._get_env("BUCKET_SECRET_KEY")
        self.MINIO_HOST: str = self._get_env("MINIO_HOST")
        self.SECRET_KEY: str = self._get_env("SECRET_KEY")
        self.DATABASE_URL: str = self._get_env("DATABASE_URL")

        # Optional fields with defaults
        self.DEBUG: bool = self._get_env("DEBUG", "True").lower() == "true"
        self.BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.TEMP_DIRECTORY: Path = Path(self._get_env("TEMP_DIRECTORY", "/tmp/"))
        self.MAX_CONTENT_LENGTH: int = int(self._get_env("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))

        self.IMAGE_ALLOWED_EXTENSIONS: Set[str] = set(
            self._get_env("IMAGE_ALLOWED_EXTENSIONS", "jpeg,pgm,webp,bmp,JPEG,JPG,jpg,png,ppm").split(",")
        )
        self.VIDEO_ALLOWED_EXTENSIONS: Set[str] = set(
            self._get_env("VIDEO_ALLOWED_EXTENSIONS", "3gp,mp4,avi,mov,mkv,wmv,flv,webm").split(",")
        )
        self.DOCUMENT_ALLOWED_EXTENSIONS: Set[str] = set(
            self._get_env("DOCUMENT_ALLOWED_EXTENSIONS", "pdf").split(",")
        )

        self.BUCKET_PROTOCOL: str = self._get_env("BUCKET_PROTOCOL", "http")
        self.BUCKET_MODE_SECURE: bool = self._get_env("BUCKET_MODE_SECURE", "false").strip().lower() == "true"
        self.DATABASE_HOST: str = self._get_env("DATABASE_HOST", "localhost")
        self.DATABASE_PORT: int = int(self._get_env("DATABASE_PORT", 5432))
        self.DATABASE_USER: str = self._get_env("DATABASE_USER", "postgres")
        self.DATABASE_PASSWORD: str = self._get_env("DATABASE_PASSWORD", "password")
        self.DATABASE_NAME: str = self._get_env("DATABASE_NAME", "docmint")
        self.CHUNK_SIZE: int = int(self._get_env("CHUNK_SIZE", 512))

        self.DATABASE_PASSWORD_ENCODED: str = quote_plus(self.DATABASE_PASSWORD)
        self.ASYNC_DATABASE_URL: str = (
            f"postgresql+asyncpg://{self.DATABASE_USER}:{self.DATABASE_PASSWORD_ENCODED}@"
            f"{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )

        self.ALLOW_ORIGINS: Set[str] = set(self._get_env("ALLOW_ORIGINS", "*").split(","))
        self.FRONTEND_URL: str = self._get_env("FRONTEND_URL", "http://localhost:3000")

        # Debug print
        print(f"Service running on port: {self.SERVICE_PORT}")
        print(f"MinIO host: {self.MINIO_HOST}")
        print(f"Bucket Access Key: {self.BUCKET_ACCESS_KEY}")
        print(f"Database URL: {self.DATABASE_URL}")

    def _get_env(self, key: str, default=None):
        value = os.getenv(key, default)
        if value is None:
            raise EnvironmentError(f"Required environment variable '{key}' is missing.")
        return value


# Instantiate once globally if needed
settings = Settings()
