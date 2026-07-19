from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

ExecutionType = Literal["immediate", "scheduled", "immediate_and_scheduled"]
ScheduleType = Literal["none", "once", "daily", "weekly"]
DateRangeType = Literal["absolute", "relative"]
RelativeUnit = Literal["day", "week", "month"]
ExecutionStatus = Literal[
    "queued", "running", "partial_success", "succeeded", "failed", "cancelled"
]
StageStatus = Literal["pending", "running", "succeeded", "failed", "skipped"]
ExecutionStageName = Literal[
    "intent_parsing",
    "source_search",
    "list_crawling",
    "detail_crawling",
    "content_cleaning",
    "condition_filtering",
    "deduplication",
    "document_generation",
    "completed",
]
SubscriptionStatus = Literal["active", "paused", "completed"]


class SearchIntent(BaseModel):
    original_query: str = Field(min_length=1, max_length=300)
    keywords: list[str] = Field(default_factory=list, max_length=20)
    exclude_keywords: list[str] = Field(default_factory=list, max_length=20)
    region: str | None = Field(default=None, max_length=80)
    date_range_type: DateRangeType
    start_date: date
    end_date: date
    relative_value: int | None = Field(default=None, ge=1, le=365)
    relative_unit: RelativeUnit | None = None
    min_amount: float | None = Field(default=None, ge=0)
    max_amount: float | None = Field(default=None, ge=0)
    execution_type: ExecutionType
    schedule_type: ScheduleType
    scheduled_at: datetime | None = None
    schedule_time: str | None = None
    weekday: int | None = Field(default=None, ge=1, le=7)
    timezone: str = Field(default="Asia/Shanghai", max_length=80)

    @field_validator("keywords", "exclude_keywords")
    @classmethod
    def normalize_keywords(cls, values: list[str]) -> list[str]:
        normalized: list[str] = []
        for value in values:
            clean = value.strip()
            if clean and clean not in normalized:
                normalized.append(clean)
        return normalized

    @field_validator("schedule_time")
    @classmethod
    def validate_schedule_time(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parts = value.split(":")
        if len(parts) != 2:
            raise ValueError("schedule_time 必须为 HH:MM")
        hour, minute = parts
        if not (hour.isdigit() and minute.isdigit()):
            raise ValueError("schedule_time 必须为 HH:MM")
        if not 0 <= int(hour) <= 23 or not 0 <= int(minute) <= 59:
            raise ValueError("schedule_time 超出有效范围")
        return f"{int(hour):02d}:{int(minute):02d}"

    @model_validator(mode="after")
    def validate_ranges_and_schedule(self) -> SearchIntent:
        if self.start_date > self.end_date:
            raise ValueError("start_date 不能晚于 end_date")
        if (
            self.min_amount is not None
            and self.max_amount is not None
            and self.min_amount > self.max_amount
        ):
            raise ValueError("min_amount 不能大于 max_amount")
        if self.date_range_type == "relative" and (
            self.relative_value is None or self.relative_unit is None
        ):
            raise ValueError("相对时间必须包含 relative_value 和 relative_unit")
        if self.schedule_type == "daily" and self.schedule_time is None:
            raise ValueError("每日订阅必须包含 schedule_time")
        if self.schedule_type == "weekly" and (self.schedule_time is None or self.weekday is None):
            raise ValueError("每周订阅必须包含 weekday 和 schedule_time")
        if self.schedule_type == "once" and self.scheduled_at is None:
            raise ValueError("单次定时任务必须包含 scheduled_at")
        return self


class IntentParseRequest(BaseModel):
    original_query: str = Field(min_length=1, max_length=300)
    reference_time: datetime | None = None
    timezone: str = Field(default="Asia/Shanghai", max_length=80)


class IntentParseResult(BaseModel):
    parse_id: str
    intent: SearchIntent
    warnings: list[str]
    ambiguous_fields: list[str]
    requires_confirmation: bool = True
    reference_time: datetime


class AttachmentLink(BaseModel):
    name: str | None = None
    url: str


class TenderItemRead(BaseModel):
    id: str
    title: str
    publish_date: date
    source_name: str
    source_url: str
    content: str
    summary: str
    attachment_urls: list[AttachmentLink]
    region: str | None = None
    project_number: str | None = None
    purchaser: str | None = None
    fingerprint: str
    amount: float | None = None
    evidence: dict[str, object] = Field(default_factory=dict)


class ExecutionStage(BaseModel):
    stage: ExecutionStageName
    label: str
    status: StageStatus
    message: str | None = None
    completed_units: int | None = None
    total_units: int | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class ExecutionStatistics(BaseModel):
    discovered_count: int = 0
    date_filtered_count: int = 0
    region_filtered_count: int = 0
    topic_filtered_count: int = 0
    filtered_count: int = 0
    deduplicated_count: int = 0
    final_count: int = 0


class SourceRun(BaseModel):
    source_name: str
    status: Literal["pending", "running", "succeeded", "failed"]
    discovered_count: int = 0
    error_message: str | None = None


class ExecutionRead(BaseModel):
    id: str
    subscription_id: str | None = None
    original_query: str
    intent_snapshot: SearchIntent
    status: ExecutionStatus
    current_stage: ExecutionStageName
    progress_percent: int | None = Field(default=None, ge=0, le=100)
    statistics: ExecutionStatistics
    stages: list[ExecutionStage]
    source_runs: list[SourceRun]
    warnings: list[str]
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class ExecutionCreate(BaseModel):
    parse_id: str | None = None
    original_query: str = Field(min_length=1, max_length=300)
    intent: SearchIntent


class SubscriptionCreate(BaseModel):
    original_query: str = Field(min_length=1, max_length=300)
    parsed_intent: SearchIntent


class SubscriptionUpdate(BaseModel):
    original_query: str | None = Field(default=None, min_length=1, max_length=300)
    parsed_intent: SearchIntent | None = None


class SubscriptionRead(BaseModel):
    id: str
    original_query: str
    parsed_intent: SearchIntent
    schedule_type: Literal["once", "daily", "weekly"]
    schedule_time: str | None = None
    scheduled_at: datetime | None = None
    weekday: int | None = None
    timezone: str
    status: SubscriptionStatus
    next_run_time: datetime | None = None
    last_run_time: datetime | None = None
    last_execution_id: str | None = None
    created_at: datetime


class GeneratedDocumentRead(BaseModel):
    id: str
    execution_id: str
    filename: str
    created_at: datetime
    download_url: str
