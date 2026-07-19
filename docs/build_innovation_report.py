from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "docs" / "assets"
OUTPUT = ROOT / "docs" / "标讯智汇TenderFusion_作品创新性分析报告.docx"

BLUE = "2F6BFF"
NAVY = "10264F"
LIGHT_BLUE = "EAF1FF"
LIGHT_GRAY = "F3F6FA"
MID_GRAY = "D8E0EB"
TEXT = "1E293B"
MUTED = "64748B"
GREEN = "1F9D72"
ORANGE = "E59B32"
WHITE = "FFFFFF"


def font_path(bold: bool = False) -> str:
    candidates = [
        # Pillow 9.x on Windows can crash while rasterizing some TTC collections;
        # prefer the standalone TTF for generated diagrams.
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError("No Chinese font found")


def pil_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(font_path(bold), size)


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color: str, width: int = 7) -> None:
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        pts = [(x2, y2), (x2 - direction * 22, y2 - 14), (x2 - direction * 22, y2 + 14)]
    else:
        direction = 1 if y2 > y1 else -1
        pts = [(x2, y2), (x2 - 14, y2 - direction * 22), (x2 + 14, y2 - direction * 22)]
    draw.polygon(pts, fill=color)


def rounded_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    detail: str,
    fill: str,
    title_color: str = NAVY,
    detail_color: str = MUTED,
    radius: int = 24,
) -> None:
    if not title_color.startswith("#"):
        title_color = "#" + title_color
    if not detail_color.startswith("#"):
        detail_color = "#" + detail_color
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline="#D7E2F3", width=2)
    x1, y1, x2, y2 = box
    draw.text(((x1 + x2) / 2, y1 + 24), title, font=pil_font(30, True), fill=title_color, anchor="ma")
    lines = detail.split("\n")
    for idx, line in enumerate(lines):
        draw.text(((x1 + x2) / 2, y1 + 74 + idx * 34), line, font=pil_font(22), fill=detail_color, anchor="ma")


def build_diagrams() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)

    canvas = Image.new("RGB", (1800, 1120), "#F7F9FD")
    draw = ImageDraw.Draw(canvas)
    draw.text((90, 55), "TenderFusion 总体技术架构", font=pil_font(48, True), fill="#10264F")
    draw.text((90, 120), "从交互入口到数据交付的分层、可替换架构", font=pil_font(25), fill="#64748B")
    layers = [
        ("交互层", "Vue 3 工作台｜自然语言查询｜条件确认｜结果与订阅管理", "#E9F0FF"),
        ("接口与编排层", "FastAPI｜任务服务｜订阅服务｜统一响应与 Request ID", "#EDF7FF"),
        ("智能处理层", "意图解析｜语义扩展｜结构化抽取｜过滤｜项目级归并", "#F1EEFF"),
        ("数据接入层", "插件化来源适配器｜授权登录状态｜动态页面与附件解析", "#ECFAF4"),
        ("数据与交付层", "数据库｜订阅快照｜任务日志｜Word 报告｜评测数据集", "#FFF5E8"),
    ]
    y = 205
    for idx, (name, detail, fill) in enumerate(layers):
        draw.rounded_rectangle((90, y, 1710, y + 140), radius=28, fill=fill, outline="#D7E2F3", width=2)
        draw.rounded_rectangle((115, y + 26, 350, y + 114), radius=20, fill="#FFFFFF")
        draw.text((232, y + 70), name, font=pil_font(30, True), fill="#2F6BFF", anchor="mm")
        draw.text((410, y + 70), detail, font=pil_font(27), fill="#26364D", anchor="lm")
        if idx < len(layers) - 1:
            draw_arrow(draw, (900, y + 142), (900, y + 178), "#92A8C8", 6)
        y += 180
    canvas.save(ASSET_DIR / "report-architecture.png", quality=95)

    canvas = Image.new("RGB", (1800, 650), "#F7F9FD")
    draw = ImageDraw.Draw(canvas)
    draw.text((90, 45), "可控自然语言检索规划", font=pil_font(46, True), fill="#10264F")
    draw.text((90, 105), "规则保证确定性，大模型补充语义，结构化校验与人工确认共同控制风险", font=pil_font(24), fill="#64748B")
    steps = [
        ("自然语言需求", "主题、地区、金额\n时间、排除条件、频率", "#EAF1FF"),
        ("规则预解析", "日期与频率识别\n词典和否定规则", "#EDF7FF"),
        ("语义补全", "行业同义词扩展\n歧义字段与置信度", "#F1EEFF"),
        ("结构化校验", "Pydantic 契约\n范围与逻辑约束", "#ECFAF4"),
        ("用户确认", "可编辑、可回退\n确认后才执行", "#FFF5E8"),
    ]
    x = 70
    for idx, (title, detail, fill) in enumerate(steps):
        rounded_card(draw, (x, 220, x + 290, 500), title, detail, fill)
        if idx < len(steps) - 1:
            draw_arrow(draw, (x + 300, 360), (x + 350, 360), "#7E96BB", 6)
        x += 355
    draw.rounded_rectangle((70, 545, 1730, 610), radius=18, fill="#10264F")
    draw.text((900, 578), "输出：可解释、可修改、可持续执行的 SearchIntent，而非不可追溯的直接答案", font=pil_font(25, True), fill="#FFFFFF", anchor="mm")
    canvas.save(ASSET_DIR / "report-intent-flow.png", quality=95)

    canvas = Image.new("RGB", (1800, 820), "#F7F9FD")
    draw = ImageDraw.Draw(canvas)
    draw.text((90, 50), "项目级归并与订阅级增量识别", font=pil_font(46, True), fill="#10264F")
    draw.text((90, 112), "从“网页去重”升级为“招标项目实体识别”，再以历史快照判断真正新增和重要变更", font=pil_font(24), fill="#64748B")
    left = [
        ("来源 A 公告", "项目编号 / 标题 / 采购单位"),
        ("来源 B 公告", "正文 / 金额 / 发布时间"),
        ("来源 C 公告", "附件 / 变更内容 / 原文"),
    ]
    y = 205
    for title, detail in left:
        rounded_card(draw, (80, y, 520, y + 145), title, detail, "#FFFFFF")
        draw_arrow(draw, (525, y + 72), (655, 395), "#8AA0C2", 5)
        y += 175
    rounded_card(draw, (660, 285, 1130, 520), "项目实体归并", "标准化 + 候选召回\n加权指纹 + 相似度\n保留全部来源与证据", "#EAF1FF", title_color="#2F6BFF")
    draw_arrow(draw, (1135, 402), (1260, 402), "#8AA0C2", 6)
    rounded_card(draw, (1265, 250, 1715, 555), "订阅快照比较", "新增：首次出现\n变更：关键字段改变\n未变：不重复推送\n消失：保留历史记录", "#ECFAF4", title_color="#1F9D72")
    draw.rounded_rectangle((660, 610, 1715, 735), radius=25, fill="#10264F")
    draw.text((1188, 646), "最终交付", font=pil_font(28, True), fill="#FFFFFF", anchor="ma")
    draw.text((1188, 692), "项目级结果 + 字段级证据 + 变化原因 + 可下载报告", font=pil_font(24), fill="#DCE8FF", anchor="ma")
    draw_arrow(draw, (1490, 558), (1490, 605), "#5AA98E", 6)
    canvas.save(ASSET_DIR / "report-dedup-loop.png", quality=95)


