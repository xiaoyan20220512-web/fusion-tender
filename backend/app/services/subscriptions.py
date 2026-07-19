from __future__ import annotations

from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BusinessException
from app.models import SubscriptionRecord
from app.repositories.records import RecordRepository
from app.schemas.domain import SearchIntent, SubscriptionCreate, SubscriptionUpdate


def calculate_next_run(intent: SearchIntent, *, after: datetime | None = None) -> datetime | None:
    timezone = ZoneInfo(intent.timezone)
    now = after or datetime.now(timezone)
    now = now.replace(tzinfo=timezone) if now.tzinfo is None else now.astimezone(timezone)

    if intent.schedule_type == "once":
        if intent.scheduled_at and intent.scheduled_at > now:
            return intent.scheduled_at
        return None
    if intent.schedule_type == "daily":
        hour, minute = map(int, (intent.schedule_time or "09:00").split(":"))
        candidate = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if candidate <= now:
            candidate += timedelta(days=1)
        return candidate
    if intent.schedule_type == "weekly":
        hour, minute = map(int, (intent.schedule_time or "09:00").split(":"))
        days = ((intent.weekday or 1) - now.isoweekday()) % 7
        candidate = (now + timedelta(days=days)).replace(
            hour=hour, minute=minute, second=0, microsecond=0
        )
        if candidate <= now:
            candidate += timedelta(days=7)
        return candidate
    return None


async def create_subscription(
    session: AsyncSession, payload: SubscriptionCreate
) -> SubscriptionRecord:
    intent = payload.parsed_intent
    if intent.schedule_type == "none":
        raise BusinessException(
            code="SCHEDULE_REQUIRED",
            message="创建订阅必须包含单次、每日或每周执行计划",
        )
    record = SubscriptionRecord(
        id=str(uuid4()),
        original_query=payload.original_query,
        parsed_intent=intent.model_dump(mode="json"),
        schedule_type=intent.schedule_type,
        schedule_time=intent.schedule_time,
        scheduled_at=intent.scheduled_at,
        weekday=intent.weekday,
        timezone=intent.timezone,
        status="active",
        next_run_time=calculate_next_run(intent),
        last_run_time=None,
        last_execution_id=None,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return record


async def update_subscription(
    session: AsyncSession, record: SubscriptionRecord, payload: SubscriptionUpdate
) -> SubscriptionRecord:
    if payload.original_query is not None:
        record.original_query = payload.original_query
    if payload.parsed_intent is not None:
        intent = payload.parsed_intent
        if intent.schedule_type == "none":
            raise BusinessException(code="SCHEDULE_REQUIRED", message="订阅必须包含执行计划")
        record.parsed_intent = intent.model_dump(mode="json")
        record.schedule_type = intent.schedule_type
        record.schedule_time = intent.schedule_time
        record.scheduled_at = intent.scheduled_at
        record.weekday = intent.weekday
        record.timezone = intent.timezone
        record.next_run_time = calculate_next_run(intent) if record.status == "active" else None
    await session.commit()
    await session.refresh(record)
    return record


async def require_subscription(session: AsyncSession, subscription_id: str) -> SubscriptionRecord:
    record = await RecordRepository(session).get_subscription(subscription_id)
    if record is None:
        raise BusinessException(
            code="SUBSCRIPTION_NOT_FOUND",
            message="订阅不存在",
            status_code=404,
        )
    return record
