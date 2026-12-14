from workers.core.config.mysql import mysql_settings as settings
from workers.core.db.session import Database


database = Database(
    host=settings.mysql_host,
    port=settings.mysql_port,
    username=settings.mysql_user,
    password=settings.mysql_password.get_secret_value(),
    database=settings.mysql_database,
    pool_size=settings.mysql_pool_size,
    max_overflow=settings.mysql_max_overflow,
)
