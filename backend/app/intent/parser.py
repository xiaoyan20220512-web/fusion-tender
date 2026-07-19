from __future__ import annotations

import calendar
import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.schemas.domain import IntentParseRequest, SearchIntent

REGIONS = [
    "北京",
    "上海",
    "天津",
    "重庆",
    "安徽",
    "福建",
    "甘肃",
    "广东",
    "广西",
    "贵州",
    "海南",
    "河北",
    "河南",
    "黑龙江",
    "湖北",
    "湖南",
    "吉林",
    "江苏",
    "江西",
    "辽宁",
    "内蒙古",
    "宁夏",
    "青海",
    "山东",
    "山西",
    "陕西",
    "四川",
    "西藏",
    "新疆",
    "云南",
    "浙江",
    "香港",
    "澳门",
    "台湾",
]

DOMAIN_KEYWORDS = [
    "服务器",
    "充电桩",
    "医疗器械",
    "软件开发",
    "信息化",
    "网络安全",
    "云平台",
    "数据中心",
    "工程建设",
    "物业服务",
    "办公设备",
    "人工智能",
]

CHINESE_NUMBERS = {
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
}

WEEKDAYS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "日": 7, "天": 7}


def _number(value: str) -> int:
    if value.isdigit():
        return int(value)
    return CHINESE_NUMBERS.get(value, 1)


def _shift_months(value: date, months: int) -> date:
    total = value.year * 12 + value.month - 1 + months
    year, month_index = divmod(total, 12)
    month = month_index + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _parse_reference(request: IntentParseRequest, warnings: list[str]) -> datetime:
    try:
        timezone = ZoneInfo(request.timezone)
    except ZoneInfoNotFoundError:
        timezone = ZoneInfo("Asia/Shanghai")
        warnings.append("时区无效，已使用 Asia/Shanghai。")
    reference = request.reference_time or datetime.now(timezone)
    if reference.tzinfo is None:
        reference = reference.replace(tzinfo=timezone)
    return reference.astimezone(timezone)


def _parse_date_range(query: str, reference: datetime, warnings: list[str]):
    current = reference.date()
    relative = re.search(r"最近\s*([0-9一二两三四五六七八九十]+)\s*个?\s*(天|周|月)", query)
    if relative:
        value = _number(relative.group(1))
        unit_cn = relative.group(2)
        unit = {"天": "day", "周": "week", "月": "month"}[unit_cn]
        if unit == "day":
            start = current - timedelta(days=value)
        elif unit == "week":
            start = current - timedelta(weeks=value)
        else:
            start = _shift_months(current, -value)
        return "relative", start, current, value, unit

    month = re.search(r"(20\d{2})\s*年\s*(1[0-2]|0?[1-9])\s*月", query)
    if month:
        year, month_value = int(month.group(1)), int(month.group(2))
        start = date(year, month_value, 1)
        end = date(year, month_value, calendar.monthrange(year, month_value)[1])
        return "absolute", start, end, None, None

    if "本月" in query:
        start = current.replace(day=1)
        return "absolute", start, current, None, None
    if "本周" in query:
        start = current - timedelta(days=current.weekday())
        return "absolute", start, current, None, None
    if "今天" in query or "今日" in query:
        return "absolute", current, current, None, None

    date_tokens = re.findall(r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})日?", query)
    if len(date_tokens) >= 2:
        start = date(*map(int, date_tokens[0]))
        end = date(*map(int, date_tokens[1]))
        return "absolute", start, end, None, None

    warnings.append("未识别明确查询日期，默认检索最近 30 天。")
    return "relative", current - timedelta(days=30), current, 30, "day"


def _parse_time(query: str) -> str | None:
    match = re.search(r"(?<!\d)([01]?\d|2[0-3])\s*(?::|：|点|时)\s*([0-5]?\d)?", query)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    return f"{hour:02d}:{minute:02d}"


def _parse_schedule(query: str, reference: datetime, warnings: list[str]):
    schedule_time = _parse_time(query)
    weekly = re.search(r"每(?:周|星期)([一二三四五六日天])", query)
    if weekly:
        if schedule_time is None:
            schedule_time = "09:00"
            warnings.append("每周订阅未指定时间，默认使用 09:00。")
        return "weekly", schedule_time, WEEKDAYS[weekly.group(1)], None
    if "每天" in query or "每日" in query:
        if schedule_time is None:
            schedule_time = "09:00"
            warnings.append("每日订阅未指定时间，默认使用 09:00。")
        return "daily", schedule_time, None, None

    once = re.search(
        r"(20\d{2})[-/年](\d{1,2})[-/月](\d{1,2})日?.{0,8}?([01]?\d|2[0-3])(?:[:：点时]([0-5]?\d)?)",
        query,
    )
    if once and any(word in query for word in ("执行", "提醒", "发送", "汇总")):
        values = [int(value or 0) for value in once.groups()]
        scheduled = datetime.combine(
            date(values[0], values[1], values[2]),
            time(values[3], values[4]),
            tzinfo=reference.tzinfo,
        )
        return "once", None, None, scheduled
    return "none", None, None, None


