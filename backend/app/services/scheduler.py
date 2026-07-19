from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import settings
from app.db.session import SessionLocal
from app.repositories.records import RecordRepository
from app.schemas.domain import ExecutionCreate, SearchIntent
from app.services.executions import create_execution_record, start_execution
from app.services.subscriptions import calculate_next_run

scheduler = AsyncIOScheduler(timezone="Asia/Shanghai")


def _normalize_datetime(value: datetime, timezone: ZoneInfo) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone)
    return value.astimezone(timezone)


async def run_due_subscriptions() -> None:
    async with SessionLocal() as session:
        records = await RecordRepository(session).list_active_subscriptions()
        for subscription in records:
            timezone = ZoneInfo(subscription.timezone)
            now = datetime.now(timezone)
            if subscription.next_run_time is None:
                continue
            next_run = _normalize_datetime(subscription.next_run_time, timezone)
            if next_run > now:
                continue

            intent = SearchIntent.model_validate(subscription.parsed_intent)
            payload = ExecutionCreate(
                original_query=subscription.original_query,
                intent=intent,
            )
            execution = await create_execution_record(
                session, payload, subscription_id=subscription.id
            )
            subscription.last_execution_id = execution.id
            subscription.last_run_time = now
            subscription.next_run_time = calculate_next_run(intent, after=now)
            if intent.schedule_type == "once" and subscription.next_run_time is None:
                subscription.status = "completed"
            await session.commit()
            start_execution(execution.id)


def start_scheduler() -> None:
    if not settings.scheduler_enabled or scheduler.running:
        return
    scheduler.add_job(
        run_due_subscriptions,
        "interval",
        seconds=20,
        id="subscription-scanner",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
