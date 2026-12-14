from pydantic import Field, SecretStr

from workers.core.config.base import AppSettings


class RedisSettings(AppSettings):
    redis_host: str = "127.0.0.1"
    redis_port: int = Field(default=6204, ge=1, le=65535)
    redis_password: SecretStr
    redis_channel: str
    redis_max_connections: int = Field(default=10, ge=1)


redis_settings = RedisSettings()
