from __future__ import annotations

from app.models import DocumentRecord, ExecutionRecord, SubscriptionRecord, TenderItemRecord
from app.schemas.domain import (
    ExecutionRead,
    GeneratedDocumentRead,
    SubscriptionRead,
    TenderItemRead,
)


def execution_to_schema(record: ExecutionRecord) -> ExecutionRead:
    return ExecutionRead.model_validate(
        {
            "id": record.id,
            "subscription_id": record.subscription_id,
            "original_query": record.original_query,
            "intent_snapshot": record.intent_snapshot,
            "status": record.status,
            "current_stage": record.current_stage,
            "progress_percent": record.progress_percent,
            "statistics": record.statistics,
            "stages": record.stages,
            "source_runs": record.source_runs,
            "warnings": record.warnings,
            "error_message": record.error_message,
            "started_at": record.started_at,
            "finished_at": record.finished_at,
        }
    )


def item_to_schema(record: TenderItemRecord) -> TenderItemRead:
    return TenderItemRead.model_validate(
        {
            "id": record.id,
            "title": record.title,
            "publish_date": record.publish_date,
            "source_name": record.source_name,
            "source_url": record.source_url,
            "content": record.content,
            "summary": record.summary,
            "attachment_urls": record.attachment_urls,
            "region": record.region,
            "project_number": record.project_number,
            "purchaser": record.purchaser,
            "fingerprint": record.fingerprint,
            "amount": record.amount,
            "evidence": record.evidence,
        }
    )


def subscription_to_schema(record: SubscriptionRecord) -> SubscriptionRead:
    return SubscriptionRead.model_validate(
        {
            "id": record.id,
            "original_query": record.original_query,
            "parsed_intent": record.parsed_intent,
            "schedule_type": record.schedule_type,
            "schedule_time": record.schedule_time,
            "scheduled_at": record.scheduled_at,
            "weekday": record.weekday,
            "timezone": record.timezone,
            "status": record.status,
            "next_run_time": record.next_run_time,
            "last_run_time": record.last_run_time,
            "last_execution_id": record.last_execution_id,
            "created_at": record.created_at,
        }
    )


def document_to_schema(record: DocumentRecord) -> GeneratedDocumentRead:
    return GeneratedDocumentRead(
        id=record.id,
        execution_id=record.execution_id,
        filename=record.filename,
        created_at=record.created_at,
        download_url=f"/documents/{record.id}/download",
    )
