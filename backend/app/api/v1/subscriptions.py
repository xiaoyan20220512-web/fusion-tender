from datetime import datetime

from fastapi import APIRouter, Request, Response, status

from app.api.dependencies import SessionDep
from app.core.responses import build_success_response
from app.repositories.records import RecordRepository
from app.schemas.common import ApiResponse, Page
from app.schemas.domain import (
    ExecutionCreate,
    ExecutionRead,
    SearchIntent,
    SubscriptionCreate,
    SubscriptionRead,
    SubscriptionUpdate,
)
from app.services.executions import create_execution_record, start_execution
from app.services.serializers import execution_to_schema, subscription_to_schema
from app.services.subscriptions import (
    calculate_next_run,
    create_subscription,
    require_subscription,
    update_subscription,
)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("", response_model=ApiResponse[Page[SubscriptionRead]], summary="订阅列表")
async def list_subscriptions(
    request: Request,
    session: SessionDep,
) -> ApiResponse[Page[SubscriptionRead]]:
    records = await RecordRepository(session).list_subscriptions()
    data = Page[SubscriptionRead](
        items=[subscription_to_schema(item) for item in records],
        page=1,
        page_size=20,
        total=len(records),
    )
    return build_success_response(request, data)


@router.post(
    "",
    response_model=ApiResponse[SubscriptionRead],
    status_code=status.HTTP_201_CREATED,
    summary="创建订阅",
)
async def add_subscription(
    payload: SubscriptionCreate,
    request: Request,
    session: SessionDep,
) -> ApiResponse[SubscriptionRead]:
    record = await create_subscription(session, payload)
    return build_success_response(request, subscription_to_schema(record))


@router.patch(
    "/{subscription_id}",
    response_model=ApiResponse[SubscriptionRead],
    summary="修改订阅",
)
async def patch_subscription(
    subscription_id: str,
    payload: SubscriptionUpdate,
    request: Request,
    session: SessionDep,
) -> ApiResponse[SubscriptionRead]:
    record = await require_subscription(session, subscription_id)
    record = await update_subscription(session, record, payload)
    return build_success_response(request, subscription_to_schema(record))


@router.post(
    "/{subscription_id}/pause",
    response_model=ApiResponse[SubscriptionRead],
    summary="暂停订阅",
)
async def pause_subscription(
    subscription_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[SubscriptionRead]:
    record = await require_subscription(session, subscription_id)
    record.status = "paused"
    record.next_run_time = None
    await session.commit()
    await session.refresh(record)
    return build_success_response(request, subscription_to_schema(record))


@router.post(
    "/{subscription_id}/resume",
    response_model=ApiResponse[SubscriptionRead],
    summary="恢复订阅",
)
async def resume_subscription(
    subscription_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[SubscriptionRead]:
    record = await require_subscription(session, subscription_id)
    record.status = "active"
    record.next_run_time = calculate_next_run(SearchIntent.model_validate(record.parsed_intent))
    await session.commit()
    await session.refresh(record)
    return build_success_response(request, subscription_to_schema(record))


@router.post(
    "/{subscription_id}/run-now",
    response_model=ApiResponse[ExecutionRead],
    status_code=status.HTTP_202_ACCEPTED,
    summary="立即运行订阅",
)
async def run_subscription_now(
    subscription_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[ExecutionRead]:
    subscription = await require_subscription(session, subscription_id)
    payload = ExecutionCreate(
        original_query=subscription.original_query,
        intent=subscription.parsed_intent,
    )
    execution = await create_execution_record(session, payload, subscription_id=subscription.id)
    subscription.last_execution_id = execution.id
    subscription.last_run_time = datetime.now().astimezone()
    subscription.next_run_time = calculate_next_run(
        SearchIntent.model_validate(subscription.parsed_intent),
        after=subscription.last_run_time,
    )
    await session.commit()
    start_execution(execution.id)
    return build_success_response(request, execution_to_schema(execution))


@router.delete(
    "/{subscription_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除订阅",
)
async def delete_subscription(
    subscription_id: str,
    session: SessionDep,
) -> Response:
    record = await require_subscription(session, subscription_id)
    await session.delete(record)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
