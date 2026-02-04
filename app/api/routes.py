from fastapi import APIRouter
from app.api.v1.damage import router as damage_router

router = APIRouter()
router.include_router(damage_router, prefix="/v1", tags=["damage"])
