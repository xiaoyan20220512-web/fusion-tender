from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date

from app.schemas.domain import SearchIntent


@dataclass(slots=True)
class TenderDraft:
    title: str
    publish_date: date
    source_name: str
    source_url: str
    content: str
    summary: str
    attachment_urls: list[dict[str, str | None]] = field(default_factory=list)
    region: str | None = None
    project_number: str | None = None
    purchaser: str | None = None
    amount: float | None = None
    evidence: dict[str, object] = field(default_factory=dict)


class CrawlerAdapter(ABC):
    name: str

    @abstractmethod
    async def search(self, intent: SearchIntent) -> list[TenderDraft]:
        """获取并解析符合查询主题的候选公告。"""
