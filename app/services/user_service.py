from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BusinessException, ErrorCode
from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user(db: AsyncSession, user_id: int) -> User | None:
    return await db.get(User, user_id)


async def list_users(db: AsyncSession, page: int, page_size: int) -> tuple[list[User], int]:
    total = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    stmt = (
        select(User)
        .order_by(User.id.desc())
        .limit(page_size)
        .offset((page - 1) * page_size)
    )
    users = (await db.execute(stmt)).scalars().all()
    return list(users), total


async def create_user(db: AsyncSession, payload: UserCreate) -> User:
    if await get_user_by_username(db, payload.username) is not None:
        raise BusinessException(code=ErrorCode.USERNAME_EXISTS, message="用户名已存在", status_code=409)

    user = User(
        username=payload.username,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise BusinessException(
            code=ErrorCode.USERNAME_EXISTS, message="用户名已存在", status_code=409
        ) from exc
    await db.refresh(user)
    return user
