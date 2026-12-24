from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.common import ApiResponse

router = APIRouter()


@router.get("/health", response_model=ApiResponse[dict[str, str]], summary="健康检查")
async def health_check(db: AsyncSession = Depends(get_db)) -> ApiResponse[dict[str, str]]:
    await db.execute(text("SELECT 1"))
    return ApiResponse(data={"status": "ok"})
