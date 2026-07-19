from __future__ import annotations

import hashlib
import re
from pathlib import Path
from uuid import uuid4

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models import DocumentRecord, ExecutionRecord, TenderItemRecord


def _safe_filename(value: str) -> str:
    clean = re.sub(r"[<>:\"/\\|?*\x00-\x1f]", "_", value).strip(" ._")
    return (clean[:80] or "TenderFusion查询报告") + ".docx"


def _write_report(path: Path, execution: ExecutionRecord, items: list[TenderItemRecord]) -> None:
    document = Document()
    normal = document.styles["Normal"]
    normal.font.name = "宋体"
    normal.font.size = Pt(10.5)

    title = document.add_heading("TenderFusion 招投标信息查询报告", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_paragraph(f"原始需求：{execution.original_query}")
    intent = execution.intent_snapshot
    document.add_paragraph(
        "查询条件："
        f"关键词={', '.join(intent.get('keywords', [])) or '不限'}；"
        f"地区={intent.get('region') or '不限'}；"
        f"日期={intent.get('start_date')} 至 {intent.get('end_date')}"
    )
    document.add_paragraph(f"执行编号：{execution.id}    最终项目数：{len(items)}")
    document.add_heading("执行统计", level=1)
    statistics = execution.statistics
    table = document.add_table(rows=2, cols=5)
    headers = ["原始发现", "日期过滤后", "主题过滤后", "去重后", "最终输出"]
    keys = [
        "discovered_count",
        "date_filtered_count",
        "topic_filtered_count",
        "deduplicated_count",
        "final_count",
    ]
    for index, header in enumerate(headers):
        table.cell(0, index).text = header
        table.cell(1, index).text = str(statistics.get(keys[index], 0))

    document.add_heading("项目清单", level=1)
    for index, item in enumerate(items, start=1):
        document.add_heading(f"{index}. {item.title}", level=2)
        details = [
            f"发布日期：{item.publish_date}",
            f"地区：{item.region or '未提取'}",
            f"采购单位：{item.purchaser or '未提取'}",
            f"项目编号：{item.project_number or '未提取'}",
            f"金额：{f'{item.amount:,.2f} 元' if item.amount is not None else '未提取'}",
            f"来源：{item.source_name}",
            f"原文：{item.source_url}",
        ]
        for value in details:
            document.add_paragraph(value, style="List Bullet")
        document.add_paragraph(f"摘要：{item.summary}")
        if item.evidence:
            document.add_paragraph(f"字段证据：{item.evidence}")
        if item.attachment_urls:
            document.add_paragraph("附件：")
            for attachment in item.attachment_urls:
                document.add_paragraph(
                    f"{attachment.get('name') or '未命名附件'}：{attachment.get('url')}",
                    style="List Bullet",
                )
    document.save(path)


async def generate_execution_document(
    session: AsyncSession,
    execution: ExecutionRecord,
    items: list[TenderItemRecord],
) -> DocumentRecord:
    settings.generated_dir.mkdir(parents=True, exist_ok=True)
    filename = _safe_filename(execution.original_query)
    document_id = str(uuid4())
    path = settings.generated_dir / f"{document_id}_{filename}"
    _write_report(path, execution, items)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    record = DocumentRecord(
        id=document_id,
        execution_id=execution.id,
        filename=filename,
        path=str(path),
        sha256=digest,
    )
    session.add(record)
    await session.flush()
    return record
