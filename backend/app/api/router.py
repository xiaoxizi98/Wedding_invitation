from fastapi import APIRouter
from app.api.upload import router as upload_router
from app.api.generate import router as generate_router
from app.api.auth import router as auth_router

api_router = APIRouter(prefix="/api")
api_router.include_router(upload_router)
api_router.include_router(generate_router)
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
