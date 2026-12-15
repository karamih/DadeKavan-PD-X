from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import UserModel


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: int) -> UserModel | None:
        statement = select(UserModel).where(UserModel.id == user_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()
