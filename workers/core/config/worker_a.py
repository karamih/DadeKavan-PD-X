from pydantic import Field

from workers.core.config.base import AppSettings


class WorkerASettings(AppSettings):
    worker_a_polling_interval: float = Field(default=0.35, gt=0)
    worker_a_max_concurrency: int = Field(default=5, ge=1)


worker_a_settings = WorkerASettings()
