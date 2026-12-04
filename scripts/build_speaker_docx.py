"""Generate a Gemini-styled companion Word (.docx) Presenter Handbook for ScopeRF-RAG.

Consumes the exact same `scripts/speaker_notes_content.py` single source of truth
used to populate PowerPoint Presenter View notes, guaranteeing 100% synchronization
between the 13-slide PPTX and the printable/reviewable Word handbook.
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from speaker_notes_content import CAPSTONE_QA, QUICK_FACTS, SLIDE_SCRIPTS, SlideScript

REPO_ROOT = SCRIPT_DIR.parent
DOCX_OUT = REPO_ROOT / "deliverables" / "ScopeRF-RAG_演讲逐字稿与答辩注释手册.docx"

# Gemini Light Palette Tokens (from DESIGN.md)
HEX_BLUE = "1A73E8"
HEX_BLUE_DARK = "1557B0"
HEX_BLUE_SOFT = "E8F0FE"
HEX_CANVAS = "F0F4F9"
HEX_SUBTLE = "F8FAFD"
HEX_GREEN = "137333"
HEX_GREEN_SOFT = "E6F4EA"
HEX_AMBER = "B06000"
HEX_AMBER_SOFT = "FEF7E0"
HEX_RED = "C5221F"
HEX_RED_SOFT = "FCE8E6"
HEX_BORDER = "DADCE0"
HEX_INK = "1F1F1F"
HEX_INK_SUB = "444746"
HEX_INK_MUTED = "5F6368"

RGB_BLUE = RGBColor(0x1A, 0x73, 0xE8)
RGB_BLUE_DARK = RGBColor(0x15, 0x57, 0xB0)
RGB_GREEN = RGBColor(0x13, 0x73, 0x33)
RGB_AMBER = RGBColor(0xB0, 0x60, 0x00)
RGB_RED = RGBColor(0xC5, 0x22, 0x1F)
RGB_INK = RGBColor(0x1F, 0x1F, 0x1F)
RGB_INK_SUB = RGBColor(0x44, 0x47, 0x46)
RGB_INK_MUTED = RGBColor(0x5F, 0x63, 0x68)

FONT_LATIN = "PingFang SC"
FONT_EAST_ASIA = "PingFang SC"


# ==============================================================================
# 模块一：Word XML 样式与排版辅助原语（兼容 macOS Word / Windows Word / WPS）
# ==============================================================================
def _set_run_font(run, size_pt: float, bold: bool = False, color: RGBColor = RGB_INK, italic: bool = False) -> None:
    run.font.name = FONT_LATIN
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), FONT_LATIN)
    rFonts.set(qn("w:hAnsi"), FONT_LATIN)
    rFonts.set(qn("w:eastAsia"), FONT_EAST_ASIA)


def _shade_cell(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top: int = 100, bottom: int = 100, left: int = 160, right: int = 160) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_hex: str = HEX_BORDER, sz: str = "4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{border_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{border_hex}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{border_hex}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _set_callout_borders(cell, left_hex: str, border_hex: str = HEX_BORDER) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{left_hex}"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)


def _add_callout_box(
    doc: Document,
    label: str,
    paragraphs: list[str],
    bg_hex: str,
    left_hex: str,
    label_color: RGBColor,
    body_size: float = 10.5,
) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.6)
    _shade_cell(cell, bg_hex)
    _set_callout_borders(cell, left_hex=left_hex)
    _set_cell_margins(cell, top=120, bottom=120, left=200, right=180)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    p0.paragraph_format.line_spacing = 1.32
    r0 = p0.add_run(label)
    _set_run_font(r0, 10.5, bold=True, color=label_color)

    for idx, text in enumerate(paragraphs):
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(0 if idx == len(paragraphs) - 1 else 5)
        p.paragraph_format.line_spacing = 1.38
        r = p.add_run(text)
        _set_run_font(r, body_size, bold=False, color=RGB_INK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def _add_page_number_field(paragraph) -> None:
    run = paragraph.add_run()
    _set_run_font(run, 8.5, color=RGB_INK_MUTED)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def _add_section_heading(doc: Document, text: str, color: RGBColor = RGB_BLUE_DARK, size: float = 13.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size, bold=True, color=color)


# ==============================================================================
# 模块二：构建完整 Gemini 风格演讲者逐字稿与答辩注释 Word 手册
# ==============================================================================
def build_docx() -> Path:
    doc = Document()

    # Page setup: A4, clean editorial margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.1)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.2)
        sec.different_first_page_header_footer = True

        # Header (pages 2+)
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = hdr.add_run("ScopeRF-RAG · 13 页 PPT 演讲者逐字稿与答辩注释手册")
        _set_run_font(rh, 8.5, color=RGB_INK_MUTED)

        # Footer (pages 2+)
        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rf1 = ftr.add_run("ScopeRF-RAG Presenter Handbook  |  第 ")
        _set_run_font(rf1, 8.5, color=RGB_INK_MUTED)
        _add_page_number_field(ftr)
        rf2 = ftr.add_run(" 页")
        _set_run_font(rf2, 8.5, color=RGB_INK_MUTED)

    # Set default Normal style font
    normal = doc.styles["Normal"]
    normal.font.name = FONT_LATIN
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGB_INK

    # ------------------------------------------------------------------
    # Cover & Executive Pacing Summary (Page 1)
    # ------------------------------------------------------------------
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    bcell.width = Cm(16.6)
    _shade_cell(bcell, HEX_CANVAS)
    _set_callout_borders(bcell, left_hex=HEX_BLUE, border_hex=HEX_BORDER)
    _set_cell_margins(bcell, top=220, bottom=220, left=260, right=240)

    p_kicker = bcell.paragraphs[0]
    p_kicker.paragraph_format.space_after = Pt(6)
    rk = p_kicker.add_run("SCOPERF-RAG · PRESENTER MODE HANDBOOK · GEMINI EDITION")
    _set_run_font(rk, 9.5, bold=True, color=RGB_BLUE)

    p_title = bcell.add_paragraph()
    p_title.paragraph_format.space_after = Pt(6)
    rt = p_title.add_run("ScopeRF-RAG 演讲者逐字稿、关键概念注释与老师问答预案")
    _set_run_font(rt, 20.0, bold=True, color=RGB_INK)

    total_sec = sum(s.duration_sec for s in SLIDE_SCRIPTS)
    total_min = total_sec / 60.0
    p_sub = bcell.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(0)
    rs = p_sub.add_run(
        f"配套文件：deliverables/ScopeRF-RAG_核心问题与算法机制.pptx（共 {len(SLIDE_SCRIPTS)} 页）  |  "
        f"建议汇报时长：约 {total_min:.1f} 分钟（{total_sec} 秒）  |  与 PPT 演讲者模式 100% 同步"
    )
    _set_run_font(rs, 10.0, color=RGB_INK_SUB)

    _add_section_heading(doc, "一、 13 页汇报节奏与时间分配总览", color=RGB_BLUE_DARK, size=13.0)

    pace_tbl = doc.add_table(rows=1 + len(SLIDE_SCRIPTS), cols=4)
    pace_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(pace_tbl, border_hex=HEX_BORDER)
    headers = ["页码", "叙事模块", "本页核心论点", "建议时长"]
    col_widths = [Cm(1.5), Cm(3.1), Cm(10.0), Cm(2.0)]

    hdr_row = pace_tbl.rows[0]
    for idx, text in enumerate(headers):
        c = hdr_row.cells[idx]
        c.width = col_widths[idx]
        _shade_cell(c, HEX_BLUE_SOFT)
        _set_cell_margins(c, top=80, bottom=80, left=100, right=100)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in (0, 3) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(text)
        _set_run_font(r, 9.5, bold=True, color=RGB_BLUE_DARK)

    for r_idx, s in enumerate(SLIDE_SCRIPTS, 1):
        row = pace_tbl.rows[r_idx]
        bg = HEX_SUBTLE if r_idx % 2 == 0 else "FFFFFF"
        vals = [f"P{s.page:02d}", s.section, s.title, f"{s.duration_sec} 秒"]
        for c_idx, val in enumerate(vals):
            c = row.cells[c_idx]
            c.width = col_widths[c_idx]
            _shade_cell(c, bg)
            _set_cell_margins(c, top=60, bottom=60, left=100, right=100)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 3) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            _set_run_font(r, 9.0, bold=(c_idx == 0), color=RGB_BLUE if c_idx == 0 else RGB_INK)

    _add_section_heading(doc, "二、 上台必背：RTX 5080 核心实测数字速记卡", color=RGB_BLUE_DARK, size=13.0)

    fact_tbl = doc.add_table(rows=1 + len(QUICK_FACTS), cols=3)
    fact_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(fact_tbl, border_hex=HEX_BORDER)
    f_widths = [Cm(3.8), Cm(6.4), Cm(6.4)]
    for idx, text in enumerate(["核心维度", "核心结论数字", "补充对照与归因"]):
        c = fact_tbl.rows[0].cells[idx]
        c.width = f_widths[idx]
        _shade_cell(c, HEX_GREEN_SOFT)
        _set_cell_margins(c, top=80, bottom=80, left=100, right=100)
        r = c.paragraphs[0].add_run(text)
        _set_run_font(r, 9.5, bold=True, color=RGB_GREEN)

    for r_idx, (dim, main_val, sub_val) in enumerate(QUICK_FACTS, 1):
        row = fact_tbl.rows[r_idx]
        bg = HEX_RED_SOFT if "负结果" in dim else (HEX_SUBTLE if r_idx % 2 == 0 else "FFFFFF")
        for c_idx, val in enumerate((dim, main_val, sub_val)):
            c = row.cells[c_idx]
            c.width = f_widths[c_idx]
            _shade_cell(c, bg)
            _set_cell_margins(c, top=65, bottom=65, left=100, right=100)
            r = c.paragraphs[0].add_run(val)
            _set_run_font(
                r,
                9.0,
                bold=(c_idx == 0),
                color=RGB_RED if ("负结果" in dim and c_idx == 0) else RGB_INK,
            )

    doc.add_page_break()

    # ------------------------------------------------------------------
    # Per-Slide Detailed Sections (P01 - P13)
    # ------------------------------------------------------------------
    for s_idx, slide in enumerate(SLIDE_SCRIPTS):
        _render_slide_section(doc, slide)
        if s_idx < len(SLIDE_SCRIPTS) - 1:
            doc.add_page_break()

    # ------------------------------------------------------------------
    # Appendix: 5 Capstone Defense Q&A
    # ------------------------------------------------------------------
    doc.add_page_break()
    _add_section_heading(doc, "附录：答辩自由提问环节 · 5 大高频压轴追问与标准应答", color=RGB_BLUE_DARK, size=15.0)
    intro = doc.add_paragraph()
    intro.paragraph_format.space_after = Pt(8)
    ri = intro.add_run("以下 5 道综合追问面向汇报结束后的自由提问环节，覆盖创新性定位、规则启发式质疑、跨领域泛化、实验规模与科研可复现性。")
    _set_run_font(ri, 10.0, color=RGB_INK_SUB)

    for qa in CAPSTONE_QA:
        _add_callout_box(
            doc,
            label=qa.question,
            paragraphs=[
                f"【老师考察意图】{qa.intent}",
                f"【推荐口头应答】{qa.answer}",
            ],
            bg_hex=HEX_AMBER_SOFT,
            left_hex=HEX_AMBER,
            label_color=RGB_AMBER,
            body_size=10.2,
        )

    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT))
    print(f"Saved Gemini-styled Word Presenter Handbook to: {DOCX_OUT}")
    return DOCX_OUT


def _render_slide_section(doc: Document, slide: SlideScript) -> None:
    # Slide Header Card
    hdr_tbl = doc.add_table(rows=1, cols=1)
    hdr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hc = hdr_tbl.cell(0, 0)
    hc.width = Cm(16.6)
    _shade_cell(hc, HEX_CANVAS)
    _set_callout_borders(hc, left_hex=HEX_BLUE, border_hex=HEX_BORDER)
    _set_cell_margins(hc, top=110, bottom=110, left=180, right=180)

    p1 = hc.paragraphs[0]
    p1.paragraph_format.space_after = Pt(3)
    r1 = p1.add_run(f"P{slide.page:02d}  ·  {slide.section}  |  建议时长：{slide.duration_sec} 秒")
    _set_run_font(r1, 9.5, bold=True, color=RGB_BLUE)

    p2 = hc.add_paragraph()
    p2.paragraph_format.space_after = Pt(3)
    r2 = p2.add_run(slide.title)
    _set_run_font(r2, 13.5, bold=True, color=RGB_INK)

    p3 = hc.add_paragraph()
    p3.paragraph_format.space_after = Pt(0)
    r3 = p3.add_run(f"演说节奏与手势提示：{slide.delivery_tip}")
    _set_run_font(r3, 9.5, italic=True, color=RGB_INK_MUTED)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)

    # Embed companion figure if present on this slide (P10 / P11 / P12)
    if slide.figure_relpath:
        fig_path = REPO_ROOT / slide.figure_relpath
        if fig_path.exists():
            pf = doc.add_paragraph()
            pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.paragraph_format.space_before = Pt(2)
            pf.paragraph_format.space_after = Pt(6)
            pf.add_run().add_picture(str(fig_path), width=Inches(5.5))

    # 1. Verbatim Script Box (Gemini Sky-Blue Soft Tint)
    _add_callout_box(
        doc,
        label="一、逐字演讲稿（可直接照念）",
        paragraphs=slide.verbatim_script,
        bg_hex=HEX_BLUE_SOFT,
        left_hex=HEX_BLUE,
        label_color=RGB_BLUE_DARK,
        body_size=10.5,
    )

    # 2. Key Concept Annotations Table (Gemini Green Soft Accent)
    if slide.concepts:
        _add_section_heading(doc, "二、关键概念注释（演讲者防卡壳速查）", color=RGB_GREEN, size=11.0)
        ctbl = doc.add_table(rows=1 + len(slide.concepts), cols=3)
        ctbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(ctbl, border_hex=HEX_BORDER)
        cwidths = [Cm(4.2), Cm(6.4), Cm(6.0)]
        for idx, htxt in enumerate(["专业术语 / 缩写", "大白话含义", "为什么重要 / 怎么讲透"]):
            c = ctbl.rows[0].cells[idx]
            c.width = cwidths[idx]
            _shade_cell(c, HEX_GREEN_SOFT)
            _set_cell_margins(c, top=70, bottom=70, left=100, right=100)
            r = c.paragraphs[0].add_run(htxt)
            _set_run_font(r, 9.3, bold=True, color=RGB_GREEN)

        for r_idx, cn in enumerate(slide.concepts, 1):
            row = ctbl.rows[r_idx]
            bg = HEX_SUBTLE if r_idx % 2 == 0 else "FFFFFF"
            for c_idx, val in enumerate((cn.term, cn.plain_meaning, cn.why_it_matters)):
                c = row.cells[c_idx]
                c.width = cwidths[c_idx]
                _shade_cell(c, bg)
                _set_cell_margins(c, top=65, bottom=65, left=100, right=100)
                r = c.paragraphs[0].add_run(val)
                _set_run_font(r, 9.2, bold=(c_idx == 0), color=RGB_INK)

        sp2 = doc.add_paragraph()
        sp2.paragraph_format.space_after = Pt(4)

    # 3. Instructor / Reviewer Q&A Boxes (Gemini Red / Amber Soft Tint)
    if slide.qa_pairs:
        _add_section_heading(doc, "三、老师 / 评委可能追问与高分应答", color=RGB_RED, size=11.0)
        for idx, qa in enumerate(slide.qa_pairs, 1):
            _add_callout_box(
                doc,
                label=f"追问 Q{idx}：{qa.question}",
                paragraphs=[
                    f"【考察意图】{qa.intent}",
                    f"【推荐口头应答】{qa.answer}",
                ],
                bg_hex=HEX_RED_SOFT,
                left_hex=HEX_RED,
                label_color=RGB_RED,
                body_size=10.0,
            )


def main() -> None:
    build_docx()


if __name__ == "__main__":
    main()
