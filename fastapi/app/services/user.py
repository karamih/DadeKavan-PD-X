import base64
import mimetypes


from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import (
    UserNotFoundError,
    UserPhotoNotFoundError,
)
from app.models.user import UserModel
from app.repositories.user import UserRepository


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def get_profile(self, user_id: int) -> UserModel:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError

        return user

    async def get_photo(self, user_id: int) -> tuple[str, str]:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError

        if not user.photo:
            raise UserPhotoNotFoundError

        media_root = settings.media_root.resolve()
        photo_path = (media_root / user.photo).resolve()

        if not photo_path.is_relative_to(media_root):
            raise UserPhotoNotFoundError

        if not photo_path.is_file():
            raise UserPhotoNotFoundError

        photo_bytes = await run_in_threadpool(photo_path.read_bytes)

        content_type, _ = mimetypes.guess_type(photo_path.name)

        encoded_photo = base64.b64encode(photo_bytes).decode("ascii")

        return encoded_photo, content_type or "application/octet-stream"
