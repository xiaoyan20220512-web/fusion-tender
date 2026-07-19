from __future__ import annotations

import asyncio
from datetime import datetime
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.crawlers.base import CrawlerAdapter, TenderDraft
from app.crawlers.registry import get_crawler_registry
from app.db.session import SessionLocal
from app.models import ExecutionRecord, SubscriptionSnapshotRecord, TenderItemRecord
from app.processing.pipeline import (
    content_hash,
    deduplicate_drafts,
    filter_drafts,
    project_fingerprint,
)
from app.repositories.records import RecordRepository
from app.schemas.domain import ExecutionCreate, SearchIntent
from app.services.documents import generate_execution_document

STAGE_DEFINITIONS = [
    ("intent_parsing", "意图解析", "已确认查询关键词、地区与时间范围"),
    ("source_search", "搜索数据来源", "正在选择并连接已配置的数据来源"),
    ("list_crawling", "抓取列表页", "正在收集候选公告列表"),
    ("detail_crawling", "抓取详情页", "正在读取公告正文和附件链接"),
    ("content_cleaning", "内容清洗", "正在清理页面结构和无关文本"),
    ("condition_filtering", "条件过滤", "正在应用日期、地区、主题和金额条件"),
    ("deduplication", "跨来源去重", "正在识别重复和高度相似项目"),
    ("document_generation", "Word 文件生成", "正在整理本次查询报告"),
    ("completed", "执行完成", "结果和报告已准备完成"),
]

PROGRESS = {name: index * 12 for index, (name, _, _) in enumerate(STAGE_DEFINITIONS)}
PROGRESS["completed"] = 100

_tasks: dict[str, asyncio.Task[None]] = {}


def _initial_stages() -> list[dict[str, object]]:
    return [
        {
            "stage": name,
            "label": label,
            "status": "pending",
            "message": message,
            "completed_units": None,
            "total_units": None,
            "started_at": None,
            "finished_at": None,
        }
        for name, label, message in STAGE_DEFINITIONS
    ]


def _statistics() -> dict[str, int]:
    return {
        "discovered_count": 0,
        "date_filtered_count": 0,
        "region_filtered_count": 0,
        "topic_filtered_count": 0,
        "filtered_count": 0,
        "deduplicated_count": 0,
        "final_count": 0,
    }


