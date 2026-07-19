from __future__ import annotations

from app.core.config import settings
from app.crawlers.base import CrawlerAdapter
from app.crawlers.demo import DemoCrawler
from app.crawlers.http_json import load_json_crawlers


def get_crawler_registry() -> list[CrawlerAdapter]:
    adapters: list[CrawlerAdapter] = load_json_crawlers(settings.source_config_path)
    if settings.enable_demo_sources:
        adapters.extend(
            [
                DemoCrawler("本地演示来源 A", "source-a"),
                DemoCrawler("本地演示来源 B", "source-b"),
            ]
        )
    return adapters
