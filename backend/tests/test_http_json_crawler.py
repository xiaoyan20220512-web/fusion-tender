from datetime import date

import httpx
import pytest

from app.crawlers.http_json import HttpJsonCrawler, JsonSourceConfig
from app.schemas.domain import SearchIntent


@pytest.mark.anyio
async def test_http_json_crawler_maps_fields_and_paginates() -> None:
    requested_pages: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["keyword"] == "服务器"
        page = request.url.params["page"]
        requested_pages.append(page)
        if page == "2":
            return httpx.Response(200, json={"data": {"items": []}})
        return httpx.Response(
            200,
            json={
                "data": {
                    "items": [
                        {
                            "title": "服务器设备采购公告",
                            "published": "2026年07月18日",
                            "url": "/detail/001",
                            "body": "安徽省服务器设备采购，预算120万元。",
                            "region": "安徽",
                            "number": "AH-001",
                            "buyer": "示例采购单位",
                            "budget": "120万元",
                            "files": [{"name": "需求.pdf", "url": "/files/001.pdf"}],
                        }
                    ]
                }
            },
        )

    crawler = HttpJsonCrawler(
        JsonSourceConfig(
            name="测试公开来源",
            endpoint="https://source.test/search",
            params={"keyword": "{keywords}"},
            records_path="data.items",
            fields={
                "title": "title",
                "publish_date": "published",
                "source_url": "url",
                "content": "body",
                "region": "region",
                "project_number": "number",
                "purchaser": "buyer",
                "amount": "budget",
                "attachment_urls": "files",
            },
            page_param="page",
            max_pages=3,
        ),
        transport=httpx.MockTransport(handler),
    )
    intent = SearchIntent(
        original_query="最近一个月安徽省服务器招标信息",
        keywords=["服务器"],
        region="安徽",
        date_range_type="absolute",
        start_date=date(2026, 6, 19),
        end_date=date(2026, 7, 19),
        execution_type="immediate",
        schedule_type="none",
    )

    items = await crawler.search(intent)

    assert requested_pages == ["1", "2"]
    assert len(items) == 1
    assert items[0].project_number == "AH-001"
    assert items[0].amount == 1_200_000
    assert items[0].source_url == "https://source.test/detail/001"
    assert items[0].attachment_urls[0]["url"] == "https://source.test/files/001.pdf"
