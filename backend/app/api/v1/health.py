from fastapi import APIRouter, Request

from app.core.config import settings
from app.core.middleware import get_request_id
from app.schemas.common import ApiResponse
from app.schemas.health import HealthData

router = APIRouter(tags=["system"])


# FastAPI 进程能否响应。
@router.get(
    "/health",
    response_model=ApiResponse[HealthData],
    summary="应用健康检查",
)
async def health_check(request: Request) -> ApiResponse[HealthData]:
    return ApiResponse[HealthData](
        data=HealthData(
            status="healthy",
            application=settings.app_name,
            version=settings.app_version,
        ),
        request_id=get_request_id(request),
    )
