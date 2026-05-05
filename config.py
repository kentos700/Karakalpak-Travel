from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash-lite", alias="GEMINI_MODEL")
    weather_api_key: str = Field(default="", alias="WEATHER_API_KEY")
    weather_api_url: str = Field(
        default="https://api.weatherapi.com/v1/current.json",
        alias="WEATHER_API_URL",
    )
    database_url: str = Field(
        default=f"sqlite+aiosqlite:///{BASE_DIR / 'karakalpak_travel.db'}",
        alias="DATABASE_URL",
    )
    admin_ids: str = Field(default="", alias="ADMIN_IDS")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def admin_id_list(self) -> list[int]:
        values = []
        for item in self.admin_ids.split(","):
            item = item.strip()
            if item.isdigit():
                values.append(int(item))
        return values


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
