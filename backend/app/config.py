import logging
from typing import Literal, Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",  # Frontend dev server
    "http://127.0.0.1:5173",
    "http://localhost",
    "http://127.0.0.1",
    "http://frontend",  # Frontend container
    "https://mot-signe.be",
    "https://beta.mot-signe.be",
    "https://www.mot-signe.be",
    "chrome-extension://nmoebhgeagpimcmnloenckfkhphfaadg",
    "moz-extension://688ef0b0-0643-45bf-9a25-d4a043884d46",
]


def _read_secret_file(path: Optional[str]) -> Optional[str]:
    """Returns the stripped content of a secret file, or None if there is no file."""
    if not path:
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


class AppSettings(BaseSettings):
    """
    Centralized application settings.

    Values come from the environment, then from `.env` / `.env.local`.
    Each secret `X` can also be given as a file path through `X_FILE` (Docker secrets).
    """

    # --- Main Settings
    FRONTEND_URL: str
    BACKEND_URL: str
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    # Allowed origins, in addition to FRONTEND_URL.
    CORS_ORIGINS: list[str] = DEFAULT_CORS_ORIGINS

    # --- Database Settings ---
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: Optional[str] = None
    DB_PASSWORD_FILE: Optional[str] = None

    # --- Search Engine Settings ---
    MEILI_HOST: str
    MEILI_PORT: int
    MEILI_MASTER_KEY: Optional[str] = None
    MEILI_MASTER_KEY_FILE: Optional[str] = None

    # --- Media Service (ffmpeg conversions) ---
    MEDIA_SERVICE_URL: str = "http://media:8000"
    MEDIA_SERVICE_TIMEOUT: float = 120.0

    # --- Mail Settings
    MAIL_ADDRESS: str
    MAIL_HOST: str
    MAIL_PORT: int = 465
    # "ssl": implicit TLS (port 465), "starttls": upgrade (port 587), "none": plain (dev, e.g. Mailpit).
    MAIL_SECURITY: Literal["ssl", "starttls", "none"] = "ssl"
    # Login of the SMTP account. Defaults to MAIL_ADDRESS. No login when there is no password.
    MAIL_USERNAME: Optional[str] = None
    MAIL_PASSWORD: Optional[str] = None
    MAIL_PASSWORD_FILE: Optional[str] = None

    # --- Encryption Settings
    SECRET_KEY: Optional[str] = None
    SECRET_KEY_FILE: Optional[str] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def load_secret_files(self) -> "AppSettings":
        for name in ("DB_PASSWORD", "MEILI_MASTER_KEY", "MAIL_PASSWORD", "SECRET_KEY"):
            value = _read_secret_file(getattr(self, f"{name}_FILE"))
            if value:
                setattr(self, name, value)
        for name, label in (
            ("DB_PASSWORD", "Database password"),
            ("MEILI_MASTER_KEY", "Meilisearch master key"),
            ("SECRET_KEY", "Secret encryption key"),
        ):
            if not getattr(self, name):
                raise ValueError(f"{label} not found. Set {name} or {name}_FILE.")
        if not self.MAIL_USERNAME:
            self.MAIL_USERNAME = self.MAIL_ADDRESS
        return self

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def meilisearch_url(self) -> str:
        return f"http://{self.MEILI_HOST}:{self.MEILI_PORT}"

    @property
    def cors_origins(self) -> list[str]:
        origins = list(self.CORS_ORIGINS)
        frontend = self.FRONTEND_URL.rstrip("/")
        if frontend not in origins:
            origins.append(frontend)
        return origins


# Single, reusable instance of the settings
settings = AppSettings()

logging.basicConfig(
    level=settings.LOG_LEVEL.upper(),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
