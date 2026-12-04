"""Generate 3 standalone Gemini-styled charts and a 13-slide, beginner-friendly,
low-density mechanism PPTX for ScopeRF-RAG.

Visual design tokens are consumed verbatim from project-root `DESIGN.md`
(adapted from VoltAgent/awesome-design-md Google Gemini aesthetic: pale blue-gray
canvas #F0F4F9, floating matte white cards #FFFFFF, hairline borders #DADCE0,
capsule pills, and restrained Google Blue #1A73E8 focal accents; strictly no Liquid Glass).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Allow direct execution via `python scripts/build_mechanism_ppt.py`
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from speaker_notes_content import SLIDE_SCRIPTS, format_slide_notes_text

# ==============================================================================
# 模块一：跨平台路径配置与 DESIGN.md Gemini 视觉令牌
# ==============================================================================
REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_JSON = REPO_ROOT / "deliverables" / "week2_week3_gpu_rtx5080_results.json"
FIG_DIR = REPO_ROOT / "deliverables" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
PPT_OUT = REPO_ROOT / "deliverables" / "ScopeRF-RAG_核心问题与算法机制.pptx"

TOTAL_SLIDES = 13

# Cross-platform CJK sans-serif stack matching DESIGN.md
plt.rcParams["font.sans-serif"] = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Microsoft YaHei",
    "Heiti SC",
    "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False

# Gemini Light Palette Tokens (from DESIGN.md)
HEX_CANVAS = "#F0F4F9"
HEX_SURFACE = "#FFFFFF"
HEX_BLUE = "#1A73E8"
HEX_GREEN = "#1E8E3E"
HEX_AMBER = "#F9AB00"
HEX_RED = "#D93025"
HEX_NEUTRAL = "#9AA0A6"
HEX_INK_PRIMARY = "#1F1F1F"
HEX_INK_SECONDARY = "#444746"
HEX_INK_MUTED = "#5F6368"
HEX_GRID = "#E3E8EF"

# python-pptx RGBColor tokens
C_CANVAS = RGBColor(240, 244, 249)       # #F0F4F9 Gemini warm pale blue-gray canvas
C_SURFACE = RGBColor(255, 255, 255)      # #FFFFFF Floating white matte island
C_SUBTLE = RGBColor(248, 250, 253)       # #F8FAFD Recessed formula tray
C_PILL_BLUE = RGBColor(232, 240, 254)    # #E8F0FE Sky-blue pill tint
C_BLUE = RGBColor(26, 115, 232)          # #1A73E8 Google Blue primary accent
C_BLUE_DARK = RGBColor(21, 87, 176)      # #1557B0 Deep Google Blue
C_GREEN = RGBColor(19, 115, 51)          # #137333 Google Green semantic text
C_GREEN_SOFT = RGBColor(230, 244, 234)   # #E6F4EA Soft green card/pill fill
C_AMBER = RGBColor(176, 96, 0)           # #B06000 Google Amber semantic text
C_AMBER_SOFT = RGBColor(254, 247, 224)   # #FEF7E0 Soft amber card/pill fill
C_RED = RGBColor(197, 34, 31)            # #C5221F Google Red semantic text
C_RED_SOFT = RGBColor(252, 232, 230)     # #FCE8E6 Soft red card/pill fill
C_INK = RGBColor(31, 31, 31)             # #1F1F1F Primary dark ink
C_INK_SUB = RGBColor(68, 71, 70)         # #444746 Secondary ink
C_INK_MUTED = RGBColor(95, 99, 104)      # #5F6368 Muted caption ink
C_BORDER = RGBColor(218, 220, 224)       # #DADCE0 Hairline structural border
C_BORDER_BLUE = RGBColor(174, 203, 250)  # #AECBFA Soft blue hairline border
C_BORDER_GREEN = RGBColor(168, 218, 181) # #A8DAB5 Soft green hairline border
C_BORDER_RED = RGBColor(246, 174, 169)   # #F6AEA9 Soft red hairline border
C_BORDER_AMBER = RGBColor(253, 226, 147) # #FDE293 Soft amber hairline border

FONT_MAIN = "PingFang SC"
FONT_MONO = "Menlo"


# ==============================================================================
# 模块二：三张独立高呼吸感 Gemini 科研图表生成
# ==============================================================================
def _style_axis(ax) -> None:
    ax.set_facecolor(HEX_SURFACE)
    ax.grid(axis="y", linestyle="--", linewidth=0.85, color=HEX_GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#DADCE0")
    ax.spines["bottom"].set_color("#DADCE0")
    ax.tick_params(axis="y", colors=HEX_INK_MUTED, labelsize=9.5)
    ax.tick_params(axis="x", length=0, pad=8)


def make_charts(data: dict) -> tuple[Path, Path, Path]:
    """Generate 3 spacious, standalone 240-DPI charts for Slides 10, 11, and 12."""
    # --- Fig 1: Stage B Real LegalBench-RAG GPU Compression @ r=0.45 ---
    rows = {r["name"]: r["metrics"] for r in data["stage_b_legalbench_compression_r045"]}
    methods = [
        ("IsolatedMI (Qwen0.5B)", "IsolatedMI-Qwen0.5B(r=0.45)", HEX_NEUTRAL),
        ("ScopeRF-MIC (Ours)", "ScopeRF-MIC-Qwen0.5B(r=0.45)", HEX_GREEN),
        ("Provence (ICLR 2025)", "Provence-ICLR25(r=0.45)", HEX_AMBER),
        ("Provence + ScopeRF (Ours)", "Provence+ScopeRF(r=0.45)", HEX_BLUE),
    ]
    metric_keys = [
        ("Evidence_Retention", "证据留存率\nEvidRet"),
        ("SCR_Parent_Closure", "父条款闭合率\nSCR"),
        ("ESR_Proviso_Survival", "但书留存率\nESR"),
        ("Scope_Safe_Rate", "作用域安全率\nScope-Safe"),
    ]

    fig, ax = plt.subplots(figsize=(7.6, 4.55), dpi=240)
    fig.patch.set_facecolor(HEX_SURFACE)
    _style_axis(ax)

    x = np.arange(len(metric_keys))
    width, step = 0.172, 0.205
    for idx, (label, key, color) in enumerate(methods):
        vals = [rows[key][mk] * 100.0 for mk, _ in metric_keys]
        bars = ax.bar(
            x + (idx - 1.5) * step,
            vals,
            width=width,
            label=label,
            color=color,
            edgecolor=HEX_SURFACE,
            linewidth=1.0,
            zorder=3,
        )
        for b, v in zip(bars, vals):
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 1.8,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=HEX_INK_PRIMARY if color in (HEX_BLUE, HEX_GREEN) else HEX_INK_SECONDARY,
            )

    ax.set_xticks(x)
    ax.set_xticklabels([ml for _, ml in metric_keys], fontsize=10.4, fontweight="bold", color=HEX_INK_PRIMARY)
    ax.set_ylabel("留存 / 达标率 (%)", fontsize=10.2, fontweight="bold", color=HEX_INK_SECONDARY)
    ax.set_ylim(0, 96)
    ax.set_title(
        "真实 LegalBench-RAG GPU 压缩对比（仅保留 45% 字符，RTX 5080）",
        fontsize=11.4,
        fontweight="bold",
        color=HEX_INK_PRIMARY,
        pad=14,
    )
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.15), fontsize=9.0, columnspacing=1.8)
    fig.tight_layout()
    fig1 = FIG_DIR / "fig1_legalbench_gpu_compression.png"
    fig.savefig(fig1, bbox_inches="tight", facecolor=HEX_SURFACE)
    plt.close(fig)

    # --- Fig 2: Stage A Chunking Quality (Standalone Spacious Plot) ---
    ch_rows = {r["name"]: r["metrics"] for r in data["stage_a_legalbench_chunking"]}
    ch_names = ["FixedChar\n固定字数切分", "SymSemantic\n对称滑窗切分", "AMRF (LP)\n本方案（Ours）"]
    ch_keys = ["FixedChar(360)", "SymSemantic(buf=1,p=80)", "AMRF(LP,aniso=True,ms=True)"]
    integ = [ch_rows[k]["Span_Integrity_Rate"] * 100.0 for k in ch_keys]
    f1s = [ch_rows[k]["Boundary_F1"] * 100.0 for k in ch_keys]

    fig, ax = plt.subplots(figsize=(7.4, 4.55), dpi=240)
    fig.patch.set_facecolor(HEX_SURFACE)
    _style_axis(ax)

    x1 = np.arange(len(ch_names))
    b1 = ax.bar(x1 - 0.19, integ, width=0.34, color=HEX_BLUE, edgecolor=HEX_SURFACE, linewidth=1.1, label="条款跨度完整率 (%) ↑", zorder=3)
    b2 = ax.bar(x1 + 0.19, f1s, width=0.34, color=HEX_GREEN, edgecolor=HEX_SURFACE, linewidth=1.1, label="严格边界 F1 (%) ↑", zorder=3)
    for bars in (b1, b2):
        for b in bars:
            v = b.get_height()
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 2.0,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=9.6,
                fontweight="bold",
                color=HEX_INK_PRIMARY,
            )
    ax.set_xticks(x1)
    ax.set_xticklabels(ch_names, fontsize=10.4, fontweight="bold", color=HEX_INK_PRIMARY)
    ax.set_ylabel("切分质量指标 (%)", fontsize=10.2, fontweight="bold", color=HEX_INK_SECONDARY)
    ax.set_ylim(0, 96)
    ax.set_title("Stage A：LegalBench-RAG 切分质量对比（BGE-base · RTX 5080）", fontsize=11.4, fontweight="bold", color=HEX_INK_PRIMARY, pad=14)
    ax.legend(frameon=False, loc="upper left", fontsize=9.6)
    fig.tight_layout()
    fig2 = FIG_DIR / "fig2_stage_a_chunking.png"
    fig.savefig(fig2, bbox_inches="tight", facecolor=HEX_SURFACE)
    plt.close(fig)

    # --- Fig 3: Stage C End-to-End Qwen3-4B Accuracy & PFR (Standalone Spacious Plot) ---
    pfr_rows = {r["name"]: r for r in data["stage_c_contractnli_pfr_audit"]}
    p_items = [
        ("NoComp\n全量不压缩\n(142ms)", "NoCompression"),
        ("AbsEnt\n绝对熵\n(88ms)", "AbsEntropy-Qwen0.5B(r=0.45)"),
        ("IsoMI\n孤立互信息\n(86ms)", "IsolatedMI-Qwen0.5B(r=0.45)"),
        ("ScopeRF\n本方案独立\n(85ms)", "ScopeRF-MIC-Qwen0.5B(r=0.45)"),
        ("Provence\nICLR 2025\n(84ms)", "Provence-ICLR25(r=0.45)"),
        ("Prov+SRF*\n固定偏置版\n(87ms)", "Provence+ScopeRF(r=0.45)"),
    ]
    accs = [pfr_rows[k]["NLI_Accuracy"] * 100.0 for _, k in p_items]
    pfrs = [pfr_rows[k]["Polarity_Flip_Rate"] * 100.0 for _, k in p_items]

    fig, ax = plt.subplots(figsize=(7.6, 4.55), dpi=240)
    fig.patch.set_facecolor(HEX_SURFACE)
    _style_axis(ax)

    x2 = np.arange(len(p_items))
    b3 = ax.bar(x2 - 0.18, accs, width=0.33, color=HEX_BLUE, edgecolor=HEX_SURFACE, linewidth=1.0, label="Qwen3-4B 裁判准确率 (%) ↑", zorder=3)
    b4 = ax.bar(x2 + 0.18, pfrs, width=0.33, color=HEX_RED, edgecolor=HEX_SURFACE, linewidth=1.0, label="压缩致极性反转率 PFR (%) ↓", zorder=3)
    for bars in (b3, b4):
        for b in bars:
            v = b.get_height()
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 1.6,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=HEX_INK_PRIMARY,
            )
    ax.set_xticks(x2)
    ax.set_xticklabels([n for n, _ in p_items], fontsize=8.8, fontweight="bold", color=HEX_INK_PRIMARY)
    ax.set_ylabel("准确率 / 反转率 (%)", fontsize=10.2, fontweight="bold", color=HEX_INK_SECONDARY)
    ax.set_ylim(0, 82)
    ax.set_title("Stage C：ContractNLI 端到端 Qwen3-4B 精度与反转率审计（*含反思边界）", fontsize=10.8, fontweight="bold", color=HEX_INK_PRIMARY, pad=14)
    ax.legend(frameon=False, loc="upper right", ncol=2, fontsize=9.0)
    fig.tight_layout()
    fig3 = FIG_DIR / "fig3_stage_c_pfr_audit.png"
    fig.savefig(fig3, bbox_inches="tight", facecolor=HEX_SURFACE)
    plt.close(fig)

    return fig1, fig2, fig3


# ==============================================================================
# 模块三：Gemini 视觉原语辅助组件（极简低密度、高留白、零 emoji）
# ==============================================================================
def _set_canvas(slide, color: RGBColor = C_CANVAS) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_pill(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    fill_rgb: RGBColor = C_PILL_BLUE,
    text_rgb: RGBColor = C_BLUE,
    font_size: float = 10.0,
    border_rgb: RGBColor | None = None,
    align=PP_ALIGN.CENTER,
):
    pill = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    pill.adjustments[0] = 0.5
    pill.fill.solid()
    pill.fill.fore_color.rgb = fill_rgb
    if border_rgb is not None:
        pill.line.color.rgb = border_rgb
        pill.line.width = Pt(0.9)
    else:
        pill.line.fill.background()

    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.name = FONT_MAIN
    p.font.size = Pt(font_size)
    p.font.bold = True
    p.font.color.rgb = text_rgb
    return pill


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_rgb: RGBColor = C_SURFACE,
    border_rgb: RGBColor = C_BORDER,
    accent_rgb: RGBColor | None = None,
    radius: float = 0.06,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = radius
    card.fill.solid()
    card.fill.fore_color.rgb = fill_rgb
    card.line.color.rgb = border_rgb
    card.line.width = Pt(1.0)
    if accent_rgb is not None:
        rail = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left + 0.16),
            Inches(top + 0.24),
            Inches(0.06),
            Inches(height - 0.48),
        )
        rail.adjustments[0] = 0.5
        rail.fill.solid()
        rail.fill.fore_color.rgb = accent_rgb
        rail.line.fill.background()
    return card


def _add_header(slide, pill_text: str, claim_title: str, page_num: int) -> None:
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.055))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C_BLUE
    top_bar.line.fill.background()

    pill_w = max(2.4, min(4.6, len(pill_text) * 0.108 + 0.48))
    _add_pill(slide, 0.65, 0.28, pill_w, 0.32, pill_text, fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.8)

    tb_title = slide.shapes.add_textbox(Inches(0.65), Inches(0.68), Inches(12.03), Inches(0.58))
    tf = tb_title.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = claim_title
    p.font.name = FONT_MAIN
    p.font.size = Pt(22.5)
    p.font.bold = True
    p.font.color.rgb = C_INK

    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.30), Inches(12.03), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = C_BORDER
    div.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.06), Inches(9.6), Inches(0.28))
    pf = ft.text_frame.paragraphs[0]
    pf.text = "ScopeRF-RAG · 项目概览 · 核心问题 · 机制拆解 · 实证结论 · 诚实反思"
    pf.font.name = FONT_MAIN
    pf.font.size = Pt(9.2)
    pf.font.color.rgb = C_INK_MUTED

    _add_pill(
        slide,
        11.88,
        7.03,
        0.80,
        0.28,
        f"{page_num} / {TOTAL_SLIDES}",
        fill_rgb=C_SURFACE,
        text_rgb=C_INK_MUTED,
        font_size=9.0,
        border_rgb=C_BORDER,
    )


def _add_text_block(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    title_color: RGBColor = C_INK,
    title_size: float = 16.0,
    body_size: float = 13.8,
    space_after: float = 9.0,
    bullet_prefix: str = "•  ",
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_MAIN
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(9)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"{bullet_prefix}{b}"
        p.font.name = FONT_MAIN
        p.font.size = Pt(body_size)
        p.font.color.rgb = C_INK_SUB
        p.space_after = Pt(space_after)


def _add_single_para(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: float = 14.0,
    bold: bool = False,
    color: RGBColor = C_INK,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_MAIN,
    valign=MSO_ANCHOR.TOP,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.name = font_name
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color


def _add_kpi_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    metric_value: str,
    metric_title: str,
    metric_desc: str,
    accent_color: RGBColor,
    soft_bg: RGBColor = C_SURFACE,
    border_col: RGBColor = C_BORDER,
) -> None:
    _add_card(slide, left, top, width, height, fill_rgb=soft_bg, border_rgb=border_col)
    _add_single_para(slide, left + 0.24, top + 0.16, width - 0.48, 0.56, metric_value, size=26.0, bold=True, color=accent_color)
    _add_single_para(slide, left + 0.24, top + 0.72, width - 0.48, 0.34, metric_title, size=13.5, bold=True, color=C_INK)
    _add_single_para(slide, left + 0.24, top + 1.06, width - 0.48, height - 1.18, metric_desc, size=11.6, bold=False, color=C_INK_SUB)


def _add_callout_banner(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    pill_label: str,
    text: str,
    bg_rgb: RGBColor = C_PILL_BLUE,
    border_rgb: RGBColor = C_BORDER_BLUE,
    accent_rgb: RGBColor = C_BLUE,
) -> None:
    _add_card(slide, left, top, width, height, fill_rgb=bg_rgb, border_rgb=border_rgb, radius=0.14)
    pw = max(1.8, min(2.9, len(pill_label) * 0.11 + 0.4))
    _add_pill(slide, left + 0.22, top + (height - 0.32) / 2, pw, 0.32, pill_label, fill_rgb=C_SURFACE, text_rgb=accent_rgb, font_size=9.5, border_rgb=border_rgb)
    _add_single_para(
        slide,
        left + pw + 0.40,
        top + 0.08,
        width - pw - 0.62,
        height - 0.16,
        text,
        size=13.2,
        bold=True,
        color=C_INK,
        valign=MSO_ANCHOR.MIDDLE,
    )


# ==============================================================================
# 模块四：13 页低密度、零基础易懂的 Gemini 演示主流程
# ==============================================================================
def build_ppt(data: dict, fig1: Path, fig2: Path, fig3: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ==================================================================
    # Slide 1: 项目概览 (Cover · Gemini Light Shell + Floating Prompt Pill)
    # ==================================================================
    s1 = prs.slides.add_slide(blank)
    _set_canvas(s1)
    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C_BLUE
    top_bar.line.fill.background()

    _add_pill(s1, 0.78, 0.62, 3.85, 0.36, "PROJECT OVERVIEW · SCOPERF-RAG", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=10.2)
    _add_single_para(s1, 0.78, 1.18, 11.8, 0.90, "ScopeRF-RAG", size=48.0, bold=True, color=C_INK)
    _add_single_para(
        s1,
        0.78,
        2.06,
        11.8,
        0.60,
        "让大模型读法律合同时“既大幅省字数，又绝不反转法律结论”",
        size=22.0,
        bold=True,
        color=C_BLUE,
    )

    # Signature Gemini Floating Prompt Pill
    prompt = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.78), Inches(3.04), Inches(11.77), Inches(0.92))
    prompt.adjustments[0] = 0.5
    prompt.fill.solid()
    prompt.fill.fore_color.rgb = C_SURFACE
    prompt.line.color.rgb = C_BORDER_BLUE
    prompt.line.width = Pt(1.3)

    spark = s1.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(1.08), Inches(3.33), Inches(0.34), Inches(0.34))
    spark.fill.solid()
    spark.fill.fore_color.rgb = C_BLUE
    spark.line.fill.background()

    _add_single_para(
        s1,
        1.58,
        3.16,
        9.45,
        0.68,
        "核心命题：为什么删掉一半合同文字后，AI 常把“禁止”答成“允许”？如何用统一方案根治？",
        size=15.0,
        bold=True,
        color=C_INK,
        valign=MSO_ANCHOR.MIDDLE,
    )
    _add_pill(s1, 11.20, 3.27, 1.12, 0.46, "开始解读", fill_rgb=C_BLUE, text_rgb=C_SURFACE, font_size=10.8)

    # 3 Spacious Minimalist Overview Cards
    c1_specs = [
        ("SCENE · 做什么", C_BLUE, C_PILL_BLUE, "高约束法律合规问答", "聚焦商业合同、保密协议与合规条款，在大幅压缩篇幅时严守条款真值。"),
        ("METHOD · 怎么做", C_GREEN, C_GREEN_SOFT, "共享“条款关系网”", "入库切分时画出父子与但书边，推理压缩时整包保护，且可零训练外挂 Provence。"),
        ("RESULT · 效果如何", C_AMBER, C_AMBER_SOFT, "RTX 5080 单卡实证", "但书留存翻 2 倍、作用域安全翻 4 倍、端到端裁判提速 1.69×，并诚实暴露边界。"),
    ]
    for i, (tag, col, pbg, title, desc) in enumerate(c1_specs):
        x = 0.78 + i * 4.02
        _add_card(s1, x, 4.44, 3.74, 2.22, fill_rgb=C_SURFACE, border_rgb=C_BORDER)
        _add_pill(s1, x + 0.24, 4.66, 2.05, 0.30, tag, fill_rgb=pbg, text_rgb=col, font_size=9.5)
        _add_single_para(s1, x + 0.24, 5.10, 3.26, 0.42, title, size=15.5, bold=True, color=C_INK)
        _add_single_para(s1, x + 0.24, 5.56, 3.26, 0.96, desc, size=12.6, color=C_INK_SUB)

    _add_single_para(
        s1,
        0.78,
        7.00,
        11.8,
        0.30,
        "全篇脉络：背景科普（P2）→ 核心痛点（P3–P4）→ 统一方案与算法拆解（P5–P9）→ 实证结论（P10–P12）→ 反思与展望（P13）",
        size=9.8,
        color=C_INK_MUTED,
    )

    # ==================================================================
    # Slide 2: 零基础科普 — 什么是 RAG？(BACKGROUND 101)
    # ==================================================================
    s2 = prs.slides.add_slide(blank)
    _set_canvas(s2)
    _add_header(s2, "01 · BACKGROUND 101", "零基础秒懂：大模型做合同问答，本质是一场“开卷考试”的 4 个步骤", 2)

    steps = [
        ("01", "文档切分", "把厚合同撕成小卡片", "整份合同动辄上万字，必须先拆成主题独立的小段落，才能建索引。", C_BLUE, C_PILL_BLUE),
        ("02", "混合检索", "按题目翻出相关卡片", "用户一提问，系统从成千上万张卡片里捞出最相关的前 3–5 张。", C_INK_MUTED, C_SUBTLE),
        ("03", "上下文压缩", "考前划重点、删废话", "把捞出的卡片再裁掉一半冗余文字，让大模型读得更省钱、更快、更聚焦。", C_BLUE, C_PILL_BLUE),
        ("04", "大模型作答", "看重点写出最终结论", "大模型只根据压缩后的重点段落，给出“允许 / 禁止 / 有条件”判断。", C_GREEN, C_GREEN_SOFT),
    ]
    for i, (num, st_name, metaphor, desc, col, pbg) in enumerate(steps):
        x = 0.65 + i * 3.07
        highlight = i in (0, 2)
        _add_card(
            s2,
            x,
            1.72,
            2.80,
            3.86,
            fill_rgb=C_SURFACE,
            border_rgb=C_BORDER_BLUE if highlight else C_BORDER,
        )
        # Circular step number badge
        circ = s2.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.24), Inches(1.96), Inches(0.54), Inches(0.54))
        circ.fill.solid()
        circ.fill.fore_color.rgb = col
        circ.line.fill.background()
        tfc = circ.text_frame
        tfc.vertical_anchor = MSO_ANCHOR.MIDDLE
        pc = tfc.paragraphs[0]
        pc.alignment = PP_ALIGN.CENTER
        pc.text = num
        pc.font.name = FONT_MAIN
        pc.font.size = Pt(14)
        pc.font.bold = True
        pc.font.color.rgb = C_SURFACE

        if highlight:
            _add_pill(s2, x + 0.92, 2.08, 1.62, 0.30, "本项目核心阵地", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.2)

        _add_single_para(s2, x + 0.24, 2.74, 2.34, 0.42, st_name, size=17.0, bold=True, color=C_INK)
        _add_pill(s2, x + 0.24, 3.24, 2.32, 0.34, metaphor, fill_rgb=pbg, text_rgb=col if col != C_INK_MUTED else C_INK_SUB, font_size=10.2)
        _add_single_para(s2, x + 0.24, 3.78, 2.34, 1.56, desc, size=12.8, color=C_INK_SUB)

        if i < 3:
            arr = s2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.86), Inches(3.48), Inches(0.16), Inches(0.32))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_BORDER_BLUE
            arr.line.fill.background()

    _add_callout_banner(
        s2,
        0.65,
        5.88,
        12.03,
        0.88,
        "KEY QUESTION",
        "问题出在哪里？现有系统把第 1 步（撕卡片）和第 3 步（划重点）做成两座孤岛——卡片撕坏了、重点划偏了，第 4 步就会答反！",
        bg_rgb=C_PILL_BLUE,
        border_rgb=C_BORDER_BLUE,
        accent_rgb=C_BLUE,
    )

    # ==================================================================
    # Slide 3: 核心问题 — 什么是“静默作用域破坏”？(CORE PROBLEM)
    # ==================================================================
    s3 = prs.slides.add_slide(blank)
    _set_canvas(s3)
    _add_header(s3, "02 · CORE PROBLEM", "核心痛点：删掉短短一句“但书”，AI 回答照样流畅，结论却 180° 反转", 3)

    # Left: Simplified 4-block legal clause model
    _add_card(s3, 0.65, 1.58, 5.55, 5.18, fill_rgb=C_SURFACE, border_rgb=C_BORDER)
    _add_pill(s3, 0.92, 1.80, 2.85, 0.30, "SIMPLIFIED MODEL · 四块积木", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.5)
    _add_single_para(s3, 0.92, 2.22, 5.00, 0.42, "一条法律条款的真值，由 4 块积木共同决定", size=15.5, bold=True, color=C_INK)

    blocks = [
        ("1. 上位条款头", "划定适用范围（如：Section 4.1 提前解约）", C_PILL_BLUE, C_BLUE),
        ("2. 主干权利 / 义务", "规定通常能做什么（如：提前 60 天通知可解约）", C_SUBTLE, C_INK),
        ("3. 但书 / 例外刹车片", "反转前句效力（如：Provided, however 锁定期禁解约）", C_RED_SOFT, C_RED),
        ("4. 数值期限与否定词", "精确红线（如：12 个月内、不得 / shall not）", C_AMBER_SOFT, C_AMBER),
    ]
    for idx, (b_title, b_desc, bg, fg) in enumerate(blocks):
        y = 2.82 + idx * 0.92
        _add_card(s3, 0.92, y, 5.00, 0.78, fill_rgb=bg, border_rgb=C_BORDER, radius=0.14)
        _add_single_para(s3, 1.12, y + 0.10, 4.60, 0.28, b_title, size=13.2, bold=True, color=fg)
        _add_single_para(s3, 1.12, y + 0.40, 4.60, 0.30, b_desc, size=11.6, color=C_INK_SUB)

    # Right: Concrete Failure Instance (3 clean steps)
    _add_card(s3, 6.48, 1.58, 6.20, 5.18, fill_rgb=C_RED_SOFT, border_rgb=C_BORDER_RED)
    _add_pill(s3, 6.76, 1.80, 3.10, 0.30, "REAL FAILURE · 静默作用域破坏", fill_rgb=C_SURFACE, text_rgb=C_RED, font_size=9.5, border_rgb=C_BORDER_RED)
    _add_single_para(s3, 6.76, 2.22, 5.65, 0.44, "真实翻车案例：Section 4.1 合同提前解约", size=16.0, bold=True, color=C_RED)

    case_cards = [
        ("用户提问", "合同生效才第 6 个月，我方能否提前 60 天通知无故解约？", C_SURFACE, C_INK),
        ("压缩器留下主句（语法完全通顺）", "Either Party may terminate ... with 60 calendar days prior written notice.", C_SURFACE, C_INK_SUB),
        ("压缩器悄悄删掉但书（刹车片丢失！）", "[已删除] Provided, however, NOT during the initial 12-month Lock-in Period.", C_SURFACE, C_RED),
        ("下游 LLM 输出灾难性反转结论", "AI 自信回答：可以解约！  （真实法律效力：第 6 个月绝对禁止解约！）", C_RED, C_SURFACE),
    ]
    for idx, (lbl, txt, bg, fg) in enumerate(case_cards):
        y = 2.82 + idx * 0.92
        _add_card(s3, 6.76, y, 5.64, 0.78, fill_rgb=bg, border_rgb=C_BORDER_RED, radius=0.14)
        is_dark = bg == C_RED
        _add_single_para(s3, 6.96, y + 0.08, 5.24, 0.26, lbl, size=11.2, bold=True, color=C_SURFACE if is_dark else C_RED)
        _add_single_para(s3, 6.96, y + 0.36, 5.24, 0.36, txt, size=12.0, bold=is_dark, color=fg)

    # ==================================================================
    # Slide 4: 为什么现有前沿方法都会失效？(WHY SOTA FAILS)
    # ==================================================================
    s4 = prs.slides.add_slide(blank)
    _set_canvas(s4)
    _add_header(s4, "03 · WHY SOTA FAILS", "为什么 2024–2026 主流切分与压缩方案都会踩坑？两座孤岛互不通信", 4)

    # Left card: Chunking failure
    _add_card(s4, 0.65, 1.58, 5.85, 4.05, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_RED)
    _add_pill(s4, 1.00, 1.82, 2.35, 0.30, "ISLAND 1 · 切分侧盲区", fill_rgb=C_RED_SOFT, text_rgb=C_RED, font_size=9.5)
    _add_text_block(
        s4,
        1.00,
        2.28,
        5.22,
        2.15,
        "切分时把条款“切碎”或“串味”",
        [
            "固定字数切分：机械按字数下刀，常常把主句和但书一刀劈成两张卡片。",
            "对称滑窗切分：把前后 3 句混在一起算语义，遇新标题时把上一条尾句“串味”进来，且按 80% 死分位数乱切。",
        ],
        title_color=C_INK,
        title_size=15.8,
        body_size=13.4,
        space_after=10.0,
    )
    _add_card(s4, 1.00, 4.62, 5.22, 0.78, fill_rgb=C_RED_SOFT, border_rgb=C_BORDER_RED, radius=0.14)
    _add_single_para(
        s4, 1.18, 4.70, 4.86, 0.62, "RTX 5080 实测：固定切分条款完整率仅 11.9%；对称滑窗跨界污染 3.9% 且耗时 11.75s", size=12.4, bold=True, color=C_RED, valign=MSO_ANCHOR.MIDDLE
    )

    # Right card: Compression failure
    _add_card(s4, 6.83, 1.58, 5.85, 4.05, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_AMBER)
    _add_pill(s4, 7.18, 1.82, 2.35, 0.30, "ISLAND 2 · 压缩侧盲区", fill_rgb=C_AMBER_SOFT, text_rgb=C_AMBER, font_size=9.5)
    _add_text_block(
        s4,
        7.18,
        2.28,
        5.22,
        2.15,
        "压缩时只看“单句表面相似度”",
        [
            "LLMLingua-2、IsolatedMI 及 ICLR 2025 Provence 均逐句独立打分。",
            "父条款头和短但书（如“但 12 个月内除外”）字数少、缺主语，与问题字面重合低，在 55% 压缩压力下最先被牺牲。",
        ],
        title_color=C_INK,
        title_size=15.8,
        body_size=13.4,
        space_after=10.0,
    )
    _add_card(s4, 7.18, 4.62, 5.22, 0.78, fill_rgb=C_AMBER_SOFT, border_rgb=C_BORDER_AMBER, radius=0.14)
    _add_single_para(
        s4, 7.36, 4.70, 4.86, 0.62, "RTX 5080 实测：Provence 单独压缩 56% 时，但书留存跌至 40.0%，作用域安全仅 7.1%", size=12.4, bold=True, color=C_AMBER, valign=MSO_ANCHOR.MIDDLE
    )

    _add_callout_banner(
        s4,
        0.65,
        5.90,
        12.03,
        0.86,
        "CORE INSIGHT",
        "破局关键：别再让切分器切完就丢弃结构信息——必须把入库时识别出的“条款关系网”显式交给下游压缩器！",
        bg_rgb=C_PILL_BLUE,
        border_rgb=C_BORDER_BLUE,
        accent_rgb=C_BLUE,
    )

    # ==================================================================
    # Slide 5: 核心方案总览 (UNIFIED SOLUTION)
    # ==================================================================
    s5 = prs.slides.add_slide(blank)
    _set_canvas(s5)
    _add_header(s5, "04 · UNIFIED SOLUTION", "核心方案：用一张“局部感受野作用域图”把切分与压缩焊成闭环", 5)

    flow_cards = [
        (
            "STEP 1 · 入库期切分",
            "AMRF-Chunker",
            C_BLUE,
            C_PILL_BLUE,
            C_BORDER_BLUE,
            [
                "识别章节标题与但书角色",
                "不跨标题串味，不劈开但书",
                "单次向量编码，提速 4.76×",
            ],
        ),
        (
            "BRIDGE · 统一桥梁",
            "显式作用域关系网",
            C_GREEN,
            C_GREEN_SOFT,
            C_BORDER_GREEN,
            [
                "边 1（parent_of）：谁管辖谁",
                "边 2（proviso_of）：谁限制谁",
                "随文本块持久化存入检索库",
            ],
        ),
        (
            "STEP 2 · 推理期压缩",
            "ScopeRF-MIC / 外挂",
            C_BLUE_DARK,
            C_PILL_BLUE,
            C_BORDER,
            [
                "拼上父标题联合算价值",
                "选中主句时原子拉入父头+但书",
                "可免训练直接外挂 Provence",
            ],
        ),
    ]
    for i, (tag, title, col, pbg, bcol, items) in enumerate(flow_cards):
        x = 0.65 + i * 4.12
        _add_card(s5, x, 1.66, 3.78, 3.82, fill_rgb=C_SURFACE, border_rgb=bcol)
        _add_pill(s5, x + 0.24, 1.90, 2.35, 0.30, tag, fill_rgb=pbg, text_rgb=col, font_size=9.5)
        _add_text_block(
            s5, x + 0.24, 2.42, 3.30, 2.86, title, items, title_color=col, title_size=16.5, body_size=13.5, space_after=11.0
        )
        if i < 2:
            arr = s5.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.84), Inches(3.38), Inches(0.22), Inches(0.38))
            arr.fill.solid()
            arr.fill.fore_color.rgb = col
            arr.line.fill.background()

    _add_callout_banner(
        s5,
        0.65,
        5.82,
        12.03,
        0.92,
        "ORTHOGONAL VALUE",
        "与国际前沿的正交互补：Late Chunking 打通“切分→向量”，Provence 打通“重排→剪枝”，本方案首次打通“切分结构→压缩闭合”。",
        bg_rgb=C_GREEN_SOFT,
        border_rgb=C_BORDER_GREEN,
        accent_rgb=C_GREEN,
    )

    # ==================================================================
    # Slide 6: 核心方案 I (直觉篇 — AMRF 简化心智模型)
    # ==================================================================
    s6 = prs.slides.add_slide(blank)
    _set_canvas(s6)
    _add_header(s6, "05 · MECHANISM I · INTUITION", "算法一（直觉）：像老练法务助理一样“见新章止步、见但书别回形针”", 6)

    # Top visual contrast: Baseline vs AMRF (drawn with clean native geometry)
    _add_card(s6, 0.65, 1.56, 12.03, 1.72, fill_rgb=C_RED_SOFT, border_rgb=C_BORDER_RED)
    _add_pill(s6, 0.90, 1.74, 2.75, 0.28, "TRADITIONAL · 对称滑窗缺陷", fill_rgb=C_SURFACE, text_rgb=C_RED, font_size=9.3, border_rgb=C_BORDER_RED)
    _add_single_para(s6, 3.85, 1.76, 8.50, 0.28, "相邻窗口共享 2 句话 → 跨越新标题时左右混味（污染 3.9%），每句重复编码 3 遍", size=12.6, bold=True, color=C_RED)

    # Draw 4 sentence boxes + overlapping red bracket
    sent_labels_old = ["4.1 尾句", "Section 4.2 标题", "4.2 主干句", "Provided 但书"]
    for idx, sl in enumerate(sent_labels_old):
        sx = 0.92 + idx * 2.86
        _add_card(s6, sx, 2.24, 2.52, 0.78, fill_rgb=C_SURFACE, border_rgb=C_BORDER_RED, radius=0.14)
        _add_single_para(s6, sx + 0.12, 2.38, 2.28, 0.50, sl, size=12.6, bold=True, color=C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    _add_pill(s6, 3.30, 2.94, 2.65, 0.26, "混在一起算向量（串味！）", fill_rgb=C_RED, text_rgb=C_SURFACE, font_size=9.0)
    _add_pill(s6, 8.95, 2.94, 2.55, 0.26, "80% 分位硬切（劈开！）", fill_rgb=C_RED, text_rgb=C_SURFACE, font_size=9.0)

    # Middle visual: AMRF Asymmetric Gated Receptive Field
    _add_card(s6, 0.65, 3.48, 12.03, 1.84, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE)
    _add_pill(s6, 0.90, 3.66, 2.95, 0.28, "OUR AMRF · 非对称门控感受野", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.3)
    _add_single_para(s6, 4.05, 3.68, 8.35, 0.28, "左右窗口严格不重叠：遇新标题立起“止回阀”，遇但书扣上“强力回形针”", size=12.6, bold=True, color=C_BLUE)

    for idx, sl in enumerate(sent_labels_old):
        sx = 0.92 + idx * 2.86
        bg = C_GREEN_SOFT if idx >= 2 else (C_PILL_BLUE if idx == 1 else C_SUBTLE)
        bc = C_BORDER_GREEN if idx >= 2 else (C_BORDER_BLUE if idx == 1 else C_BORDER)
        _add_card(s6, sx, 4.18, 2.52, 0.80, fill_rgb=bg, border_rgb=bc, radius=0.14)
        _add_single_para(s6, sx + 0.12, 4.32, 2.28, 0.52, sl, size=12.6, bold=True, color=C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Wall between idx 0 and 1
    wall = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.57), Inches(4.12), Inches(0.08), Inches(0.92))
    wall.fill.solid()
    wall.fill.fore_color.rgb = C_BLUE
    wall.line.fill.background()
    _add_pill(s6, 2.88, 5.00, 1.50, 0.25, "硬截断不串味", fill_rgb=C_BLUE, text_rgb=C_SURFACE, font_size=8.8)

    # Binding link between idx 2 and 3
    link = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.12), Inches(4.48), Inches(0.46), Inches(0.18))
    link.adjustments[0] = 0.5
    link.fill.solid()
    link.fill.fore_color.rgb = C_GREEN
    link.line.fill.background()
    _add_pill(s6, 8.35, 5.00, 2.00, 0.25, "回形针强绑定但书", fill_rgb=C_GREEN, text_rgb=C_SURFACE, font_size=8.8)

    # Bottom 2 crisp intuition strips
    _add_card(s6, 0.65, 5.56, 5.88, 1.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_BLUE)
    _add_text_block(
        s6, 0.98, 5.70, 5.34, 0.98,
        "微 (r=1) + 宏 (r=3) 双尺度望远镜",
        ["既盯紧相邻两句突转，又看前后三句大局，不被偶发过渡句骗切。"],
        title_color=C_BLUE, title_size=13.5, body_size=12.2, space_after=2.0, bullet_prefix="",
    )

    _add_card(s6, 6.80, 5.56, 5.88, 1.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_GREEN)
    _add_text_block(
        s6, 7.13, 5.70, 5.34, 0.98,
        "O(N) Late-Pooling 单次编码提速 4.76×",
        ["每句话只过 1 遍神经网络，在向量空间轻量加权合成感受野。"],
        title_color=C_GREEN, title_size=13.5, body_size=12.2, space_after=2.0, bullet_prefix="",
    )

    # ==================================================================
    # Slide 7: 核心方案 I (机制与手算 — 边界能量一看就懂)
    # ==================================================================
    s7 = prs.slides.add_slide(blank)
    _set_canvas(s7)
    _add_header(s7, "06 · MECHANISM I · FORMULA", "算法一（公式与手算）：3 项加减决定“切不切”，两组真实合同秒算验证", 7)

    # Top simplified formula tray with plain-Chinese annotations
    _add_card(s7, 0.65, 1.56, 12.03, 1.72, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE)
    _add_pill(s7, 0.92, 1.74, 2.85, 0.28, "PLAIN FORMULA · 一句大白话公式", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.5)
    _add_single_para(
        s7,
        0.92,
        2.14,
        11.50,
        0.44,
        "裂痕强度 E(i)  =  0.60·微差异 + 0.40·宏差异  +  0.45·新标题加分  −  0.35·但书胶水扣分",
        size=16.0,
        bold=True,
        color=C_BLUE_DARK,
    )
    _add_single_para(
        s7,
        0.92,
        2.68,
        11.50,
        0.42,
        "动态切分红线 τ = max(0.38, 中位数 + 1.15 × 抗异常波动 MAD)   |   裂痕强度 > 红线就切，否则保持完整",
        size=13.2,
        color=C_INK_SUB,
    )

    # Middle 2 contrasting numerical hand-calculations
    _add_card(s7, 0.65, 3.54, 5.86, 2.22, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE, accent_rgb=C_BLUE)
    _add_pill(s7, 0.98, 3.74, 2.95, 0.28, "CASE A · 新条款起始（该切）", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.3)
    _add_text_block(
        s7,
        0.98,
        4.14,
        5.30,
        1.48,
        "Section 4.1 尾句  →  Section 4.2 标题",
        [
            "代入：语义差异 0.48 + 新标题加分 0.405 − 0 = 0.885",
            "判决：0.885 > 红线 0.42  →  干脆切开，零串味！",
        ],
        title_color=C_INK,
        title_size=14.5,
        body_size=13.0,
        space_after=8.0,
    )

    _add_card(s7, 6.82, 3.54, 5.86, 2.22, fill_rgb=C_GREEN_SOFT, border_rgb=C_BORDER_GREEN)
    _add_pill(s7, 7.08, 3.74, 3.15, 0.28, "CASE B · 主句接但书（绝不能切）", fill_rgb=C_SURFACE, text_rgb=C_GREEN, font_size=9.3, border_rgb=C_BORDER_GREEN)
    _add_text_block(
        s7,
        7.08,
        4.14,
        5.36,
        1.48,
        "提前 60 天解约主句  →  Provided, however 但书",
        [
            "代入：语义差异 0.36 + 0 − 胶水扣分 0.473 = −0.113",
            "判决：−0.113 < 红线 0.42  →  牢牢粘连，并记下 proviso_of 边！",
        ],
        title_color=C_GREEN,
        title_size=14.5,
        body_size=13.0,
        space_after=8.0,
    )

    _add_callout_banner(
        s7,
        0.65,
        5.98,
        12.03,
        0.82,
        "COUNTERFACTUAL",
        "反面推演：若去掉“−0.35·但书胶水”，但书因为包含反义否定词会拉高语义差异，切分器恰好会在但书前面一刀劈断！",
        bg_rgb=C_AMBER_SOFT,
        border_rgb=C_BORDER_AMBER,
        accent_rgb=C_AMBER,
    )

    # ==================================================================
    # Slide 8: 核心方案 II (直觉篇 — 解惑量 + 真空压缩袋模型)
    # ==================================================================
    s8 = prs.slides.add_slide(blank)
    _set_canvas(s8)
    _add_header(s8, "07 · MECHANISM II · INTUITION", "算法二（直觉）：用“解惑量”挑干货，用“真空压缩袋”绑死主句与但书", 8)

    # Left card: Absolute Entropy vs Mutual Information
    _add_card(s8, 0.65, 1.58, 5.85, 5.18, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_AMBER)
    _add_pill(s8, 1.00, 1.82, 2.75, 0.30, "HOW TO SCORE · 怎么判干货？", fill_rgb=C_AMBER_SOFT, text_rgb=C_AMBER, font_size=9.5)
    _add_single_para(s8, 1.00, 2.26, 5.20, 0.42, "为什么不用“绝对熵”，而用“条件互信息”？", size=15.8, bold=True, color=C_INK)

    _add_card(s8, 1.00, 2.86, 5.20, 1.66, fill_rgb=C_RED_SOFT, border_rgb=C_BORDER_RED, radius=0.12)
    _add_text_block(
        s8, 1.20, 3.00, 4.82, 1.40,
        "绝对熵 H(u)：只看句子多“冷僻”",
        [
            "就像挑试卷里最生僻的古诗背下来，但考试根本不考。",
            "沙盒实测：留下一堆无关术语，证据留存暴跌至 23.1%。",
        ],
        title_color=C_RED, title_size=13.8, body_size=12.4, space_after=6.0,
    )

    _add_card(s8, 1.00, 4.74, 5.20, 1.72, fill_rgb=C_GREEN_SOFT, border_rgb=C_BORDER_GREEN, radius=0.12)
    _add_text_block(
        s8, 1.20, 4.88, 4.82, 1.46,
        "条件互信息 I(Q; u) = 原疑惑 − 剩疑惑",
        [
            "直接衡量“读完这句话后，对用户问题消除了多少困惑”。",
            "无关高熵废话的互信息趋近于 0，一眼就被过滤出局。",
        ],
        title_color=C_GREEN, title_size=13.8, body_size=12.4, space_after=6.0,
    )

    # Right card: Parachute / Vacuum Bag Analogy for Atomic Closure
    _add_card(s8, 6.83, 1.58, 5.85, 5.18, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE)
    _add_pill(s8, 7.12, 1.82, 3.05, 0.30, "HOW TO PROTECT · 降落伞真空袋", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.5)
    _add_single_para(s8, 7.12, 2.26, 5.25, 0.42, "双向原子闭包束：绝不拆散救命组合", size=15.8, bold=True, color=C_BLUE)

    _add_single_para(
        s8,
        7.12,
        2.80,
        5.25,
        0.72,
        "孤立删句像给行李减重时，把降落伞“伞包”和“拉环”分开称重，嫌拉环不起眼顺手扔了。",
        size=13.0,
        color=C_INK_SUB,
    )

    # Visual vacuum-bag box containing 3 connected pills
    bag = _add_card(s8, 7.12, 3.68, 5.25, 2.08, fill_rgb=C_PILL_BLUE, border_rgb=C_BLUE, radius=0.14)
    _add_single_para(s8, 7.32, 3.80, 4.85, 0.30, "原子闭包束 A_scope(u)（整体校验预算，同进同退）", size=12.2, bold=True, color=C_BLUE_DARK, align=PP_ALIGN.CENTER)

    bag_items = [
        ("父条款头", "Section 4.1", C_SURFACE, C_BLUE),
        ("主干条款", "60 天可解约", C_SURFACE, C_INK),
        ("绑定但书", "12 月内禁止", C_GREEN_SOFT, C_GREEN),
    ]
    for idx, (bt, bs, bbg, bfg) in enumerate(bag_items):
        bx = 7.30 + idx * 1.66
        _add_card(s8, bx, 4.24, 1.52, 1.24, fill_rgb=bbg, border_rgb=C_BORDER_BLUE, radius=0.14)
        _add_single_para(s8, bx + 0.08, 4.44, 1.36, 0.34, bt, size=12.4, bold=True, color=bfg, align=PP_ALIGN.CENTER)
        _add_single_para(s8, bx + 0.08, 4.84, 1.36, 0.44, bs, size=11.0, color=C_INK_SUB, align=PP_ALIGN.CENTER)

    _add_single_para(
        s8,
        7.12,
        5.96,
        5.25,
        0.62,
        "双向联动：选主句自动拉入父头+但书；先选中但书，也反向拉回主句与父头！",
        size=12.6,
        bold=True,
        color=C_INK,
    )

    # ==================================================================
    # Slide 9: 核心方案 II (机制与外挂 — 联合打分 + 免训练包装 Provence)
    # ==================================================================
    s9 = prs.slides.add_slide(blank)
    _set_canvas(s9)
    _add_header(s9, "08 · MECHANISM II · PLUG-IN", "算法二（机制）：父标题联合打分防漏句，仅增 1.9 ms 免训练赋能 Provence", 9)

    # Left: 3-step scoring & budget optimization
    _add_card(s9, 0.65, 1.58, 6.08, 5.18, fill_rgb=C_SURFACE, border_rgb=C_BORDER, accent_rgb=C_GREEN)
    _add_pill(s9, 0.98, 1.82, 2.75, 0.30, "SCOPERF-MIC · 三步选句闭环", fill_rgb=C_GREEN_SOFT, text_rgb=C_GREEN, font_size=9.5)
    _add_text_block(
        s9,
        0.98,
        2.28,
        5.48,
        2.45,
        "在严苛字数预算内选出最高信息密度组合",
        [
            "1. 拼父标题联合打分：把短但书和父标题拼在一起问 Qwen0.5B，消除“缺主语看不懂”的误判。",
            "2. 子模去冗余惩罚：已选过相似内容就扣分，杜绝车轱辘话占预算。",
            "3. 预算内原子入围：先算整包字数，超预算则优雅降级，并按原文顺序输出。",
        ],
        title_color=C_INK,
        title_size=15.0,
        body_size=13.0,
        space_after=8.0,
    )

    _add_card(s9, 0.98, 4.98, 5.48, 1.50, fill_rgb=C_SUBTLE, border_rgb=C_BORDER, radius=0.12)
    _add_single_para(s9, 1.18, 5.10, 5.10, 0.30, "核心打分公式（单位：bits）", size=11.5, bold=True, color=C_BLUE_DARK)
    _add_single_para(s9, 1.18, 5.44, 5.10, 0.36, "I_RF(Q; u) = 0.45·I(Q; u) + 0.55·I(Q; 父标题 ∪ u)", size=12.4, bold=True, color=C_INK, font_name=FONT_MONO)
    _add_single_para(s9, 1.18, 5.86, 5.10, 0.48, "性价比 Utility = [得分 − 0.25·重复率] / 字数^0.15", size=12.4, color=C_INK_SUB, font_name=FONT_MONO)

    # Right: Plug-in visual pipeline for Provence (ICLR 2025)
    _add_card(s9, 7.00, 1.58, 5.68, 5.18, fill_rgb=C_GREEN_SOFT, border_rgb=C_BORDER_GREEN)
    _add_pill(s9, 7.28, 1.82, 3.05, 0.30, "ZERO-TRAINING PLUG-IN", fill_rgb=C_SURFACE, text_rgb=C_GREEN, font_size=9.5, border_rgb=C_BORDER_GREEN)
    _add_single_para(s9, 7.28, 2.26, 5.12, 0.44, "最大工程亮点：免训练直接外挂 SOTA 剪枝器", size=15.2, bold=True, color=C_GREEN)

    # 3 vertical stacked boxes inside plug-in diagram
    p_steps = [
        ("输入：ICLR 2025 Provence 原生打分", "直接读取 DeBERTa-v3 输出的每句保留概率，不改权重、不重新训练", C_SURFACE, C_INK),
        ("外挂：套上 ScopeRF 双向原子闭包层", "复用入库期 ScopeEdge，选中主句时顺手锁住父条款头与但书", C_SURFACE, C_BLUE),
        ("输出：几乎零延迟换来安全率飙升", "法律沙盒额外耗时仅 +1.9 ms（50.0 → 51.9 ms），安全率 23.1% → 100%", C_BLUE, C_SURFACE),
    ]
    for idx, (pt, pd, pbg, pfg) in enumerate(p_steps):
        py = 2.92 + idx * 1.24
        _add_card(s9, 7.28, py, 5.12, 1.00, fill_rgb=pbg, border_rgb=C_BORDER_GREEN, radius=0.14)
        is_blue = pbg == C_BLUE
        _add_single_para(s9, 7.48, py + 0.12, 4.72, 0.32, pt, size=13.0, bold=True, color=C_SURFACE if is_blue else pfg)
        _add_single_para(s9, 7.48, py + 0.46, 4.72, 0.46, pd, size=11.6, color=C_SURFACE if is_blue else C_INK_SUB)
        if idx < 2:
            darr = s9.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.68), Inches(py + 1.02), Inches(0.32), Inches(0.18))
            darr.fill.solid()
            darr.fill.fore_color.rgb = C_GREEN
            darr.line.fill.background()

    # ==================================================================
    # Slide 10: 结论分析 I — Stage A 切分实测 (RESULTS I)
    # ==================================================================
    s10 = prs.slides.add_slide(blank)
    _set_canvas(s10)
    _add_header(s10, "09 · RESULTS I · STAGE A", "Stage A 实证：AMRF 切分完整率飙至 79.8%，跨界污染归零且提速 4.76×", 10)

    _add_card(s10, 0.65, 1.54, 7.65, 5.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER)
    s10.shapes.add_picture(str(fig2), Inches(0.82), Inches(1.86), width=Inches(7.30))

    _add_kpi_card(
        s10, 8.56, 1.54, 4.12, 1.62,
        "79.8%", "条款跨度完整率（vs 11.9%）",
        "固定切分完整率仅 11.9%，对称滑窗 49.5%；AMRF 严格边界 F1 同步提升近 4 倍（20.5%）。",
        C_BLUE, C_SURFACE, C_BORDER_BLUE,
    )
    _add_kpi_card(
        s10, 8.56, 3.34, 4.12, 1.62,
        "0.0% 污染", "无监督抽提 86 条但书边",
        "单向止回阀彻底根治跨标题串味，并为 Stage B 压缩免费提供 86 条真实但书依赖边。",
        C_GREEN, C_GREEN_SOFT, C_BORDER_GREEN,
    )
    _add_kpi_card(
        s10, 8.56, 5.14, 4.12, 1.64,
        "4.76× 提速", "耗时 2.47s（显存 528.6 MB）",
        "较对称滑窗（11.75s）大幅提速，单卡 RTX 5080 BF16 显存占用极低。",
        C_AMBER, C_SURFACE, C_BORDER,
    )

    # ==================================================================
    # Slide 11: 结论分析 II — Stage B 压缩实测 (RESULTS II)
    # ==================================================================
    s11 = prs.slides.add_slide(blank)
    _set_canvas(s11)
    _add_header(s11, "10 · RESULTS II · STAGE B", "Stage B 实证：叠加 ScopeRF 将 Provence 但书留存翻倍、安全率翻 4 倍", 11)

    _add_card(s11, 0.65, 1.54, 7.65, 5.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER)
    s11.shapes.add_picture(str(fig1), Inches(0.80), Inches(1.84), width=Inches(7.35))

    _add_kpi_card(
        s11, 8.56, 1.54, 4.12, 1.62,
        "2.0× ESR", "但书留存 40.0% → 80.0%",
        "真实 LegalBench-RAG 裁去 56% 文本后，叠加闭包直接把但书留存翻倍，证据留存同步 +7.2%。",
        C_BLUE, C_PILL_BLUE, C_BORDER_BLUE,
    )
    _add_kpi_card(
        s11, 8.56, 3.34, 4.12, 1.62,
        "4.0× Safe", "作用域安全 7.1% → 28.6%",
        "父条款闭合率 SCR 从 39.3% 跃升至 71.4%；独立版相对孤立互信息亦将 SCR 从 21.4% 提至 71.4%。",
        C_GREEN, C_SURFACE, C_BORDER_GREEN,
    )
    _add_kpi_card(
        s11, 8.56, 5.14, 4.12, 1.64,
        "100.0%", "双语法律沙盒全预算闭合",
        "r=30% / 45% / 60% 三档预算下均达 100% 安全（单 Provence 最低仅 23.1%），Stage B 显存仅 2.11 GB。",
        C_INK, C_SURFACE, C_BORDER,
    )

    # ==================================================================
    # Slide 12: 结论分析 III — Stage C 端到端裁判与抢救案例 (RESULTS III)
    # ==================================================================
    s12 = prs.slides.add_slide(blank)
    _set_canvas(s12)
    _add_header(s12, "11 · RESULTS III · STAGE C", "Stage C 实证：Qwen3-4B 降噪提速 1.69×、精度反超全量，真实抢救反转案例", 12)

    _add_card(s12, 0.65, 1.54, 7.65, 5.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER)
    s12.shapes.add_picture(str(fig3), Inches(0.80), Inches(1.86), width=Inches(7.35))

    _add_card(s12, 8.56, 1.54, 4.12, 2.50, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE, accent_rgb=C_BLUE)
    _add_pill(s12, 8.86, 1.72, 2.55, 0.28, "WHY SHORTER IS BETTER", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.0)
    _add_text_block(
        s12,
        8.86,
        2.10,
        3.62,
        1.82,
        "更短反而更准（+6.3% 精度）",
        [
            "裁掉 58% 干扰条文后缓解大模型注意力稀释：准确率 58.3% → 64.6%。",
            "单题裁判耗时 142.4 ms → 84.5 ms（提速 1.69×），反转率较孤立互信息降 25%。",
        ],
        title_color=C_BLUE,
        title_size=13.6,
        body_size=11.6,
        space_after=6.0,
    )

    _add_card(s12, 8.56, 4.24, 4.12, 2.54, fill_rgb=C_GREEN_SOFT, border_rgb=C_BORDER_GREEN)
    _add_pill(s12, 8.80, 4.42, 2.85, 0.28, "RESCUED · cnli_036 / cnli_037", fill_rgb=C_SURFACE, text_rgb=C_GREEN, font_size=9.0, border_rgb=C_BORDER_GREEN)
    _add_text_block(
        s12,
        8.80,
        4.80,
        3.66,
        1.86,
        "ContractNLI 真实抢救案例",
        [
            "孤立互信息误删严格保密限定，致 Qwen3-4B 将“禁止第三方共享/复制”错判为允许。",
            "ScopeRF-MIC 经闭包锁住完整限定作用域，精准输出 contradiction。",
        ],
        title_color=C_GREEN,
        title_size=13.6,
        body_size=11.6,
        space_after=6.0,
    )

    # ==================================================================
    # Slide 13: 诚实反思与 Phase 2 演进路线 (REFLECTION & ROADMAP)
    # ==================================================================
    s13 = prs.slides.add_slide(blank)
    _set_canvas(s13)
    _add_header(s13, "12 · REFLECTION & ROADMAP", "深度反思三大局限：直面外挂负结果，明确 Phase 2 顶会升级抓手", 13)

    # Left column: 2 Honest Reflection Cards
    _add_card(s13, 0.65, 1.54, 6.08, 2.66, fill_rgb=C_RED_SOFT, border_rgb=C_BORDER_RED)
    _add_pill(s13, 0.90, 1.74, 3.25, 0.28, "REFLECTION 1 · CRITICAL NEGATIVE RESULT", fill_rgb=C_SURFACE, text_rgb=C_RED, font_size=9.0, border_rgb=C_BORDER_RED)
    _add_text_block(
        s13,
        0.90,
        2.14,
        5.58,
        1.94,
        "强干扰 NLI 上 Provence+ScopeRF 反转率升至 17.9%（vs 原版 7.1%）",
        [
            "根因：在 [0,1] 概率尺度上直接加了固定偏置（+0.18/+0.14），把无关干扰段里的但书分数人为抬高越线。",
            "解法：改用“主句高置信才激活”的门控乘性加权，彻底杜绝干扰段但书反客为主。",
        ],
        title_color=C_RED,
        title_size=13.8,
        body_size=12.4,
        space_after=7.0,
    )

    _add_card(s13, 0.65, 4.42, 6.08, 2.36, fill_rgb=C_AMBER_SOFT, border_rgb=C_BORDER_AMBER)
    _add_pill(s13, 0.90, 4.62, 3.05, 0.28, "REFLECTION 2 · STRUCTURAL LIMITS", fill_rgb=C_SURFACE, text_rgb=C_AMBER, font_size=9.0, border_rgb=C_BORDER_AMBER)
    _add_text_block(
        s13,
        0.90,
        5.02,
        5.58,
        1.64,
        "规则泛化、混合检索偏差与统计样本量",
        [
            "无编号隐式但书靠纯正则仍有漏检；AMRF+Hybrid 检索（11.7% vs 17.5%）需校正短标题长度归一化。",
            "Stage C 样本量（48 题）将在 Phase 2 扩至全量 ContractNLI 检验统计显著性。",
        ],
        title_color=C_AMBER,
        title_size=13.8,
        body_size=12.4,
        space_after=7.0,
    )

    # Right column: Phase 2 3-Step Trajectory
    _add_card(s13, 7.00, 1.54, 5.68, 5.24, fill_rgb=C_SURFACE, border_rgb=C_BORDER_BLUE, accent_rgb=C_BLUE)
    _add_pill(s13, 7.34, 1.76, 3.15, 0.30, "PHASE 2 · TOP-VENUE ROADMAP", fill_rgb=C_PILL_BLUE, text_rgb=C_BLUE, font_size=9.4)
    _add_single_para(s13, 7.34, 2.22, 5.08, 0.44, "迈向通用顶会成果（ACL / EMNLP / SIGIR）", size=15.6, bold=True, color=C_INK)

    roadmap_items = [
        ("01 · 门控闭包算法升级", "落地置信度门控乘性加权 + 轻量句级角色分类器，同步压低强干扰 NLI 反转率并保住高 ESR。"),
        ("02 · 跨领域条件作用域图", "将法律“条款—但书”抽象为通用条件作用域图，横向评测临床禁忌（MIRAGE）与金融财报（FinanceBench）。"),
        ("03 · 双核心主张开源复现", "独立闭环稳定降污染与 PFR + 免训练外挂赋能 Provence / LLMLingua-2，单卡 16 GB 全程可一键复现。"),
    ]
    for idx, (rt, rd) in enumerate(roadmap_items):
        ry = 2.86 + idx * 1.24
        _add_card(s13, 7.34, ry, 5.06, 1.06, fill_rgb=C_SUBTLE, border_rgb=C_BORDER, radius=0.14)
        _add_single_para(s13, 7.54, ry + 0.12, 4.68, 0.32, rt, size=13.2, bold=True, color=C_BLUE_DARK)
        _add_single_para(s13, 7.54, ry + 0.46, 4.68, 0.52, rd, size=11.6, color=C_INK_SUB)

    # Attach Presenter View speaker notes (verbatim script + concept notes + Q&A) to every slide
    if len(prs.slides) != len(SLIDE_SCRIPTS):
        raise ValueError(f"Slide count ({len(prs.slides)}) does not match SLIDE_SCRIPTS ({len(SLIDE_SCRIPTS)}).")
    for slide_obj, script_obj in zip(prs.slides, SLIDE_SCRIPTS):
        notes_slide = slide_obj.notes_slide
        tf = notes_slide.notes_text_frame
        tf.clear()
        note_text = format_slide_notes_text(script_obj)
        for line_idx, line in enumerate(note_text.splitlines()):
            p = tf.paragraphs[0] if line_idx == 0 else tf.add_paragraph()
            p.text = line
            p.font.name = FONT_MAIN
            p.font.size = Pt(11)

    PPT_OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(PPT_OUT))
    print(f"Saved 13-slide Gemini PPTX (with Presenter Mode notes) to: {PPT_OUT}")
    print(f"Saved 3 standalone charts:\n  {fig1}\n  {fig2}\n  {fig3}")


def main() -> None:
    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    fig1, fig2, fig3 = make_charts(data)
    build_ppt(data, fig1, fig2, fig3)


if __name__ == "__main__":
    main()
