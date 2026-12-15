from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class FastAPISettings(BaseSettings):
    api_key: SecretStr

    media_root: Path = PROJECT_ROOT / "django" / "media"

    mysql_host: str = "127.0.0.1"
    mysql_port: int = Field(default=6206, ge=1, le=65535)
    mysql_user: str
    mysql_password: SecretStr
    mysql_database: str

    mysql_pool_size: int = Field(default=5, ge=1)
    mysql_max_overflow: int = Field(default=10, ge=0)

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / "infra" / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> FastAPISettings:
    return FastAPISettings()


settings = get_settings()