def set_cell_shading(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), color)


def set_cell_border(cell, **kwargs) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge not in kwargs:
            continue
        edge_data = kwargs[edge]
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        for key in ("val", "sz", "space", "color"):
            if key in edge_data:
                element.set(qn("w:" + key), str(edge_data[key]))


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_cell_text(cell, text: str, *, bold: bool = False, color: str = TEXT, size: float = 9.5, align=WD_ALIGN_PARAGRAPH.LEFT) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = align
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.2
    run = paragraph.add_run(str(text))
    set_run_font(run, "微软雅黑", size, bold=bold, color=color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_run_font(run, name: str = "宋体", size: float = 10.5, *, bold: bool | None = None, color: str = TEXT, italic: bool = False) -> None:
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def add_field(paragraph, instruction: str, placeholder: str = "") -> None:
    run = paragraph.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = placeholder
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char, instr_text, separate, text, end])


def configure_styles(doc: Document) -> None:
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(TEXT)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Pt(21)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.space_after = Pt(5)

    for style_name, size, color in [("Title", 28, NAVY), ("Subtitle", 13, MUTED)]:
        style = styles[style_name]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)

    heading_specs = [
        ("Heading 1", 17, NAVY, Pt(18), Pt(10), True),
        ("Heading 2", 14, NAVY, Pt(14), Pt(7), False),
        ("Heading 3", 12, BLUE, Pt(10), Pt(5), False),
    ]
    for style_name, size, color, before, after, page_break in heading_specs:
        style = styles[style_name]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.first_line_indent = Pt(0)
        style.paragraph_format.space_before = before
        style.paragraph_format.space_after = after
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.page_break_before = page_break

    caption = styles["Caption"]
    caption.font.name = "宋体"
    caption._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    caption.font.size = Pt(9)
    caption.font.color.rgb = RGBColor.from_string(MUTED)
    caption.paragraph_format.first_line_indent = Pt(0)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_after = Pt(8)


