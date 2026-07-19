from __future__ import annotations

from datetime import timedelta

from app.crawlers.base import CrawlerAdapter, TenderDraft
from app.schemas.domain import SearchIntent


class DemoCrawler(CrawlerAdapter):
    def __init__(self, name: str, source_key: str) -> None:
        self.name = name
        self.source_key = source_key

    async def search(self, intent: SearchIntent) -> list[TenderDraft]:
        keyword = intent.keywords[0] if intent.keywords else "信息化"
        region = intent.region or "全国"
        end = intent.end_date
        shared = TenderDraft(
            title=f"{region}{keyword}设备采购项目招标公告（本地演示）",
            publish_date=end - timedelta(days=3),
            source_name=self.name,
            source_url=f"https://{self.source_key}.example.invalid/tender/shared-001",
            content=f"本地演示候选数据，采购单位拟采购{keyword}设备并提供安装调试服务。",
            summary=f"{keyword}设备采购、安装调试及验收服务。",
            attachment_urls=[
                {
                    "name": "采购需求（本地演示）.pdf",
                    "url": f"https://{self.source_key}.example.invalid/files/shared-001.pdf",
                }
            ],
            region=region,
            project_number="LOCAL-DEMO-001",
            purchaser="本地演示采购单位甲",
            amount=1_200_000,
            evidence={"title": "列表页标题", "amount": "预算金额120万元"},
        )
        unique = TenderDraft(
            title=f"{region}{keyword}平台扩容与集成服务采购公告（本地演示）",
            publish_date=end - timedelta(days=7 if self.source_key == "source-a" else 9),
            source_name=self.name,
            source_url=f"https://{self.source_key}.example.invalid/tender/{self.source_key}-002",
            content=f"本地演示候选数据，采购内容包括{keyword}扩容、迁移及技术支持。",
            summary=f"{keyword}平台扩容、迁移和技术支持服务。",
            region=region,
            project_number=f"LOCAL-{self.source_key.upper()}-002",
            purchaser=f"本地演示采购单位{self.source_key[-1].upper()}",
            amount=680_000 if self.source_key == "source-a" else 2_600_000,
            evidence={"title": "详情页标题", "purchaser": "采购人字段"},
        )
        return [shared, unique]
