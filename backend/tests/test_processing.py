from datetime import date

from app.crawlers.base import TenderDraft
from app.processing.pipeline import deduplicate_drafts, filter_drafts
from app.schemas.domain import SearchIntent


def _intent() -> SearchIntent:
    return SearchIntent(
        original_query="安徽服务器项目，金额50万元以上，排除维保",
        keywords=["服务器"],
        exclude_keywords=["维保"],
        region="安徽",
        date_range_type="absolute",
        start_date="2026-07-01",
        end_date="2026-07-31",
        min_amount=500_000,
        max_amount=None,
        execution_type="immediate",
        schedule_type="none",
        timezone="Asia/Shanghai",
    )


def test_filter_and_project_level_deduplication() -> None:
    base = TenderDraft(
        title="安徽服务器采购项目招标公告",
        publish_date=date(2026, 7, 10),
        source_name="来源 A",
        source_url="https://a.example.invalid/1",
        content="采购服务器设备",
        summary="服务器采购",
        region="安徽",
        project_number="AH-2026-001",
        purchaser="采购单位甲",
        amount=800_000,
    )
    duplicate = TenderDraft(
        title="安徽服务器采购项目公告",
        publish_date=date(2026, 7, 11),
        source_name="来源 B",
        source_url="https://b.example.invalid/2",
        content="采购服务器设备并提供安装",
        summary="服务器采购与安装",
        region="安徽",
        project_number="AH-2026-001",
        purchaser="采购单位甲",
        amount=800_000,
    )
    excluded = TenderDraft(
        title="安徽服务器维保服务",
        publish_date=date(2026, 7, 12),
        source_name="来源 A",
        source_url="https://a.example.invalid/3",
        content="服务器维保",
        summary="维保服务",
        region="安徽",
        amount=600_000,
    )

    filtered, statistics = filter_drafts([base, duplicate, excluded], _intent())
    result = deduplicate_drafts(filtered)

    assert statistics["discovered_count"] == 3
    assert statistics["filtered_count"] == 2
    assert len(result) == 1
    assert result[0].evidence["sources"] == ["来源 A", "来源 B"]
