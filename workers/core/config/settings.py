from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / "infra" / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    redis_host: str = "127.0.0.1"
    redis_port: int = 6204
    redis_password: SecretStr
    redis_channel: str = "DadeKavan-PD-X"
    redis_max_connections: int = Field(default=10, ge=1)

    worker_a_polling_interval: float = Field(default=0.35, gt=0)
    worker_a_max_concurrency: int = Field(default=5, ge=1)


settings = Settings()
