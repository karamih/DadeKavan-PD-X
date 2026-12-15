from fastapi import APIRouter

from app.api.endpoints import users
from app.api.endpoints import rtds


api_router = APIRouter()

api_router.include_router(users.router)
api_router.include_router(rtds.router)
