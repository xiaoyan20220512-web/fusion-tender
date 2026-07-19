from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from datetime import date, datetime
from pathlib import Path
from typing import Literal
from urllib.parse import urljoin

import httpx
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.crawlers.base import CrawlerAdapter, TenderDraft
from app.schemas.domain import SearchIntent

ENV_PATTERN = re.compile(r"\$\{([A-Z][A-Z0-9_]*)\}")


class JsonSourceConfig(BaseModel):
    """一个公开或已获授权 JSON 检索接口的配置。"""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    enabled: bool = True
    endpoint: str
    method: Literal["GET", "POST"] = "GET"
    params: dict[str, str] = Field(default_factory=dict)
    headers: dict[str, str] = Field(default_factory=dict)
    records_path: str = "data.items"
    fields: dict[str, str]
    date_formats: list[str] = Field(
        default_factory=lambda: ["%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%d %H:%M:%S"]
    )
    page_param: str | None = None
    start_page: int = Field(default=1, ge=0)
    max_pages: int = Field(default=1, ge=1, le=20)
    timeout_seconds: float = Field(default=20, gt=0, le=60)

    @field_validator("endpoint")
    @classmethod
    def validate_endpoint(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("endpoint 必须使用 http:// 或 https://")
        return value

    @field_validator("fields")
    @classmethod
    def validate_fields(cls, value: dict[str, str]) -> dict[str, str]:
        required = {"title", "publish_date", "source_url"}
        missing = sorted(required - value.keys())
        if missing:
            raise ValueError(f"fields 缺少必填映射：{', '.join(missing)}")
        return value


class SourceConfigFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sources: list[JsonSourceConfig] = Field(default_factory=list)


def _expand_environment(value: object) -> object:
    if isinstance(value, str):

        def replace(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in os.environ:
                raise ValueError(f"数据源配置引用了未设置的环境变量：{key}")
            return os.environ[key]

        return ENV_PATTERN.sub(replace, value)
    if isinstance(value, list):
        return [_expand_environment(item) for item in value]
    if isinstance(value, dict):
        return {key: _expand_environment(item) for key, item in value.items()}
    return value


def _lookup(value: object, path: str) -> object | None:
    current = value
    if path in {"", "$"}:
        return current
    for part in path.removeprefix("$.").split("."):
        if isinstance(current, Mapping):
            current = current.get(part)
        elif isinstance(current, list) and part.isdigit():
            index = int(part)
            current = current[index] if index < len(current) else None
        else:
            return None
        if current is None:
            return None
    return current


def _render(template: str, intent: SearchIntent) -> str:
    values = {
        "query": intent.original_query,
        "keywords": " ".join(intent.keywords),
        "region": intent.region or "",
        "start_date": intent.start_date.isoformat(),
        "end_date": intent.end_date.isoformat(),
        "min_amount": "" if intent.min_amount is None else str(intent.min_amount),
        "max_amount": "" if intent.max_amount is None else str(intent.max_amount),
    }
    return template.format_map(values)


def _as_text(value: object | None) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _parse_date(value: object | None, formats: list[str]) -> date | None:
    text = _as_text(value)
    if not text:
        return None
    for date_format in formats:
        try:
            return datetime.strptime(text, date_format).date()
        except ValueError:
            continue
    matched = re.search(r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})", text)
    if matched:
        return date(*(int(part) for part in matched.groups()))
    return None


def _parse_amount(value: object | None) -> float | None:
    if isinstance(value, int | float):
        return float(value)
    text = _as_text(value)
    if not text:
        return None
    matched = re.search(r"([\d,.]+)\s*(亿元|万元|万|元)?", text)
    if not matched:
        return None
    number = float(matched.group(1).replace(",", ""))
    unit = matched.group(2) or "元"
    return number * {"亿元": 100_000_000, "万元": 10_000, "万": 10_000, "元": 1}[unit]


def _parse_attachments(value: object | None, endpoint: str) -> list[dict[str, str | None]]:
    if not isinstance(value, list):
        return []
    attachments: list[dict[str, str | None]] = []
    for item in value:
        if isinstance(item, str):
            attachments.append({"name": None, "url": urljoin(endpoint, item)})
        elif isinstance(item, Mapping) and item.get("url"):
            attachments.append(
                {
                    "name": _as_text(item.get("name")),
                    "url": urljoin(endpoint, str(item["url"])),
                }
            )
    return attachments


class HttpJsonCrawler(CrawlerAdapter):
    def __init__(
        self,
        config: JsonSourceConfig,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.config = config
        self.name = config.name
        self._transport = transport

    def _extract(self, record: object) -> TenderDraft | None:
        fields = self.config.fields
        title = _as_text(_lookup(record, fields["title"]))
        raw_publish_date = _lookup(record, fields["publish_date"])
        publish_date = _parse_date(raw_publish_date, self.config.date_formats)
        source_url = _as_text(_lookup(record, fields["source_url"]))
        if not title or not publish_date or not source_url:
            return None

        def optional(field: str) -> object | None:
            path = fields.get(field)
            return _lookup(record, path) if path else None

        content = _as_text(optional("content")) or title
        summary = _as_text(optional("summary")) or content[:180]
        return TenderDraft(
            title=title,
            publish_date=publish_date,
            source_name=self.name,
            source_url=urljoin(self.config.endpoint, source_url),
            content=content,
            summary=summary,
            attachment_urls=_parse_attachments(optional("attachment_urls"), self.config.endpoint),
            region=_as_text(optional("region")),
            project_number=_as_text(optional("project_number")),
            purchaser=_as_text(optional("purchaser")),
            amount=_parse_amount(optional("amount")),
            evidence={
                "来源": self.name,
                "发布时间原文": _as_text(raw_publish_date) or publish_date.isoformat(),
                "金额原文": _as_text(optional("amount")),
            },
        )

    async def search(self, intent: SearchIntent) -> list[TenderDraft]:
        params = {key: _render(value, intent) for key, value in self.config.params.items()}
        endpoint = _render(self.config.endpoint, intent)
        drafts: list[TenderDraft] = []
        async with httpx.AsyncClient(
            headers=self.config.headers,
            timeout=self.config.timeout_seconds,
            follow_redirects=True,
            transport=self._transport,
        ) as client:
            for page in range(
                self.config.start_page, self.config.start_page + self.config.max_pages
            ):
                request_values = dict(params)
                if self.config.page_param:
                    request_values[self.config.page_param] = str(page)
                if self.config.method == "GET":
                    response = await client.get(endpoint, params=request_values)
                else:
                    response = await client.post(endpoint, json=request_values)
                response.raise_for_status()
                records = _lookup(response.json(), self.config.records_path)
                if not isinstance(records, list):
                    raise ValueError(f"{self.name} 的 records_path 未指向数组")
                if not records:
                    break
                drafts.extend(item for record in records if (item := self._extract(record)))
        return drafts


def load_json_crawlers(path: Path) -> list[CrawlerAdapter]:
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or not isinstance(raw.get("sources", []), list):
            raise ValueError("根节点必须包含 sources 数组")
        raw = dict(raw)
        raw["sources"] = [
            _expand_environment(item)
            if isinstance(item, dict) and item.get("enabled", True)
            else item
            for item in raw.get("sources", [])
        ]
        config_file = SourceConfigFile.model_validate(raw)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError(f"无法加载数据源配置 {path.name}：{exc}") from exc
    return [HttpJsonCrawler(config) for config in config_file.sources if config.enabled]