async def create_execution_record(
    session: AsyncSession,
    payload: ExecutionCreate,
    *,
    subscription_id: str | None = None,
) -> ExecutionRecord:
    adapters = get_crawler_registry()
    record = ExecutionRecord(
        id=str(uuid4()),
        subscription_id=subscription_id,
        original_query=payload.original_query,
        intent_snapshot=payload.intent.model_dump(mode="json"),
        status="queued",
        current_stage="intent_parsing",
        progress_percent=0,
        statistics=_statistics(),
        stages=_initial_stages(),
        source_runs=[
            {
                "source_name": adapter.name,
                "status": "pending",
                "discovered_count": 0,
                "error_message": None,
            }
            for adapter in adapters
        ],
        warnings=[],
        error_message=None,
        started_at=None,
        finished_at=None,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return record


def start_execution(execution_id: str) -> None:
    task = _tasks.get(execution_id)
    if task and not task.done():
        return
    task = asyncio.create_task(run_execution(execution_id), name=f"execution:{execution_id}")
    _tasks[execution_id] = task
    task.add_done_callback(lambda _: _tasks.pop(execution_id, None))


def cancel_execution_task(execution_id: str) -> None:
    task = _tasks.get(execution_id)
    if task and not task.done():
        task.cancel()


async def wait_for_execution(execution_id: str) -> None:
    task = _tasks.get(execution_id)
    if task:
        await task


async def _set_stage(
    session: AsyncSession,
    execution: ExecutionRecord,
    stage_name: str,
    status: str,
    *,
    message: str | None = None,
) -> None:
    now = datetime.now().astimezone()
    stages = [dict(item) for item in execution.stages]
    for stage in stages:
        if stage["stage"] == stage_name:
            stage["status"] = status
            if message is not None:
                stage["message"] = message
            if status == "running" and stage["started_at"] is None:
                stage["started_at"] = now.isoformat()
            if status in {"succeeded", "failed", "skipped"}:
                stage["finished_at"] = now.isoformat()
            break
    execution.stages = stages
    execution.current_stage = stage_name
    execution.progress_percent = PROGRESS.get(stage_name, execution.progress_percent)
    await session.commit()


async def _run_source(
    adapter: CrawlerAdapter, intent: SearchIntent
) -> tuple[CrawlerAdapter, list[TenderDraft] | Exception]:
    try:
        result = await asyncio.wait_for(adapter.search(intent), timeout=30)
        return adapter, result
    except Exception as exc:  # noqa: BLE001 - 来源故障必须被隔离并记录
        return adapter, exc


def _update_source_runs(
    execution: ExecutionRecord,
    results: list[tuple[CrawlerAdapter, list[TenderDraft] | Exception]],
) -> None:
    values = []
    for adapter, result in results:
        if isinstance(result, Exception):
            values.append(
                {
                    "source_name": adapter.name,
                    "status": "failed",
                    "discovered_count": 0,
                    "error_message": str(result),
                }
            )
        else:
            values.append(
                {
                    "source_name": adapter.name,
                    "status": "succeeded",
                    "discovered_count": len(result),
                    "error_message": None,
                }
            )
    execution.source_runs = values


async def _apply_subscription_incremental(
    session: AsyncSession,
    subscription_id: str,
    items: list[TenderDraft],
) -> list[TenderDraft]:
    repository = RecordRepository(session)
    now = datetime.now().astimezone()
    changed: list[TenderDraft] = []
    for item in items:
        project_key = project_fingerprint(item)
        digest = content_hash(item)
        snapshot = await repository.get_snapshot(subscription_id, project_key)
        snapshot_data = {
            "title": item.title,
            "publish_date": item.publish_date.isoformat(),
            "source_name": item.source_name,
            "source_url": item.source_url,
            "project_number": item.project_number,
            "purchaser": item.purchaser,
            "amount": item.amount,
        }
        if snapshot is None:
            changed.append(item)
            session.add(
                SubscriptionSnapshotRecord(
                    id=str(uuid4()),
                    subscription_id=subscription_id,
                    project_key=project_key,
                    content_hash=digest,
                    item_snapshot=snapshot_data,
                    first_seen_at=now,
                    last_seen_at=now,
                    last_change_type="new",
                )
            )
        else:
            snapshot.last_seen_at = now
            if snapshot.content_hash != digest:
                changed.append(item)
                snapshot.content_hash = digest
                snapshot.item_snapshot = snapshot_data
                snapshot.last_change_type = "updated"
            else:
                snapshot.last_change_type = "unchanged"
    await session.flush()
    return changed


async def _persist_items(
    session: AsyncSession, execution_id: str, drafts: list[TenderDraft]
) -> list[TenderItemRecord]:
    records: list[TenderItemRecord] = []
    for item in drafts:
        record = TenderItemRecord(
            id=str(uuid4()),
            execution_id=execution_id,
            title=item.title,
            publish_date=item.publish_date.isoformat(),
            source_name=item.source_name,
            source_url=item.source_url,
            content=item.content,
            summary=item.summary,
            attachment_urls=item.attachment_urls,
            region=item.region,
            project_number=item.project_number,
            purchaser=item.purchaser,
            fingerprint=project_fingerprint(item),
            amount=item.amount,
            evidence=item.evidence,
        )
        session.add(record)
        records.append(record)
    await session.flush()
    return records


async def run_execution(execution_id: str) -> None:
    async with SessionLocal() as session:
        execution = await RecordRepository(session).get_execution(execution_id)
        if execution is None:
            return
        try:
            execution.status = "running"
            execution.started_at = datetime.now().astimezone()
            await _set_stage(session, execution, "intent_parsing", "running")
            intent = SearchIntent.model_validate(execution.intent_snapshot)
            await _set_stage(session, execution, "intent_parsing", "succeeded")

            if execution.status == "cancelled":
                return
            await _set_stage(session, execution, "source_search", "running")
            adapters = get_crawler_registry()
            if not adapters:
                raise RuntimeError("没有配置可用的数据来源")
            await _set_stage(
                session,
                execution,
                "source_search",
                "succeeded",
                message=f"已选择 {len(adapters)} 个数据来源",
            )

            await _set_stage(session, execution, "list_crawling", "running")
            results = await asyncio.gather(*(_run_source(adapter, intent) for adapter in adapters))
            _update_source_runs(execution, results)
            successful = [item for _, value in results if isinstance(value, list) for item in value]
            failures = [value for _, value in results if isinstance(value, Exception)]
            if failures:
                execution.warnings = [f"{len(failures)} 个数据来源执行失败，其他来源继续处理。"]
            if not successful and failures:
                raise RuntimeError("所有数据来源均执行失败")
            await _set_stage(session, execution, "list_crawling", "succeeded")

            await _set_stage(session, execution, "detail_crawling", "running")
            await _set_stage(session, execution, "detail_crawling", "succeeded")
            await _set_stage(session, execution, "content_cleaning", "running")
            await _set_stage(session, execution, "content_cleaning", "succeeded")

            await _set_stage(session, execution, "condition_filtering", "running")
            filtered, statistics = filter_drafts(successful, intent)
            execution.statistics = statistics
            await _set_stage(session, execution, "condition_filtering", "succeeded")

            await _set_stage(session, execution, "deduplication", "running")
            deduplicated = deduplicate_drafts(filtered)
            if execution.subscription_id:
                deduplicated = await _apply_subscription_incremental(
                    session, execution.subscription_id, deduplicated
                )
            statistics = dict(execution.statistics)
            statistics["deduplicated_count"] = len(deduplicated)
            statistics["final_count"] = len(deduplicated)
            execution.statistics = statistics
            records = await _persist_items(session, execution.id, deduplicated)
            await _set_stage(session, execution, "deduplication", "succeeded")

            await _set_stage(session, execution, "document_generation", "running")
            await generate_execution_document(session, execution, records)
            await _set_stage(session, execution, "document_generation", "succeeded")

            await _set_stage(session, execution, "completed", "running")
            execution.status = "partial_success" if failures else "succeeded"
            execution.finished_at = datetime.now().astimezone()
            execution.progress_percent = 100
            await _set_stage(session, execution, "completed", "succeeded")
        except Exception as exc:  # noqa: BLE001 - 任务边界负责落库错误
            execution.status = "failed"
            execution.error_message = str(exc)
            execution.finished_at = datetime.now().astimezone()
            await _set_stage(
                session,
                execution,
                execution.current_stage,
                "failed",
                message=f"执行失败：{exc}",
            )
            await session.commit()
