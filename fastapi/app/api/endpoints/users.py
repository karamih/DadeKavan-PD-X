from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import UserServiceDependency
from app.core.exceptions import UserNotFoundError, UserPhotoNotFoundError
from app.schema.users import UserPhotoResponse, UserProfileResponse


router = APIRouter(
    prefix="/api/users",
    tags=["Users"],
)


@router.get("/get/profile/{userid}", response_model=UserProfileResponse)
async def get_user_profile(
    userid: int, service: UserServiceDependency
) -> UserProfileResponse:
    try:
        user = await service.get_profile(userid)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        ) from None

    return UserProfileResponse.model_validate(user)


@router.get("/get/photo/{userid}", response_model=UserPhotoResponse)
async def get_user_photo(
    userid: int, service: UserServiceDependency
) -> UserPhotoResponse:
    try:
        photo_base64, content_type = await service.get_photo(userid)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        ) from None
    except UserPhotoNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile photo not found",
        ) from None

    return UserPhotoResponse(
        userid=userid,
        photo_base64=photo_base64,
        content_type=content_type,
    )
