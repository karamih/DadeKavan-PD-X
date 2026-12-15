from fastapi import Depends, FastAPI
from app.api.router import api_router
from app.api.dependencies import verify_api_key


app = FastAPI(
    title="Real-Time Data Pipeline API",
    description="API for user profiles and real-time market data.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    dependencies=[Depends(verify_api_key)],
)

app.include_router(api_router)
