from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.middleware import REQUEST_ID_HEADER, get_request_id
from app.schemas.common import ApiError, ApiResponse


def build_success_response[DataT](request: Request, data: DataT) -> ApiResponse[DataT]:
    return ApiResponse[DataT](data=data, request_id=get_request_id(request))


def build_error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: dict[str, object] | None = None,
) -> JSONResponse:
    """按照统一协议构造错误响应。"""
    request_id = get_request_id(request)
    payload = ApiResponse[object](
        success=False,
        data=None,
        error=ApiError(code=code, message=message, details=details),
        request_id=request_id,
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json"),
        headers={REQUEST_ID_HEADER: request_id},
    )
