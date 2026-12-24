from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.user import UserCreate, UserOut
from app.services import user_service
from app.services.user_service import UsernameAlreadyExistsError
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED, summary="创建用户")
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> UserOut:
    try:
        user = await user_service.create_user(db, payload)
    except UsernameAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="用户名已存在") from exc
    return UserOut.model_validate(user)

@router.get("/me", response_model=UserOut, summary="当前登录用户")
async def read_current_user(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)


@router.get("/{user_id}", response_model=UserOut, summary="查询用户")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)) -> UserOut:
    user = await user_service.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return UserOut.model_validate(user)