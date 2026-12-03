---
design_system:
  name: "ScopeRF-RAG Gemini Research Visual System"
  reference: "VoltAgent/awesome-design-md (google-gemini)"
  material_policy: "Gaussian Blur Floating Controls + Crisp Matte Hairline Surfaces (No Liquid Glass)"
  themes: ["light", "dark"]
colors:
  light:
    canvas: "#F0F4F9"
    surface: "#FFFFFF"
    surface_subtle: "#F8FAFD"
    surface_pill: "#E8F0FE"
    accent_primary: "#1A73E8"
    accent_primary_hover: "#1557B0"
    accent_glow: "#D2E3FC"
    semantic_success: "#137333"
    semantic_success_bar: "#1E8E3E"
    semantic_success_soft: "#E6F4EA"
    semantic_warning: "#B06000"
    semantic_warning_bar: "#F9AB00"
    semantic_warning_soft: "#FEF7E0"
    semantic_danger: "#C5221F"
    semantic_danger_bar: "#D93025"
    semantic_danger_soft: "#FCE8E6"
    neutral_bar: "#9AA0A6"
    ink_primary: "#1F1F1F"
    ink_secondary: "#444746"
    ink_muted: "#5F6368"
    border_hairline: "#DADCE0"
    border_strong: "#BDC1C6"
  dark:
    canvas: "#131314"
    surface: "#1E1F20"
    surface_subtle: "#282A2C"
    surface_pill: "#1B2A44"
    accent_primary: "#8AB4F8"
    accent_glow: "#174EA6"
    semantic_success: "#81C995"
    semantic_warning: "#FDD663"
    semantic_danger: "#F28B82"
    ink_primary: "#E3E3E3"
    ink_secondary: "#C4C7C5"
    ink_muted: "#9AA0A6"
    border_hairline: "#3C4043"
