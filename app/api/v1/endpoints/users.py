from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.exceptions import BusinessException, ErrorCode
from app.db.session import get_db
from app.models.user import User
from app.schemas.common import ApiResponse, PageParams, PageResult
from app.schemas.user import UserCreate, UserOut
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "", response_model=ApiResponse[UserOut], status_code=status.HTTP_201_CREATED, summary="创建用户"
)
async def create_user(
    payload: UserCreate, db: AsyncSession = Depends(get_db)
) -> ApiResponse[UserOut]:
    user = await user_service.create_user(db, payload)
    return ApiResponse(data=UserOut.model_validate(user))


@router.get("", response_model=ApiResponse[PageResult[UserOut]], summary="用户列表")
async def list_users(
    params: Annotated[PageParams, Query()],
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[PageResult[UserOut]]:
    users, total = await user_service.list_users(db, params.page, params.page_size)
    return ApiResponse(
        data=PageResult(
            items=[UserOut.model_validate(u) for u in users],
            total=total,
            page=params.page,
            page_size=params.page_size,
        )
    )


@router.get("/me", response_model=ApiResponse[UserOut], summary="当前登录用户")
async def read_current_user(current_user: User = Depends(get_current_user)) -> ApiResponse[UserOut]:
    return ApiResponse(data=UserOut.model_validate(current_user))


@router.get("/{user_id}", response_model=ApiResponse[UserOut], summary="查询用户")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)) -> ApiResponse[UserOut]:
    user = await user_service.get_user(db, user_id)
    if user is None:
        raise BusinessException(
            code=ErrorCode.USER_NOT_FOUND,
            message="用户不存在",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return ApiResponse(data=UserOut.model_validate(user))
