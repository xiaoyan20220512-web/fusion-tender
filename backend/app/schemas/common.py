from pydantic import BaseModel, Field


class ApiError(BaseModel):
    code: str
    message: str
    details: dict[str, object] | None = None


class ApiResponse[DataT](BaseModel):
    success: bool = True
    data: DataT | None
    error: ApiError | None = None
    request_id: str


class Page[ItemT](BaseModel):
    items: list[ItemT]
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=200)
    total: int = Field(ge=0)
