from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    DocumentRecord,
    ExecutionRecord,
    IntentParseRecord,
    SubscriptionRecord,
    SubscriptionSnapshotRecord,
    TenderItemRecord,
)


class RecordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, record):
        self.session.add(record)
        await self.session.flush()
        return record

    async def get_intent_parse(self, record_id: str) -> IntentParseRecord | None:
        return await self.session.get(IntentParseRecord, record_id)

    async def get_execution(self, record_id: str) -> ExecutionRecord | None:
        return await self.session.get(ExecutionRecord, record_id)

    async def get_subscription(self, record_id: str) -> SubscriptionRecord | None:
        return await self.session.get(SubscriptionRecord, record_id)

    async def get_document(self, record_id: str) -> DocumentRecord | None:
        return await self.session.get(DocumentRecord, record_id)

    async def list_execution_items(self, execution_id: str) -> Sequence[TenderItemRecord]:
        result = await self.session.scalars(
            select(TenderItemRecord)
            .where(TenderItemRecord.execution_id == execution_id)
            .order_by(TenderItemRecord.publish_date.desc())
        )
        return result.all()

    async def list_execution_documents(self, execution_id: str) -> Sequence[DocumentRecord]:
        result = await self.session.scalars(
            select(DocumentRecord)
            .where(DocumentRecord.execution_id == execution_id)
            .order_by(DocumentRecord.created_at.desc())
        )
        return result.all()

    async def list_subscriptions(self) -> Sequence[SubscriptionRecord]:
        result = await self.session.scalars(
            select(SubscriptionRecord).order_by(SubscriptionRecord.created_at.desc())
        )
        return result.all()

    async def list_active_subscriptions(self) -> Sequence[SubscriptionRecord]:
        result = await self.session.scalars(
            select(SubscriptionRecord).where(SubscriptionRecord.status == "active")
        )
        return result.all()

    async def get_snapshot(
        self, subscription_id: str, project_key: str
    ) -> SubscriptionSnapshotRecord | None:
        result = await self.session.scalars(
            select(SubscriptionSnapshotRecord).where(
                SubscriptionSnapshotRecord.subscription_id == subscription_id,
                SubscriptionSnapshotRecord.project_key == project_key,
            )
        )
        return result.first()
