import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.dependencies import get_db
from app.repositories.user import UserRepository
from app.services.user import UserService
from app.repositories.rtds import RTDSRepository
from app.services.rtds import RTDSService


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
)


async def verify_api_key(
    api_key: Annotated[str | None, Depends(api_key_header)],
) -> None:
    expected_api_key = settings.api_key.get_secret_value()

    if api_key is None or not secrets.compare_digest(
        api_key,
        expected_api_key,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )


def get_user_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserService:
    repository = UserRepository(db)
    return UserService(repository)


UserServiceDependency = Annotated[
    UserService,
    Depends(get_user_service),
]


def get_rtds_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RTDSService:
    repository = RTDSRepository(db)
    return RTDSService(repository)


RTDSServiceDependency = Annotated[
    RTDSService,
    Depends(get_rtds_service),
]