typography:
  display_family: ["Google Sans Flex", "Google Sans", "Noto Sans CJK SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "sans-serif"]
  editorial_family: ["LXGW WenKai Screen", "Noto Sans CJK SC", "PingFang SC", "sans-serif"]
  mono_family: ["JetBrains Mono", "SF Mono", "Menlo", "Consolas", "monospace"]
  numeric_feature: "tabular-nums"
radius:
  card_lg: "20px"
  card_md: "14px"
  chip_pill: "9999px"
  pptx_card_adj: 0.06
  pptx_pill_adj: 0.50
spacing:
  base_unit: "4px"
  scale: ["4px", "8px", "12px", "16px", "24px", "32px", "48px"]
  slide_canvas_inches: [13.333, 7.5]
  slide_margin_x_inches: 0.65
  slide_margin_y_inches: 0.45
elevation:
  floating_blur: "backdrop-filter: blur(22px) saturate(140%)"
  card_shadow_light: "0 1px 2px rgba(60, 64, 67, 0.08), 0 6px 20px rgba(26, 115, 232, 0.05)"
  recess_inner_shadow_light: "inset 0 1px 3px rgba(31, 31, 31, 0.08)"
  recess_inner_shadow_dark: "inset 0 1px 4px rgba(0, 0, 0, 0.45)"
---

# ScopeRF-RAG Visual Design System (`DESIGN.md`)

> Single source of truth for all visual deliverables in `ScopeRF-RAG` (PPTX presentation decks, Matplotlib publication charts, and companion interactive HTML demos), adapted from [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) (**Google Gemini** design system) and aligned with `tech-orator` material guardrails.

---

## 1. Overview / Visual Theme & Atmosphere

- **Reference System**: `VoltAgent/awesome-design-md` — **Google Gemini** conversational & research workspace aesthetic.
- **Visual Mood**: Airy, calm, high-clarity, intellectually inviting. Replaces heavy dark-navy corporate templates with Gemini's signature **pale blue-gray warm canvas (`#F0F4F9`)**, floating **pure-white matte cards (`#FFFFFF`)**, **pill-shaped category anchors (`9999px`)**, and disciplined **Google Blue (`#1A73E8`)** focal highlights.
- **Information Density**: Scannable research cadence — generous whitespace around core mechanism diagrams, formulas, and empirical plots so one slide communicates exactly one verifiable claim.
- **Editorial Voice**: Mechanism-first lecturer tone — clear hierarchy, direct causal claims, honest surfacing of negative results and failure boundaries.

---

## 2. Color Palette & Semantic Roles

| Semantic Role | Light Hex | Dark Hex | Functional Usage Across PPTX / Charts / HTML |
| :--- | :---: | :---: | :--- |
| **Canvas (Main Shell)** | `#F0F4F9` | `#131314` | Primary slide background, chart outer backdrop, main viewport shell |
| **Surface (Card / Island)** | `#FFFFFF` | `#1E1F20` | Floating rounded content cards, prompt/formula containers, chart plot area |
| **Surface Subtle** | `#F8FAFD` | `#282A2C` | Recessed formula trays, secondary callouts, table alternating rows |
| **Primary Accent (Google Blue)** | `#1A73E8` | `#8AB4F8` | Active stage badges, primary method (`Provence+ScopeRF` / `AMRF`) highlights, top rule |
| **Sky-Blue Pill Tint** | `#E8F0FE` | `#1B2A44` | Category pills, unified-abstraction callout fills, active tag backgrounds |
| **Success / Rescue (Google Green)** | `#137333` / `#1E8E3E` | `#81C995` | `ScopeRF-MIC` series, rescued cases, positive gains (`#E6F4EA` soft tint) |
| **Boundary / Trade-off (Google Amber)** | `#B06000` / `#F9AB00` | `#FDD663` | `Provence (ICLR 2025)` baseline series, cost/trade-off notes (`#FEF7E0` soft tint) |
| **Failure / Risk (Google Red)** | `#C5221F` / `#D93025` | `#F28B82` | Silent Scope-Breaking failure cases, PFR error bars, honest negative-result warnings (`#FCE8E6` soft tint) |
| **Baseline Neutral** | `#9AA0A6` | `#80868B` | `FixedChar` / `IsolatedMI` / `NoCompression` neutral baseline bars |
| **Primary Ink** | `#1F1F1F` | `#E3E3E3` | Slide titles, card headers, key KPI callouts |
| **Secondary Ink** | `#444746` | `#C4C7C5` | Body bullets, formula annotations, axis labels |
| **Muted Ink** | `#5F6368` | `#9AA0A6` | Footers, slide numbers, source notes, grid captions |
| **Hairline Border** | `#DADCE0` | `#3C4043` | 1pt subtle card borders, horizontal dividers, table rules |

---

## 3. Typography Rules

- **Display & Slide Headings**: `Google Sans Flex`, `Google Sans`, `Noto Sans CJK SC`, `PingFang SC`, `Hiragino Sans GB`, `Microsoft YaHei`, `sans-serif`. Clean geometric sans-serif with balanced negative tracking on large display titles.
- **Long-Form Reading / Companion Editorial Prose**: `LXGW WenKai Screen`, `Noto Sans CJK SC`, `PingFang SC`, `sans-serif`.
- **Math, Metrics & Code Identifiers**: `JetBrains Mono`, `SF Mono`, `Menlo`, `Consolas`, `monospace` with `font-variant-numeric: tabular-nums` so every metric column aligns cleanly.

| Hierarchy Level | PPTX Size / Weight | HTML / CSS Scale | Color Role |
| :--- | :--- | :--- | :--- |
| **Cover Display Title** | `44 pt` Bold | `2.75rem / 600` | Primary Ink `#1F1F1F` + Google Blue `#1A73E8` accent |
| **Slide Claim Title** | `22–23 pt` Bold | `1.5rem / 600` | Primary Ink `#1F1F1F` |
| **Section Pill / Kicker** | `10.5 pt` Bold (Uppercase) | `0.75rem / 600` | Google Blue `#1A73E8` on `#E8F0FE` pill |
| **Card Header** | `14.5 pt` Bold | `1.05rem / 600` | Semantic Accent or Primary Ink |
| **Body Bullets** | `12–13 pt` Regular | `0.95rem / 400` | Secondary Ink `#444746` |
| **Formula / Micro-Example** | `11.5 pt` Mono/Sans | `0.875rem / 500` | Primary Ink `#1F1F1F` on `#F8FAFD` tray |
| **Footer / Caption** | `9 pt` Regular | `0.75rem / 400` | Muted Ink `#5F6368` |

---

## 4. Component Stylings

- **Floating Matte Cards (Content Islands)**: Pure white `#FFFFFF` fill on `#F0F4F9` canvas, `1 pt` `#DADCE0` hairline border, generous rounded corners (`20px` in CSS, `adjustments[0] = 0.06` in PPTX). Optional slim semantic left/top accent rail (`4px` / `0.06 in`) rather than loud full-card saturation.
- **Gemini Category Pills & Metric Badges**: Fully rounded capsule (`9999px` in CSS, `adjustments[0] = 0.50` in PPTX) using soft semantic fills (`#E8F0FE` + `#1A73E8`, `#E6F4EA` + `#137333`, `#FCE8E6` + `#C5221F`, `#FEF7E0` + `#B06000`).
- **Formula & Micro-Example Trays**: Recessed subtle matte container (`#F8FAFD` fill, `#DADCE0` hairline stroke, inner shadow in HTML) keeping mathematical expressions visually separated from narrative bullets.
- **Academic Three-Line Tables (`booktabs`)**: Top and bottom `1.5px` `#1F1F1F` rules, header separator `1px` `#DADCE0`, zero vertical gridlines, tabular numeric alignment.
- **Floating Control Rails (Interactive HTML only)**: Localized Gaussian blur (`backdrop-filter: blur(22px)`) with translucent matte fill (`rgba(255, 255, 255, 0.82)` in Light / `rgba(30, 31, 32, 0.84)` in Dark) and `1px` hairline border.

---

## 5. Layout Principles

- **16:9 Widescreen Canvas**: `13.333 in × 7.5 in` (`1280 × 720` logical grid).
- **Margins & Gutters**: Outer horizontal margin `0.60–0.65 in`, header zone `0.30–1.30 in`, main content zone `1.48–6.85 in`, footer baseline `7.05 in`, inter-card gutter `0.26–0.32 in`.
- **Asymmetric Editorial Cover**: Left-aligned hero claim with a Gemini floating prompt-pill metaphor summarizing the core research question, paired on the right with a crisp visual KPI / overview stack rather than dark corporate blocks.
- **Figure Integrity**: Always embed Matplotlib PNGs at `240 DPI` preserving exact native aspect ratios (`width` only in `python-pptx`, never stretching both width and height).

---

## 6. Depth & Elevation

- **Layered Tonal Separation**: Primary depth comes from clean tonal contrast (`#F0F4F9` canvas → `#FFFFFF` elevated card → `#F8FAFD` recessed formula tray) rather than heavy drop shadows.
- **Gaussian Blur + Recessed Depth**: Interactive HTML controls retain localized Gaussian blur (`backdrop-filter: blur(22px)`) and tactile recessed tracks (`--recess-inner-shadow`).
- **Strict Material Ban**: **Liquid Glass is strictly banned** (no specular wet-glass distortions, no glossy rainbow reflections, no stacked translucent glass-on-glass blurs).

---

## 7. Do's and Don'ts

- **Do**: Keep `#F0F4F9` as the consistent light slide canvas so white `#FFFFFF` cards float effortlessly with calm clarity.
- **Do**: Use pill-shaped badges (`#E8F0FE` / `#1A73E8`) for section tags, stage numbers, and key metric deltas.
- **Do**: State a complete takeaway claim in every slide title (e.g., *"Provence 叠加 ScopeRF 将但书留存翻倍、作用域安全翻 4 倍"*) instead of generic nouns.
- **Do**: Reserve Google Red (`#C5221F` / `#FCE8E6`) strictly for failure cases, Silent Scope-Breaking errors, and honest negative-result reflections.
- **Don't**: Use dark-navy corporate templates, heavy neon mesh gradients, or Liquid Glass gloss effects.
- **Don't**: Place emojis (`❌` / `✅` / `🚀`) inside formal academic slide chrome or headers—use crisp geometric pill tags (`FAIL`, `RESCUED`, `LIMITATION`) instead.
- **Don't**: Dump raw code listings, directory trees, or unrendered LaTeX/Markdown tokens onto slides.

---

## 8. Responsive & Print Behavior

- **PPTX**: Deterministic `16:9` vector geometry using installed cross-platform CJK sans-serif fonts (`Noto Sans CJK SC` / `PingFang SC` / `Microsoft YaHei`) with explicit word-wrap and generous vertical padding to eliminate clipping across macOS Keynote, Microsoft PowerPoint, and WPS.
- **Interactive HTML (when generated)**: Dual Light/Dark theme via `prefers-color-scheme` + explicit `[data-theme]` toggle, reduced-motion compliance, and `@media print { @page { size: 13.333in 7.5in; margin: 0; } }` for clean 16:9 PDF export.

---

## 9. Agent Prompt Guide

When regenerating or extending visual deliverables in this repository:
1. Consume the exact hex values from the YAML frontmatter above in `scripts/build_mechanism_ppt.py` (`RGBColor` constants and Matplotlib `rcParams`/bar colors).
2. Keep Matplotlib figures on pure white `#FFFFFF` axes with subtle `#E8EEF5` horizontal dashed gridlines, zero top/right spines, and direct bold value annotations above bars.
3. Preserve the five-part presentation narrative requested by the author: **项目概览 (Overview) → 解决问题 (Core Problem) → 核心方案 (Core Mechanisms) → 结论分析 (Empirical Evidence & Case Study) → 反思与演进 (Honest Reflection & Roadmap)**.
