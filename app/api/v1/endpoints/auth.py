from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BusinessException, ErrorCode
from app.core.security import create_access_token
from app.db.session import get_db
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.common import ApiResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=ApiResponse[TokenResponse], summary="登录")
async def login(
    payload: LoginRequest, db: AsyncSession = Depends(get_db)
) -> ApiResponse[TokenResponse]:
    user = await auth_service.authenticate_user(db, payload.username, payload.password)
    if user is None:
        raise BusinessException(
            code=ErrorCode.INVALID_CREDENTIALS, message="用户名或密码错误", status_code=401
        )
    return ApiResponse(data=TokenResponse(access_token=create_access_token(user.id)))
