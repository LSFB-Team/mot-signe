import os
from typing import Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class AppSettings(BaseSettings):
    """
    Centralized application settings.
    """
    # --- Main Settings
    FRONTEND_URL: str
    BACKEND_URL: str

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

    # --- Mail Engine Settings
    MAIL_ADDRESS: str
    MAIL_HOST: str
    MAIL_PORT: int = 465
    MAIL_PASSWORD: Optional[str] = None
    MAIL_PASSWORD_FILE: Optional[str] = None

    # --- Encryption Settings
    SECRET_KEY: Optional[str] = None
    SECRET_KEY_FILE: Optional[str] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # First check system environment variables,
    # if they aren't found, to look in a .env.local or .env file.
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @model_validator(mode='after')
    def get_password_from_file(self) -> 'AppSettings':
        if self.DB_PASSWORD_FILE and os.path.exists(self.DB_PASSWORD_FILE):
            with open(self.DB_PASSWORD_FILE, 'r', encoding='utf-8') as f:
                self.DB_PASSWORD = f.read().strip()
        if not self.DB_PASSWORD:
            raise ValueError("Database password not found. Set DB_PASSWORD or DB_PASSWORD_FILE.")
        return self

    @model_validator(mode='after')
    def get_meili_master_key_from_file(self) -> 'AppSettings':
        if self.MEILI_MASTER_KEY_FILE and os.path.exists(self.MEILI_MASTER_KEY_FILE):
            with open(self.MEILI_MASTER_KEY_FILE, 'r', encoding='utf-8') as f:
                self.MEILI_MASTER_KEY = f.read().strip()
        if not self.MEILI_MASTER_KEY:
            raise ValueError("Meilisearch master key not found. Set MEILI_MASTER_KEY or MEILI_MASTER_KEY_FILE.")
        return self

    @model_validator(mode='after')
    def get_mail_password_from_file(self) -> 'AppSettings':
        if self.MAIL_PASSWORD_FILE and os.path.exists(self.MAIL_PASSWORD_FILE):
            with open(self.MAIL_PASSWORD_FILE, 'r', encoding='utf-8') as f:
                self.MAIL_PASSWORD = f.read().strip()
        if not self.MAIL_PASSWORD:
            raise ValueError("Mail password not found. Set MAIL_PASSWORD or MAIL_PASSWORD_FILE.")
        return self

    @model_validator(mode='after')
    def get_secret_key_from_file(self) -> 'AppSettings':
        if self.SECRET_KEY_FILE and os.path.exists(self.SECRET_KEY_FILE):
            with open(self.SECRET_KEY_FILE, 'r', encoding='utf-8') as f:
                self.SECRET_KEY = f.read().strip()
        if not self.SECRET_KEY:
            raise ValueError("Secret encryption key not found. Set SECRET_KEY or SECRET_KEY_FILE.")
        return self

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def meilisearch_url(self) -> str:
        return f"http://{self.MEILI_HOST}:{self.MEILI_PORT}"

# Create a single, reusable instance of the settings
settings = AppSettings()
print(settings)