def setup_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.75)
    section.different_first_page_header_footer = True

    header = section.header
    header_p = header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header_p.paragraph_format.space_after = Pt(0)
    left = header_p.add_run("TenderFusion  标讯智汇")
    set_run_font(left, "微软雅黑", 8.5, bold=True, color=BLUE)
    right = header_p.add_run("     作品创新性分析报告")
    set_run_font(right, "微软雅黑", 8.5, color=MUTED)
    p_pr = header_p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), BLUE)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)

    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_p.paragraph_format.space_after = Pt(0)
    run = footer_p.add_run("第 ")
    set_run_font(run, "微软雅黑", 8.5, color=MUTED)
    add_field(footer_p, "PAGE", "1")
    run = footer_p.add_run(" 页 / 共 ")
    set_run_font(run, "微软雅黑", 8.5, color=MUTED)
    add_field(footer_p, "NUMPAGES", "1")
    run = footer_p.add_run(" 页")
    set_run_font(run, "微软雅黑", 8.5, color=MUTED)

    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def add_cover(doc: Document) -> None:
    table = doc.add_table(rows=2, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [Cm(8.2), Cm(6.4)]
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = widths[idx]
            set_cell_border(
                cell,
                bottom={"val": "single", "sz": "10", "color": BLUE},
            )
    set_cell_text(table.cell(0, 0), "大学生软件创新项目", bold=True, color=NAVY, size=11)
    set_cell_text(table.cell(0, 1), "作品文档", bold=True, color=BLUE, size=11, align=WD_ALIGN_PARAGRAPH.RIGHT)
    set_cell_text(table.cell(1, 0), "项目名称：标讯智汇 TenderFusion", color=MUTED, size=8.5)
    set_cell_text(table.cell(1, 1), "文档编号：TF-IR-001", color=MUTED, size=8.5, align=WD_ALIGN_PARAGRAPH.RIGHT)

    doc.add_paragraph().paragraph_format.space_after = Pt(40)
    logo_p = doc.add_paragraph()
    logo_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo_p.paragraph_format.space_after = Pt(12)
    logo_run = logo_p.add_run("TF")
    set_run_font(logo_run, "微软雅黑", 28, bold=True, color=BLUE)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run("标讯智汇 TenderFusion")
    set_run_font(run, "微软雅黑", 27, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(26)
    run = p.add_run("Intelligent Tender Information Aggregation Platform")
    set_run_font(run, "Arial", 13, color=MUTED, italic=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run("作品创新性分析报告")
    set_run_font(run, "微软雅黑", 22, bold=True, color=BLUE)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(80)
    run = p.add_run("Version: 1.0.0")
    set_run_font(run, "Arial", 10.5, color=MUTED)

    for text, bold in [("Written by  TenderFusion 项目组", True), ("2026-07-19", False), ("All Rights Reserved", False)]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(7)
        run = p.add_run(text)
        set_run_font(run, "微软雅黑" if "项目组" in text else "Arial", 10.5, bold=bold, color=NAVY if bold else MUTED)
    doc.add_page_break()


def add_toc(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    run = p.add_run("目  录")
    set_run_font(run, "微软雅黑", 20, bold=True, color=NAVY)
    toc = doc.add_paragraph()
    toc.paragraph_format.first_line_indent = Pt(0)
    toc.paragraph_format.line_spacing = 1.5
    add_field(toc, 'TOC \\o "1-3" \\h \\z \\u', "打开文档后目录将自动更新；如未更新，请在目录上右键选择“更新域”。")
    for run in toc.runs:
        set_run_font(run, "宋体", 10.5, color=MUTED)
    doc.add_page_break()


def add_revision_history(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run("文档修订历史")
    set_run_font(run, "微软雅黑", 17, bold=True, color=NAVY)
    add_table(
        doc,
        ["序号", "修订原因", "版本号", "作者", "修订日期", "备注"],
        [
            ["1", "创建", "1.0.0", "TenderFusion 项目组", "2026-07-19", "形成创新性分析报告初稿"],
        ],
        widths=[1.1, 2.0, 1.5, 3.2, 2.1, 4.3],
    )
    add_callout(
        doc,
        "报告说明",
        "本报告以当前仓库中的 Vue 3 前端原型、FastAPI 后端基础工程及既定技术路线为依据。文中“已实现”指当前代码可运行能力，“目标实现”指后续阶段设计目标，二者在表述中严格区分。",
    )
    doc.add_page_break()


def add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_heading(text, level=level)
    paragraph.paragraph_format.keep_with_next = True


def add_body(doc: Document, text: str, *, no_indent: bool = False, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    if no_indent:
        p.paragraph_format.first_line_indent = Pt(0)
    if bold_prefix and text.startswith(bold_prefix):
        run = p.add_run(bold_prefix)
        set_run_font(run, "宋体", 10.5, bold=True, color=TEXT)
        run = p.add_run(text[len(bold_prefix) :])
        set_run_font(run, "宋体", 10.5, color=TEXT)
    else:
        run = p.add_run(text)
        set_run_font(run, "宋体", 10.5, color=TEXT)


def add_bullets(doc: Document, items: Iterable[str]) -> None:
    for text in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(22)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.35
        for run in p.runs:
            set_run_font(run, "宋体", 10.5, color=TEXT)
        if not p.runs:
            run = p.add_run(text)
            set_run_font(run, "宋体", 10.5, color=TEXT)


def add_numbered(doc: Document, items: Iterable[str]) -> None:
    for text in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(22)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.35
        run = p.add_run(text)
        set_run_font(run, "宋体", 10.5, color=TEXT)


def add_callout(doc: Document, title: str, text: str, color: str = LIGHT_BLUE) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    cell = table.cell(0, 0)
    set_cell_shading(cell, color)
    set_cell_border(cell, left={"val": "single", "sz": "24", "color": BLUE})
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(title)
    set_run_font(run, "微软雅黑", 10.5, bold=True, color=BLUE)
    p = cell.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.35
    run = p.add_run(text)
    set_run_font(run, "宋体", 9.5, color=TEXT)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], *, widths: list[float] | None = None, caption: str | None = None) -> None:
    if caption:
        p = doc.add_paragraph()
        p.style = doc.styles["Caption"]
        p.add_run(caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = widths is None
    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    for idx, header in enumerate(headers):
        if widths:
            table.columns[idx].width = Cm(widths[idx])
        set_cell_shading(header_row.cells[idx], NAVY)
        set_cell_text(header_row.cells[idx], header, bold=True, color=WHITE, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row_idx, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for col_idx, value in enumerate(row_data):
            if widths:
                row.cells[col_idx].width = Cm(widths[col_idx])
            if row_idx % 2 == 1:
                set_cell_shading(row.cells[col_idx], LIGHT_GRAY)
            align = WD_ALIGN_PARAGRAPH.CENTER if col_idx == 0 and len(headers) > 2 else WD_ALIGN_PARAGRAPH.LEFT
            set_cell_text(row.cells[col_idx], str(value), size=8.8, align=align)
            set_cell_border(
                row.cells[col_idx],
                top={"val": "single", "sz": "3", "color": MID_GRAY},
                bottom={"val": "single", "sz": "3", "color": MID_GRAY},
                left={"val": "single", "sz": "3", "color": MID_GRAY},
                right={"val": "single", "sz": "3", "color": MID_GRAY},
            )
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(doc: Document, path: Path, caption: str, *, width_cm: float = 14.4) -> None:
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph(style="Caption")
    cap.add_run(caption)


def write_report(doc: Document) -> None:
    add_cover(doc)
    add_toc(doc)
    add_revision_history(doc)

    add_heading(doc, "1 痛点分析", 1)
    add_heading(doc, "1.1 痛点概述", 2)
    add_body(
        doc,
        "招投标信息广泛分布在政府采购网、公共资源交易平台、招标代理机构网站、企业采购门户及部分需要授权登录的业务系统中。不同来源在字段命名、页面结构、更新时间和附件组织方式上差异明显，企业市场、销售及投标人员通常需要在多个网站重复检索、复制和整理，才能形成可用于决策的项目清单。",
    )
    add_body(
        doc,
        "现有检索方式多以关键词为中心，难以准确表达“某地区、某时间范围、金额达到一定条件、排除某类项目并按固定周期持续监测”等组合需求。同一项目还可能以采购意向、招标公告、更正公告、中标公告等不同页面出现，或被多个平台转载。如果仅按网页标题和链接去重，容易出现重复统计、信息割裂以及关键变化被遗漏的问题。",
    )
    add_body(
        doc,
        "对于需要持续跟踪商机的企业，真正有价值的并非每天重新获得一批相似链接，而是识别本次新增的项目、已有项目的重要变更以及能够回溯到原文的证据。人工流程往往还包括附件下载、金额核对、项目归并和 Word 汇总，耗时长且结果依赖个人经验，难以形成稳定、可复制的组织能力。",
    )
    add_table(
        doc,
        ["业务痛点", "典型表现", "直接影响", "TenderFusion 对应思路"],
        [
            ["来源分散", "需要在多个网站重复输入条件", "覆盖率不稳定、容易漏检", "多源适配与智能路由"],
            ["查询表达能力弱", "复杂条件被拆成多次关键词检索", "结果噪声大、筛选成本高", "自然语言意图解析与确认"],
            ["项目重复与割裂", "同一项目跨站转载、多阶段发布", "重复统计、上下文缺失", "项目级实体归并"],
            ["增量识别困难", "无法判断新增、变更和重复内容", "反复推送、错过重要变化", "订阅级历史快照"],
            ["交付链路较长", "人工复制、核对、整理报告", "小时级处理且质量不一致", "证据化抽取与 Word 生成"],
        ],
        widths=[2.3, 4.0, 3.4, 4.5],
        caption="表1  招投标信息处理的主要痛点",
    )

    add_heading(doc, "1.2 现有解决方案与不足", 2)
    add_body(
        doc,
        "传统搜索引擎适合发现公开网页，但缺少招投标领域字段、任务状态和订阅历史；垂直标讯平台通常具有较大的数据池，但用户仍需围绕关键词筛选，跨来源归并和字段证据透明度有限；定制爬虫或 RPA 可以自动访问固定页面，却容易把规则固化在脚本中，新增网站和页面改版时维护成本较高；通用大模型能够理解自然语言，却可能因缺乏实时数据、来源证据和稳定执行机制而产生不可验证答案。",
    )
    add_body(
        doc,
        "因此，本项目不把创新点简单定义为“增加一个爬虫”或“接入一个大模型”，而是围绕最终交付质量重构完整流程：先把需求转化为可确认的结构化计划，再以插件化方式执行多源采集，对结果进行项目级归并和证据化抽取，最后通过订阅快照持续识别变化并生成可归档报告。",
    )

    add_heading(doc, "2 项目创新点", 1)
    add_heading(doc, "2.1 技术性创新点", 2)
    add_heading(doc, "2.1.1 作品原理与总体架构", 3)
    add_body(
        doc,
        "TenderFusion 采用前后端分离与分层模块化架构。交互层使用 Vue 3、TypeScript、Pinia 和 Element Plus，负责自然语言输入、条件确认、执行进度、结果及订阅管理；FastAPI 提供版本化 REST API，并通过统一响应、Request ID 和异常处理建立稳定接口边界；智能处理层承担意图解析、语义扩展、结构化抽取、筛选及项目归并；数据接入层通过来源适配器处理静态页面、动态页面、授权登录状态和附件；数据与交付层保存任务、项目、订阅快照、证据和生成文档。",
    )
    add_figure(doc, ASSET_DIR / "report-architecture.png", "图1  TenderFusion 总体技术架构")
    add_callout(
        doc,
        "架构创新的核心",
        "页面、业务编排、智能算法和具体网站采集相互解耦。新增数据源时只增加适配器，替换意图模型时不影响任务与订阅协议，单个来源故障也不会阻断其他来源的结果交付。",
    )

    add_heading(doc, "2.1.2 规则、大模型与人工确认协同的意图解析", 3)
    add_body(
        doc,
        "系统把用户自然语言解析为 SearchIntent，字段包括主题、地区、公告时间范围、金额条件、排除条件、执行模式、频率、时区及原始相对时间表达。日期、星期、金额区间和频率等确定性较强的内容优先由规则解析；行业语义、同义词和隐含限制由可替换的模型服务补充；随后使用 Pydantic 完成类型、范围和逻辑约束校验，并输出歧义字段、警告和置信度。",
    )
    add_body(
        doc,
        "系统不会让模型解析结果直接触发抓取，而是生成可编辑条件供用户确认。对于“最近三个月”一类相对时间，订阅中保留原始规则，每次执行时按 Asia/Shanghai 重新计算，避免把首次解析得到的绝对日期长期固化。该机制兼顾自然语言交互效率与企业任务所需的确定性。",
    )
    add_figure(doc, ASSET_DIR / "report-intent-flow.png", "图2  可控自然语言检索规划流程")

    add_heading(doc, "2.1.3 行业语义扩展与数据源智能路由", 3)
    add_body(
        doc,
        "系统根据行业词库、用户原始表达和已确认条件生成查询计划。例如“服务器”可关联计算节点、机架式服务器、算力设备等扩展词，同时保留用户设定的排除词和金额限制。查询计划不要求所有来源使用完全相同的关键词，而是依据各网站支持的查询字段、覆盖地区、更新时间和登录状态选择适合的参数组合。",
    )
    add_body(
        doc,
        "与把同一关键词机械发送到所有网站相比，语义扩展提高候选召回能力，数据源路由减少无效访问，并为后续分析提供“本次为何选择该来源和该条件”的可解释记录。系统还可根据历史命中率和失败率调整来源优先级，但所有自动调整均受到访问频率和合规策略约束。",
    )

    add_heading(doc, "2.1.4 插件化数据源适配与故障隔离", 3)
    add_body(
        doc,
        "每个网站通过独立适配器实现统一接口，包括来源能力声明、列表发现、详情读取、附件解析和授权状态检查。静态页面优先使用普通 HTTP 请求，动态渲染或经授权登录的页面使用浏览器自动化；登录凭据、Cookie 和浏览器状态仅保存在受控本地目录，不写入代码库。",
    )
    add_bullets(
        doc,
        [
            "适配器级超时、限速、重试和熔断，防止一个来源拖慢整个任务。",
            "来源结果分别记录成功、部分成功、失败及失败原因，允许仅重试失败来源。",
            "页面选择器和解析规则限制在单一来源内部，网站改版不会扩散到其他模块。",
            "保留原始 URL、采集时间和响应摘要，为问题定位与合规审计提供依据。",
        ],
    )

    add_heading(doc, "2.1.5 保留原文证据的结构化抽取与多源校验", 3)
    add_body(
        doc,
        "系统不仅输出项目名称、采购单位、地区、金额、发布时间、截止时间和附件等结构化字段，还为关键字段保存来源地址、原文片段、抽取方式及置信度。金额、时间和项目编号等高价值字段优先使用页面结构、正则和确定性规则抽取，模型用于处理表达多样的正文；当多个来源提供同一字段时，系统进行一致性比较，并将冲突标记为待核验，而不是静默覆盖。",
    )
    add_body(
        doc,
        "这种“字段—证据”绑定方式区别于仅给出汇总答案的方案。用户可以从结果直接回到原公告或附件核实，Word 报告也能携带来源信息，使自动化结果具备可解释性和可审计性。",
    )

    add_heading(doc, "2.1.6 以实际项目为单位的跨站归并", 3)
    add_body(
        doc,
        "常规去重通常依赖 URL 或完全相同标题，无法识别转载、标题缩写及同一项目的不同发布阶段。TenderFusion 首先标准化项目编号、采购单位、地区、标题和时间，再通过候选分组缩小比较范围，综合项目编号精确匹配、采购单位相似度、标题与正文特征、金额及时间邻近度计算归并得分，最终形成项目实体。",
    )
    add_body(
        doc,
        "归并后并不删除来源记录，而是保留项目与多个公告版本之间的关系。用户看到的是一个项目及其证据集合，同时仍可查看采购意向、正式公告、更正和结果公告的时间线。这既压缩重复结果，也避免因粗暴去重丢失变更信息。",
    )
    add_figure(doc, ASSET_DIR / "report-dedup-loop.png", "图3  项目级归并与订阅级增量识别机制")

    add_heading(doc, "2.1.7 订阅级历史快照与增量变化识别", 3)
    add_body(
        doc,
        "每个订阅维护独立历史快照，记录已发现项目、关键字段版本、最近推送时间和来源集合。新一轮执行后，系统将项目实体与该订阅的上次快照比较，区分首次出现、关键字段变更、来源补充、未变化和失效记录。只有真正新增或达到重要性阈值的变化进入本次交付，避免同一公告被每天重复推送。",
    )
    add_body(
        doc,
        "快照按订阅隔离，同一项目对于不同用户或不同检索目标可以具有不同的增量状态。变化原因会随结果一起保存，例如“截止时间由 7 月 20 日调整为 7 月 25 日”或“新增答疑附件”，使订阅由简单定时爬取升级为面向业务事件的持续监测。",
    )

    add_heading(doc, "2.1.8 状态驱动、可观测的执行流水线", 3)
    add_body(
        doc,
        "查询任务被建模为 Execution，按照意图确认、来源搜索、列表采集、详情与附件解析、内容清洗、条件过滤、跨来源归并、文档生成和完成等阶段推进。每个阶段由后端返回状态、计数和错误，前端只展示真实接口状态，不在组件中伪造进度。Request ID 将一次 HTTP 请求与任务日志关联，来源级指标可以用于定位失败和评估稳定性。",
    )
    add_figure(doc, ASSET_DIR / "report-execution.png", "图4  当前原型中的执行阶段与来源状态展示")

    add_heading(doc, "2.1.9 模板化 Word 报告与可追溯交付", 3)
    add_body(
        doc,
        "文档服务根据查询条件、执行统计、项目清单、字段证据和来源链接生成 Word 报告。报告采用模板与数据分离方式，支持按行业或客户替换字段、封面和章节；生成记录保存文件哈希、模板版本、任务编号和创建时间，重复请求可直接返回同一结果，避免并发生成重复文件。文件名经过安全处理，下载接口使用文件流而非 JSON 包装。",
    )
    add_callout(
        doc,
        "当前实现边界",
        "仓库现已完成 Word 报告入口和接口契约，真实 DOCX 生成属于目标实现模块。本创新报告本身展示了模板化文档生成的落地方式，但不代表业务报告服务已经接入生产数据。",
        color="FFF5E8",
    )

    add_heading(doc, "2.2 功能性创新点", 2)
    add_heading(doc, "2.2.1 自然语言查询与可编辑确认", 3)
    add_body(
        doc,
        "用户无需学习多个网站不同的高级检索语法，可以直接输入“最近三个月上海充电桩招标信息，每天 9:00 汇总”等业务表达。系统先展示解析出的主题、地区、时间范围和执行方式，允许用户修改后再继续。该交互把复杂配置压缩为一次对话，同时保留明确的控制边界。",
    )
    add_figure(doc, ASSET_DIR / "report-query.png", "图5  当前原型中的自然语言智能查询页面")

    add_heading(doc, "2.2.2 一次查询与持续订阅自适应", 3)
    add_body(
        doc,
        "当需求不包含定时或周期表达时，系统创建立即执行任务；包含每天、每周或指定时间等计划时，系统创建订阅；用户还可以选择立即执行并同时保存订阅。执行模式由解析结果建议、用户最终确认，使一次性检索与持续监测共享同一套条件、数据处理和结果模型。",
    )

    add_heading(doc, "2.2.3 过程透明的任务跟踪", 3)
    add_body(
        doc,
        "用户能够看到各处理阶段、各来源的执行状态以及原始发现、时间过滤、主题过滤、去重和最终输出数量。相比只显示一个旋转图标或等待最终结果，阶段化信息可以解释结果为何减少，并在部分来源失败时明确当前可交付范围。",
    )

    add_heading(doc, "2.2.4 面向项目与证据的结果查看", 3)
    add_body(
        doc,
        "结果页面以项目为核心展示统计、公告信息、发布时间、来源和附件，并提供详情抽屉与原文入口。目标系统将进一步展示跨来源版本、字段证据和变化时间线，让用户在同一界面完成发现、核验和归档。",
    )
    add_figure(doc, ASSET_DIR / "report-results.png", "图6  当前原型中的结果列表、来源统计与报告入口")

    add_heading(doc, "2.2.5 可操作的订阅管理", 3)
    add_body(
        doc,
        "订阅支持创建、暂停、恢复、立即运行和删除，并展示执行计划、下次执行、上次执行和状态。目标系统在此基础上加入订阅级增量计数和变更原因，使用户可以把稳定的检索经验沉淀为长期运行的信息资产。",
    )
    add_figure(doc, ASSET_DIR / "report-subscriptions.png", "图7  当前原型中的订阅管理页面")

    add_heading(doc, "2.3 其他创新点", 2)
    add_heading(doc, "2.3.1 从“搜索页面”到“决策流水线”的交互创新", 3)
    add_body(
        doc,
        "系统界面围绕业务决策过程组织，而不是堆叠筛选器。自然语言输入降低使用门槛，结构化确认确保准确性，执行页面解释数据处理过程，结果页面保留证据，订阅页面负责持续运行。每一步都明确当前状态和下一步动作，减少用户在多个工具之间切换。",
    )

    add_heading(doc, "2.3.2 可复用的信息服务模式", 3)
    add_body(
        doc,
        "TenderFusion 将查询条件、数据源选择、处理规则、增量状态和报告模板组合为可持续执行的订阅服务。企业可以为不同地区、产品线或客户建立独立订阅，并以统一格式交付给销售、市场或投标团队。相比一次性数据导出，该模式更容易形成稳定使用频率和长期业务价值。",
    )

    add_heading(doc, "2.3.3 面向多领域的可推广性", 3)
    add_body(
        doc,
        "系统核心抽象不是特定网站，而是“自然语言需求—多源数据—实体归并—变化监测—证据化交付”。通过增加来源适配器、行业词库、实体匹配规则和报告模板，可进一步应用于政府采购监测、政策追踪、竞争情报、供应链风险、招聘信息和科研项目申报等需要跨来源持续跟踪的场景。",
    )

    add_heading(doc, "3 竞品分析", 1)
    add_heading(doc, "3.1 竞品对比表", 2)
    add_body(
        doc,
        "本报告按解决方案形态进行对比，不针对某一具体商业产品下结论。符号含义为：●表示核心能力，○表示部分具备或依赖配置，—表示通常不具备。",
    )
    add_table(
        doc,
        ["方案形态", "自然语言规划", "多源接入", "项目级归并", "增量变化", "字段证据", "报告交付", "故障隔离"],
        [
            ["传统搜索引擎", "○", "●", "—", "—", "○", "—", "○"],
            ["垂直标讯平台", "○", "●", "○", "○", "○", "○", "○"],
            ["定制爬虫 / RPA", "—", "○", "—", "○", "○", "○", "—"],
            ["通用大模型助手", "●", "○", "○", "—", "○", "○", "○"],
            ["TenderFusion", "●", "●", "●", "●", "●", "●", "●"],
        ],
        widths=[2.8, 1.55, 1.35, 1.5, 1.45, 1.35, 1.35, 1.35],
        caption="表2  不同解决方案形态的能力对比",
    )

    add_heading(doc, "3.2 传统搜索引擎", 2)
    add_body(
        doc,
        "传统搜索引擎拥有广泛网页覆盖和较成熟的排序能力，适合低频、开放式信息发现。但它以网页为结果单元，无法直接表达招投标业务字段，也不维护项目实体、执行阶段和订阅快照。用户仍需自行判断公告阶段、核对附件并整理报告。TenderFusion 可将搜索引擎或站内检索作为候选发现渠道，但后续仍执行领域结构化和项目归并。",
    )

    add_heading(doc, "3.3 垂直标讯信息平台", 2)
    add_body(
        doc,
        "垂直平台通常已经汇聚较多公告，并提供关键词、地区和行业筛选，是本项目最接近的方案形态。TenderFusion 的差异不在于简单复制数据规模，而在于将用户需求转换为可确认、可执行的检索计划，保留字段证据，按实际项目归并多个来源，并以订阅级快照解释本次新增和重要变化。系统还允许企业按自身行业词库和报告模板形成专用流程。",
    )

    add_heading(doc, "3.4 定制爬虫与 RPA 监测", 2)
    add_body(
        doc,
        "定制脚本对少量固定网站具有较高自动化效率，但需求、网站逻辑和输出格式通常耦合在同一套程序中。页面改版或新增来源会带来较高维护成本，单个脚本异常也可能中断整个批次。TenderFusion 通过统一适配器协议、来源级状态和任务编排将采集能力模块化，并把意图、归并、增量和报告作为共享平台能力。",
    )

    add_heading(doc, "3.5 通用大模型问答与研究助手", 2)
    add_body(
        doc,
        "大模型擅长理解复杂语言和总结长文本，但如果缺少稳定数据源、实时执行、结构化校验和来源证据，结果可能无法满足企业级准确性要求。本项目把模型限定在语义理解、候选扩展和非结构化内容辅助抽取环节，关键字段仍经过规则、类型约束、多源比较和人工确认，形成可控的人机协同路径。",
    )

    add_heading(doc, "3.6 产品综合优势", 2)
    add_bullets(
        doc,
        [
            "覆盖优势：语义扩展与数据源路由共同提高候选召回，而不是依赖单一关键词。",
            "精度优势：用户确认、结构化校验、证据绑定和多源核验降低错误结果进入交付的概率。",
            "结果优势：以项目实体组织多站公告，兼顾重复压缩与公告版本保留。",
            "时效优势：订阅快照识别新增与关键变化，减少重复推送并缩短发现时间。",
            "工程优势：插件化适配、故障隔离和阶段状态使系统能够持续扩展和定位问题。",
            "交付优势：结果、证据、来源和 Word 报告形成可归档的闭环，而不止提供网页链接。",
        ],
    )
    add_callout(
        doc,
        "创新边界",
        "TenderFusion 不绕过网站访问控制，不替代专业投标决策，也不把模型生成内容当作事实。系统价值建立在合规接入、证据可回溯、用户确认和持续质量评测基础上。",
        color="FFF5E8",
    )

    add_heading(doc, "4 创新性验证与预期价值", 1)
    add_heading(doc, "4.1 评测方案与目标指标", 2)
    add_body(
        doc,
        "项目计划接入不少于 3 个真实来源，其中至少包含 1 个经授权登录的数据源。评测数据集由人工标注的自然语言需求、公告字段、跨站项目对和连续订阅快照组成；所有指标均在固定测试集和明确统计口径下计算，避免只用演示案例评价系统。",
    )
    add_table(
        doc,
        ["评测维度", "计算口径", "阶段目标"],
        [
            ["意图解析准确率", "正确结构化字段数 / 标注字段总数", "≥ 90%"],
            ["有效信息命中率", "符合确认条件的结果数 / 最终结果总数", "≥ 90%"],
            ["关键字段完整率", "已提取关键字段数 / 应提取字段数", "≥ 90%"],
            ["项目归并准确率", "以人工标注项目对计算 Precision、Recall 和 F1", "F1 ≥ 90%"],
            ["重复压缩率", "归并前重复记录减少比例", "≥ 50%"],
            ["增量推送准确率", "真实新增或重要变更数 / 推送总数", "≥ 90%"],
            ["任务处理时长", "同一需求从确认到报告完成的平均耗时", "小时级缩短至分钟级"],
            ["故障隔离能力", "单一来源失败时其他来源任务完成情况", "其他来源继续完成"],
        ],
        widths=[3.0, 7.6, 3.6],
        caption="表3  核心评测指标与阶段目标",
    )
    add_body(
        doc,
        "其中，准确率、完整率、重复压缩率和处理时长采用不同口径，不以笼统的“全部达到 90%”代替。测试结果将按数据来源、行业主题和查询复杂度分组报告，并保留误差案例，用于修订词库、规则、模型提示和归并阈值。",
    )

    add_heading(doc, "4.2 分阶段落地路径", 2)
    add_numbered(
        doc,
        [
            "基础工程：完善配置、数据库、任务与订阅模型，保持现有 API 契约和前端流程稳定。",
            "真实来源：接入公开来源与经授权登录来源，建立适配器测试样本和来源健康指标。",
            "智能处理：上线混合意图解析、字段证据抽取、过滤与项目归并，并建设人工标注集。",
            "持续监测：加入调度器、订阅快照、变化识别、幂等执行和失败重试。",
            "报告与验收：完成 Word 模板服务，按表3指标进行对照评测和性能优化。",
        ],
    )
    add_body(
        doc,
        "当前仓库已经完成四个核心前端页面、Mock API、类型与接口客户端，以及 FastAPI 健康检查、Request ID 和统一错误响应，为后续模块提供了可验证的交互和接口基础。采用分阶段替换 Mock 的方式，可以在每一步保持系统可运行，降低一次性集成风险。",
    )

    add_heading(doc, "4.3 风险与可行性控制", 2)
    add_table(
        doc,
        ["主要风险", "可能影响", "控制措施"],
        [
            ["网站条款与访问限制", "来源不可持续或产生合规风险", "只接入公开或经授权数据，限速访问并保留来源策略"],
            ["网站结构频繁变化", "采集适配器失效", "来源隔离、固定样本测试、健康监测与快速回滚"],
            ["模型理解或抽取错误", "条件偏差、字段失真", "规则优先、结构化校验、置信度、证据与人工确认"],
            ["跨站归并误判", "不同项目被错误合并", "高置信度自动归并、低置信度待核验、保留原始记录"],
            ["登录状态与数据安全", "账号泄露或状态失效", "本地加密保存、最小权限、状态过期检查，不提交代码库"],
            ["任务量增长", "执行延迟与资源竞争", "异步任务、来源限流、队列隔离、缓存和可观测指标"],
        ],
        widths=[3.2, 4.2, 6.8],
        caption="表4  项目主要风险及控制措施",
    )

    add_heading(doc, "4.4 预期业务价值与推广方向", 2)
    add_body(
        doc,
        "在达到阶段指标后，系统预计可减少 60% 以上的人工检索时间和 50% 以上的重复公告筛选工作，将跨站检索、比对和整理的小时级流程缩短至分钟级。结构化字段和原文证据可以降低二次核验成本；订阅级增量识别可以减少重复提醒，使销售或投标团队更快发现新增商机和关键变更。",
    )
    add_body(
        doc,
        "从组织角度看，查询条件、行业词库、数据源适配器、归并规则和报告模板都可沉淀为可复用资产。后续通过增加适配器和领域配置，可以推广到采购监测、政策追踪、竞争情报和供应链风险等场景。前后端分离、插件化接入和统一数据契约使推广无需重写整套系统，具备较好的工程可行性。",
    )

    add_heading(doc, "5 结论", 1)
    add_body(
        doc,
        "TenderFusion 的创新不在单一算法或单一页面，而在于把自然语言理解、多源采集、项目级归并、字段证据、增量订阅和报告交付组合为可持续运行的业务闭环。系统以用户确认约束模型不确定性，以插件化适配和故障隔离保障工程扩展，以项目实体和订阅快照改善最终交付质量。",
    )
    add_body(
        doc,
        "当前前端原型和后端基础工程已经验证了主要交互流程与接口边界，后续可按照真实来源、智能处理、持续调度和文档服务的顺序逐步落地，并通过明确数据集和指标验证创新效果。该方案既具有招投标领域针对性，也保留了向其他多源信息监测场景推广的能力。",
    )
    add_callout(doc, "项目定位总结", "从“帮用户搜到网页”升级为“帮用户持续获得可核验、可归并、可追踪、可交付的项目情报”。")


def main() -> None:
    build_diagrams()
    doc = Document()
    configure_styles(doc)
    setup_document(doc)
    properties = doc.core_properties
    properties.title = "标讯智汇 TenderFusion 作品创新性分析报告"
    properties.subject = "智能招投标信息聚合平台创新性分析"
    properties.author = "TenderFusion 项目组"
    properties.keywords = "TenderFusion, 招投标, 信息聚合, 自然语言检索, 项目级去重, 增量订阅"
    properties.comments = "基于当前项目原型和目标技术路线编制"
    write_report(doc)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
