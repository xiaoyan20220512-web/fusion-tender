from pydantic import BaseModel


class ApiError(BaseModel):
    code: str
    message: str
    details: dict[str, object] | None = None


class ApiResponse[DataT](BaseModel):
    success: bool = True
    data: DataT | None
    error: ApiError | None = None
    request_id: str
