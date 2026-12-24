from pydantic import BaseModel, Field


class ApiResponse[T](BaseModel):
    code: int = 0
    message: str = "ok"
    data: T | None = None


class PageParams(BaseModel):
    page: int = Field(default=1, ge=1, description="页码，从 1 开始")
    page_size: int = Field(default=10, ge=1, le=100, description="每页条数，最大 100")


class PageResult[T](BaseModel):
    items: list[T]
    total: int
    page: int
    page_size: int
