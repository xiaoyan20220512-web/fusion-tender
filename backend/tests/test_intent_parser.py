from datetime import datetime
from zoneinfo import ZoneInfo

from app.intent.parser import parse_search_intent
from app.schemas.domain import IntentParseRequest


def test_parse_complex_chinese_intent() -> None:
    request = IntentParseRequest(
        original_query="最近3个月上海充电桩招标，金额50万元以上，排除维保，每周一9:30汇总",
        reference_time=datetime(2026, 7, 19, 12, 0, tzinfo=ZoneInfo("Asia/Shanghai")),
        timezone="Asia/Shanghai",
    )

    intent, warnings, ambiguous_fields, _ = parse_search_intent(request)

    assert intent.keywords == ["充电桩"]
    assert intent.exclude_keywords == ["维保"]
    assert intent.region == "上海"
    assert intent.start_date.isoformat() == "2026-04-19"
    assert intent.end_date.isoformat() == "2026-07-19"
    assert intent.min_amount == 500_000
    assert intent.max_amount is None
    assert intent.schedule_type == "weekly"
    assert intent.weekday == 1
    assert intent.schedule_time == "09:30"
    assert ambiguous_fields == []
    assert not any("未识别明确主题" in warning for warning in warnings)
