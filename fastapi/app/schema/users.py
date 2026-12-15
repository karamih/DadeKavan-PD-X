from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    date_joined: datetime
    created_at: datetime
    updated_at: datetime


class UserPhotoResponse(BaseModel):
    userid: int
    photo_base64: str
    content_type: str
