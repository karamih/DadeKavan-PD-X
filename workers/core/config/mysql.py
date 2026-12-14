from pydantic import Field, SecretStr

from workers.core.config.base import AppSettings


class MySQLSettings(AppSettings):
    mysql_host: str = "127.0.0.1"
    mysql_port: int = Field(default=6206, ge=1, le=65535)
    mysql_user: str
    mysql_password: SecretStr
    mysql_database: str

    mysql_pool_size: int = Field(default=5, ge=1)
    mysql_max_overflow: int = Field(default=10, ge=0)


mysql_settings = MySQLSettings()