def _parse_amount(query: str) -> tuple[float | None, float | None]:
    multiplier = {"万": 10_000.0, "亿": 100_000_000.0, None: 1.0, "": 1.0}
    range_match = re.search(
        r"(?:金额|预算)?\s*([0-9]+(?:\.[0-9]+)?)\s*(万|亿)?\s*(?:元)?\s*(?:到|至|—|-)\s*([0-9]+(?:\.[0-9]+)?)\s*(万|亿)?",
        query,
    )
    if range_match:
        low = float(range_match.group(1)) * multiplier[range_match.group(2)]
        high_unit = range_match.group(4) or range_match.group(2)
        high = float(range_match.group(3)) * multiplier[high_unit]
        return min(low, high), max(low, high)

    minimum = re.search(
        r"(?:金额|预算)?\s*([0-9]+(?:\.[0-9]+)?)\s*(万|亿)?\s*(?:元)?\s*(以上|起|不少于|不低于)",
        query,
    )
    maximum = re.search(
        r"(?:金额|预算)?\s*([0-9]+(?:\.[0-9]+)?)\s*(万|亿)?\s*(?:元)?\s*(以下|以内|不超过|至多)",
        query,
    )
    min_amount = float(minimum.group(1)) * multiplier[minimum.group(2)] if minimum else None
    max_amount = float(maximum.group(1)) * multiplier[maximum.group(2)] if maximum else None
    return min_amount, max_amount


def _parse_exclusions(query: str) -> list[str]:
    values: list[str] = []
    for match in re.finditer(r"(?:排除|不含|不要|剔除)\s*([^，。；,;]+)", query):
        value = re.split(r"(?:每天|每周|每日|并且|同时)", match.group(1))[0].strip()
        for part in re.split(r"[、/和与]", value):
            clean = part.strip()
            if clean and clean not in values:
                values.append(clean)
    return values[:20]


def _parse_keywords(query: str, region: str | None, exclusions: list[str]) -> list[str]:
    found = [keyword for keyword in DOMAIN_KEYWORDS if keyword in query]
    if found:
        return found

    cleaned = query
    for token in REGIONS + exclusions:
        cleaned = cleaned.replace(token, " ")
    cleaned = re.sub(r"20\d{2}\D{0,2}\d{1,2}\D{0,2}\d{0,2}", " ", cleaned)
    cleaned = re.sub(r"最近|本月|本周|今天|每日|每天|每周|立即|定时|汇总|发送|执行", " ", cleaned)
    cleaned = re.sub(r"招投标|招标信息|采购信息|公告|项目|有哪些|查询|寻找|帮我", " ", cleaned)
    chunks = [item for item in re.findall(r"[\u4e00-\u9fffA-Za-z0-9]{2,20}", cleaned) if item]
    return chunks[:5]


def parse_search_intent(
    request: IntentParseRequest,
) -> tuple[SearchIntent, list[str], list[str], datetime]:
    warnings: list[str] = []
    ambiguous_fields: list[str] = []
    reference = _parse_reference(request, warnings)
    query = request.original_query.strip()
    region = next((item for item in REGIONS if item in query), None)
    exclusions = _parse_exclusions(query)
    keywords = _parse_keywords(query, region, exclusions)
    if not keywords:
        ambiguous_fields.append("keywords")
        warnings.append("未识别明确主题，请补充关键词后再执行。")
    if region is None:
        warnings.append("未识别地区，将按不限地区处理。")

    date_type, start_date, end_date, relative_value, relative_unit = _parse_date_range(
        query, reference, warnings
    )
    schedule_type, schedule_time, weekday, scheduled_at = _parse_schedule(
        query, reference, warnings
    )
    min_amount, max_amount = _parse_amount(query)
    if schedule_type == "none":
        execution_type = "immediate"
    elif any(word in query for word in ("立即并", "立即且", "同时创建", "先查")):
        execution_type = "immediate_and_scheduled"
    else:
        execution_type = "scheduled"

    intent = SearchIntent(
        original_query=query,
        keywords=keywords,
        exclude_keywords=exclusions,
        region=region,
        date_range_type=date_type,
        start_date=start_date,
        end_date=end_date,
        relative_value=relative_value,
        relative_unit=relative_unit,
        min_amount=min_amount,
        max_amount=max_amount,
        execution_type=execution_type,
        schedule_type=schedule_type,
        scheduled_at=scheduled_at,
        schedule_time=schedule_time,
        weekday=weekday,
        timezone=request.timezone,
    )
    return intent, warnings, ambiguous_fields, reference
