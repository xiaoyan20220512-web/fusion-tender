from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now().astimezone()


class IntentParseRecord(Base):
    __tablename__ = "intent_parses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    original_query: Mapped[str] = mapped_column(Text)
    intent: Mapped[dict[str, object]] = mapped_column(JSON)
    warnings: Mapped[list[str]] = mapped_column(JSON, default=list)
    ambiguous_fields: Mapped[list[str]] = mapped_column(JSON, default=list)
    reference_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class ExecutionRecord(Base):
    __tablename__ = "executions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    subscription_id: Mapped[str | None] = mapped_column(
        ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    original_query: Mapped[str] = mapped_column(Text)
    intent_snapshot: Mapped[dict[str, object]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(32), index=True)
    current_stage: Mapped[str] = mapped_column(String(40))
    progress_percent: Mapped[int | None]
    statistics: Mapped[dict[str, int]] = mapped_column(JSON)
    stages: Mapped[list[dict[str, object]]] = mapped_column(JSON)
    source_runs: Mapped[list[dict[str, object]]] = mapped_column(JSON)
    warnings: Mapped[list[str]] = mapped_column(JSON, default=list)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )

    items: Mapped[list[TenderItemRecord]] = relationship(
        back_populates="execution", cascade="all, delete-orphan"
    )
    documents: Mapped[list[DocumentRecord]] = relationship(
        back_populates="execution", cascade="all, delete-orphan"
    )


class TenderItemRecord(Base):
    __tablename__ = "tender_items"
    __table_args__ = (
        Index("ix_tender_execution_fingerprint", "execution_id", "fingerprint", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    execution_id: Mapped[str] = mapped_column(
        ForeignKey("executions.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(Text)
    publish_date: Mapped[str] = mapped_column(String(10), index=True)
    source_name: Mapped[str] = mapped_column(String(120))
    source_url: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    summary: Mapped[str] = mapped_column(Text)
    attachment_urls: Mapped[list[dict[str, str | None]]] = mapped_column(JSON, default=list)
    region: Mapped[str | None] = mapped_column(String(80), nullable=True)
    project_number: Mapped[str | None] = mapped_column(String(160), nullable=True)
    purchaser: Mapped[str | None] = mapped_column(String(240), nullable=True)
    fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    amount: Mapped[float | None] = mapped_column(nullable=True)
    evidence: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    execution: Mapped[ExecutionRecord] = relationship(back_populates="items")


class SubscriptionRecord(Base):
    __tablename__ = "subscriptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    original_query: Mapped[str] = mapped_column(Text)
    parsed_intent: Mapped[dict[str, object]] = mapped_column(JSON)
    schedule_type: Mapped[str] = mapped_column(String(16))
    schedule_time: Mapped[str | None] = mapped_column(String(8), nullable=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    weekday: Mapped[int | None]
    timezone: Mapped[str] = mapped_column(String(80), default="Asia/Shanghai")
    status: Mapped[str] = mapped_column(String(16), index=True)
    next_run_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    last_run_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_execution_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    executions: Mapped[list[ExecutionRecord]] = relationship(
        primaryjoin="SubscriptionRecord.id == ExecutionRecord.subscription_id",
        viewonly=True,
    )
    snapshots: Mapped[list[SubscriptionSnapshotRecord]] = relationship(
        back_populates="subscription", cascade="all, delete-orphan"
    )


class SubscriptionSnapshotRecord(Base):
    __tablename__ = "subscription_snapshots"
    __table_args__ = (
        Index("ix_subscription_snapshot_key", "subscription_id", "project_key", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    subscription_id: Mapped[str] = mapped_column(
        ForeignKey("subscriptions.id", ondelete="CASCADE"), index=True
    )
    project_key: Mapped[str] = mapped_column(String(64))
    content_hash: Mapped[str] = mapped_column(String(64))
    item_snapshot: Mapped[dict[str, object]] = mapped_column(JSON)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    last_change_type: Mapped[str] = mapped_column(String(16), default="new")

    subscription: Mapped[SubscriptionRecord] = relationship(back_populates="snapshots")


class DocumentRecord(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    execution_id: Mapped[str] = mapped_column(
        ForeignKey("executions.id", ondelete="CASCADE"), index=True
    )
    filename: Mapped[str] = mapped_column(String(255))
    path: Mapped[str] = mapped_column(Text)
    sha256: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    execution: Mapped[ExecutionRecord] = relationship(back_populates="documents")
