from datetime import datetime

from fastapi import APIRouter, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import SessionDep
from app.core.exceptions import BusinessException
from app.core.responses import build_success_response
from app.repositories.records import RecordRepository
from app.schemas.common import ApiResponse, Page
from app.schemas.domain import (
    ExecutionCreate,
    ExecutionRead,
    GeneratedDocumentRead,
    TenderItemRead,
)
from app.services.executions import (
    cancel_execution_task,
    create_execution_record,
    start_execution,
)
from app.services.serializers import (
    document_to_schema,
    execution_to_schema,
    item_to_schema,
)

router = APIRouter(prefix="/executions", tags=["executions"])


async def require_execution(session: AsyncSession, execution_id: str):
    record = await RecordRepository(session).get_execution(execution_id)
    if record is None:
        raise BusinessException(
            code="EXECUTION_NOT_FOUND",
            message="执行任务不存在",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return record


@router.post(
    "",
    response_model=ApiResponse[ExecutionRead],
    status_code=status.HTTP_202_ACCEPTED,
    summary="创建立即查询任务",
)
async def create_execution(
    payload: ExecutionCreate,
    request: Request,
    session: SessionDep,
) -> ApiResponse[ExecutionRead]:
    if payload.parse_id:
        parse_record = await RecordRepository(session).get_intent_parse(payload.parse_id)
        if parse_record is None:
            raise BusinessException(
                code="PARSE_NOT_FOUND",
                message="意图解析记录不存在或已失效",
                status_code=status.HTTP_404_NOT_FOUND,
            )
    record = await create_execution_record(session, payload)
    start_execution(record.id)
    return build_success_response(request, execution_to_schema(record))


@router.get(
    "/{execution_id}",
    response_model=ApiResponse[ExecutionRead],
    summary="查询任务状态",
)
async def get_execution(
    execution_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[ExecutionRead]:
    return build_success_response(
        request, execution_to_schema(await require_execution(session, execution_id))
    )


@router.get(
    "/{execution_id}/items",
    response_model=ApiResponse[Page[TenderItemRead]],
    summary="查询任务结果",
)
async def get_execution_items(
    execution_id: str,
    request: Request,
    session: SessionDep,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> ApiResponse[Page[TenderItemRead]]:
    await require_execution(session, execution_id)
    records = await RecordRepository(session).list_execution_items(execution_id)
    start = (page - 1) * page_size
    selected = records[start : start + page_size]
    result = Page[TenderItemRead](
        items=[item_to_schema(record) for record in selected],
        page=page,
        page_size=page_size,
        total=len(records),
    )
    return build_success_response(request, result)


@router.get(
    "/{execution_id}/documents",
    response_model=ApiResponse[list[GeneratedDocumentRead]],
    summary="查询任务生成文档",
)
async def get_execution_documents(
    execution_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[list[GeneratedDocumentRead]]:
    await require_execution(session, execution_id)
    records = await RecordRepository(session).list_execution_documents(execution_id)
    return build_success_response(request, [document_to_schema(item) for item in records])


@router.post(
    "/{execution_id}/retry",
    response_model=ApiResponse[ExecutionRead],
    status_code=status.HTTP_202_ACCEPTED,
    summary="重试查询任务",
)
async def retry_execution(
    execution_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[ExecutionRead]:
    previous = await require_execution(session, execution_id)
    payload = ExecutionCreate(
        original_query=previous.original_query,
        intent=previous.intent_snapshot,
    )
    record = await create_execution_record(
        session, payload, subscription_id=previous.subscription_id
    )
    start_execution(record.id)
    return build_success_response(request, execution_to_schema(record))


@router.post(
    "/{execution_id}/cancel",
    response_model=ApiResponse[ExecutionRead],
    summary="取消查询任务",
)
async def cancel_execution(
    execution_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[ExecutionRead]:
    record = await require_execution(session, execution_id)
    if record.status in {"queued", "running"}:
        cancel_execution_task(record.id)
        record.status = "cancelled"
        record.error_message = None
        record.finished_at = datetime.now().astimezone()
        stages = [dict(item) for item in record.stages]
        for stage in stages:
            if stage["status"] in {"pending", "running"}:
                stage["status"] = "skipped"
                stage["message"] = "任务已由用户取消"
        record.stages = stages
        await session.commit()
        await session.refresh(record)
    return build_success_response(request, execution_to_schema(record))
