from __future__ import annotations

import hashlib
import re
from dataclasses import replace
from difflib import SequenceMatcher

from app.crawlers.base import TenderDraft
from app.schemas.domain import SearchIntent


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]", "", value.lower())


def project_fingerprint(item: TenderDraft) -> str:
    project_number = normalize_text(item.project_number)
    if project_number:
        source = f"project-number:{project_number}"
    else:
        source = "|".join(
            [
                normalize_text(item.title),
                normalize_text(item.purchaser),
                normalize_text(item.region),
                item.publish_date.isoformat(),
            ]
        )
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def content_hash(item: TenderDraft) -> str:
    source = "|".join(
        [
            normalize_text(item.title),
            normalize_text(item.content),
            str(item.amount or ""),
            item.publish_date.isoformat(),
            ",".join(sorted(link.get("url") or "" for link in item.attachment_urls)),
        ]
    )
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def filter_drafts(
    items: list[TenderDraft], intent: SearchIntent
) -> tuple[list[TenderDraft], dict[str, int]]:
    date_items = [
        item for item in items if intent.start_date <= item.publish_date <= intent.end_date
    ]
    region_items = [
        item
        for item in date_items
        if not intent.region
        or intent.region in (item.region or "")
        or intent.region in item.content
    ]
    topic_items = [
        item
        for item in region_items
        if not intent.keywords
        or any(
            keyword.lower() in f"{item.title} {item.content}".lower() for keyword in intent.keywords
        )
    ]
    excluded_items = [
        item
        for item in topic_items
        if not any(
            keyword.lower() in f"{item.title} {item.content}".lower()
            for keyword in intent.exclude_keywords
        )
    ]
    amount_items = [
        item
        for item in excluded_items
        if (
            intent.min_amount is None
            or (item.amount is not None and item.amount >= intent.min_amount)
        )
        and (
            intent.max_amount is None
            or (item.amount is not None and item.amount <= intent.max_amount)
        )
    ]
    statistics = {
        "discovered_count": len(items),
        "date_filtered_count": len(date_items),
        "region_filtered_count": len(region_items),
        "topic_filtered_count": len(topic_items),
        "filtered_count": len(amount_items),
        "deduplicated_count": 0,
        "final_count": 0,
    }
    return amount_items, statistics


def _is_same_project(left: TenderDraft, right: TenderDraft) -> bool:
    left_number = normalize_text(left.project_number)
    right_number = normalize_text(right.project_number)
    if left_number and right_number:
        return left_number == right_number
    title_score = SequenceMatcher(
        None, normalize_text(left.title), normalize_text(right.title)
    ).ratio()
    purchaser_score = SequenceMatcher(
        None, normalize_text(left.purchaser), normalize_text(right.purchaser)
    ).ratio()
    return title_score >= 0.88 and purchaser_score >= 0.75


def _merge(left: TenderDraft, right: TenderDraft) -> TenderDraft:
    preferred, secondary = (
        (left, right) if len(left.content) >= len(right.content) else (right, left)
    )
    attachments = list(preferred.attachment_urls)
    existing = {item.get("url") for item in attachments}
    attachments.extend(
        item for item in secondary.attachment_urls if item.get("url") not in existing
    )
    sources = []
    for value in (left.source_name, right.source_name):
        if value not in sources:
            sources.append(value)
    evidence = dict(preferred.evidence)
    evidence["sources"] = sources
    evidence["source_urls"] = [left.source_url, right.source_url]
    return replace(preferred, attachment_urls=attachments, evidence=evidence)


def deduplicate_drafts(items: list[TenderDraft]) -> list[TenderDraft]:
    deduplicated: list[TenderDraft] = []
    for item in items:
        for index, existing in enumerate(deduplicated):
            if _is_same_project(item, existing):
                deduplicated[index] = _merge(existing, item)
                break
        else:
            deduplicated.append(item)
    return deduplicated
