#!/usr/bin/env python3
"""
build_pptx_defense.py
---------------------
Builds the 18-slide Widescreen (16:9) Defense Presentation for:
  Al-Ahliyya Amman University — Faculty of Engineering
  Digital Signal Processing (DSP) End-Term Project (2026–2027)
  Topic 1: Wearable Heart Monitoring: ECG & PPG Signal Conditioning and Beat Detection
  Student: Mohannad Mahmoud Banat (202411643) | Supervisor: Dr. W. Alamro

Follows the exact visual design language, typography, color palette, card geometry,
shadow styling, and assertion-evidence slide layouts of `GP1_Defense_Presentation_Final.pptx`.
"""

from __future__ import annotations
import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn


# =============================================================================
# EXACT DESIGN TOKENS FROM GP1_Defense_Presentation_Final.pptx
# =============================================================================
C_OBSIDIAN      = RGBColor(14, 29, 40)     # #0E1D28 — Dark Hero BG & Dark Callout Cards
C_DARK_CIRCLE   = RGBColor(23, 50, 63)     # #17323F — Subtle geometric corner circles
C_DARK_CARD_ALT = RGBColor(22, 44, 59)     # #162C3B — Elevated cards on dark slides
C_LIGHT_CARD    = RGBColor(237, 242, 244)  # #EDF2F4 — Soft ice-slate surface cards
C_ROSE_CARD     = RGBColor(250, 235, 235)  # #FAEBEB — Soft rose alert/failure cards
C_TABLE_BG      = RGBColor(247, 250, 251)  # #F7FAFB — Clean table cell fill
C_TABLE_HDR     = RGBColor(237, 242, 244)  # #EDF2F4 — Table header fill
C_TEAL          = RGBColor(18, 101, 122)   # #12657A — Primary deep teal
C_EMERALD       = RGBColor(42, 157, 143)   # #2A9D8F — Bright emerald teal
C_CYAN          = RGBColor(82, 178, 207)   # #52B2CF — Sky cyan accent
C_CORAL         = RGBColor(214, 69, 69)    # #D64545 — Crimson coral alert/error
C_CRIMSON_DARK  = RGBColor(138, 40, 40)    # #8A2828 — Deep crimson text inside rose cards
C_AMBER         = RGBColor(217, 119, 36)   # #D97724 — Warm amber accent
C_INK_HEAD      = RGBColor(14, 29, 40)     # #0E1D28 — Headline ink
C_INK_BODY      = RGBColor(19, 35, 43)     # #13232B — Body copy on light slides
C_INK_MUTED     = RGBColor(95, 112, 121)   # #5F7079 — Captions & bottom provenance
C_DARK_BODY     = RGBColor(199, 214, 220)  # #C7D6DC — Body copy inside dark cards
C_DARK_MUTED    = RGBColor(143, 166, 175)  # #8FA6AF — Muted copy inside dark cards
C_WHITE         = RGBColor(255, 255, 255)  # #FFFFFF

FONT_SERIF = "Cambria"
FONT_SANS  = "Calibri"


def set_slide_background(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_kicker(slide, text: str, dark_bg: bool = False, left: float = 0.72, top: float = 0.12) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(11.90), Inches(0.30))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text.upper()
    r.font.name = FONT_SANS
    r.font.size = Pt(11.0)
    r.font.bold = True
    r.font.color.rgb = C_EMERALD if dark_bg else C_TEAL
    rPr = r._r.get_or_add_rPr()
    rPr.set("spc", "200")


def add_headline(slide, text: str, dark_bg: bool = False, left: float = 0.70, top: float = 0.42, size_pt: float = 31.0) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(11.93), Inches(0.88))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = FONT_SERIF
    r.font.size = Pt(size_pt)
    r.font.bold = True
    r.font.color.rgb = C_WHITE if dark_bg else C_INK_HEAD


def add_footer(slide, text: str, dark_bg: bool = False) -> None:
    tb = slide.shapes.add_textbox(Inches(0.72), Inches(6.92), Inches(11.90), Inches(0.32))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = FONT_SANS
    r.font.size = Pt(9.5)
    r.font.italic = True
    r.font.color.rgb = C_DARK_MUTED if dark_bg else C_INK_MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = C_LIGHT_CARD,
    shadow: bool = True,
):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height),
    )
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    sh.line.fill.background()

    # Keep a consistent ~0.12-inch corner radius regardless of box aspect ratio
    min_dim = min(width, height)
    adj_val = int(min(12000, max(1800, round(0.11 / max(min_dim, 0.1) * 100000))))
    spPr = sh._element.spPr
    prstGeom = spPr.find(qn("a:prstGeom"))
    if prstGeom is not None:
        avLst = prstGeom.find(qn("a:avLst"))
        if avLst is not None:
            avLst.clear()
        else:
            avLst = parse_xml(f"<a:avLst {nsdecls('a')}/>")
            prstGeom.append(avLst)
        gd = parse_xml(f'<a:gd {nsdecls("a")} name="adj" fmla="val {adj_val}"/>')
        avLst.append(gd)

    if shadow:
        effectLst = parse_xml(
            f'<a:effectLst {nsdecls("a")}>'
            f'  <a:outerShdw blurRad="101600" dist="25400" dir="5400000" algn="bl" rotWithShape="0">'
            f'    <a:srgbClr val="0E1D28"><a:alpha val="12000"/></a:srgbClr>'
            f'  </a:outerShdw>'
            f'</a:effectLst>'
        )
        spPr.append(effectLst)
    return sh


def add_circle_badge(
    slide,
    left: float,
    top: float,
    diameter: float,
    label: str,
    fill_color: RGBColor = C_TEAL,
    font_pt: float = 14.5,
):
    c = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(left), Inches(top), Inches(diameter), Inches(diameter),
    )
    c.fill.solid()
    c.fill.fore_color.rgb = fill_color
    c.line.fill.background()
    tf = c.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_SANS
    r.font.size = Pt(font_pt)
    r.font.bold = True
    r.font.color.rgb = C_WHITE
    return c


def add_text_block(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_name: str = FONT_SANS,
    size_pt: float = 13.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_INK_BODY,
    align=PP_ALIGN.LEFT,
    letter_spacing: int | None = None,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    if letter_spacing is not None:
        r._r.get_or_add_rPr().set("spc", str(letter_spacing))
    return tb


def add_bullet_list(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    bullets: list[str],
    size_pt: float = 12.5,
    color: RGBColor = C_INK_BODY,
    space_after_pt: float = 6.0,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, b_txt in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        r = p.add_run()
        r.text = f"•   {b_txt}"
        r.font.name = FONT_SANS
        r.font.size = Pt(size_pt)
        r.font.color.rgb = color
    return tb


def add_clean_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[tuple[str, ...]],
    col_widths: list[float] | None = None,
    highlight_row_idx: int | None = None,
    font_pt: float = 11.0,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table

    if col_widths and len(col_widths) == n_cols:
        for c_i, w_in in enumerate(col_widths):
            tbl.columns[c_i].width = Inches(w_in)

    def style_cell(cell, text: str, is_header: bool = False, is_highlight: bool = False):
        cell.text = ""
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = text
        r.font.name = FONT_SANS
        r.font.size = Pt(font_pt)
        r.font.bold = is_header or is_highlight
        r.font.color.rgb = C_TEAL if is_highlight else (C_INK_HEAD if is_header else C_INK_BODY)

        bg_hex = "EDF2F4" if is_header else ("E6F4F1" if is_highlight else "F7FAFB")
        tcPr = cell._tc.get_or_add_tcPr()
        for child in list(tcPr):
            if any(child.tag.endswith(t) for t in ["lnL", "lnR", "lnT", "lnB", "solidFill"]):
                tcPr.remove(child)
        tcPr.set("marL", "63500")
        tcPr.set("marR", "63500")
        tcPr.set("marT", "45000")
        tcPr.set("marB", "45000")
        for ln_tag in ("lnL", "lnR", "lnT", "lnB"):
            tcPr.append(
                parse_xml(
                    f'<a:{ln_tag} {nsdecls("a")} w="12700" cap="flat" cmpd="sng" algn="ctr">'
                    f'  <a:solidFill><a:srgbClr val="D8E1E5"/></a:solidFill>'
                    f'  <a:prstDash val="solid"/>'
                    f'</a:{ln_tag}>'
                )
            )
        tcPr.append(parse_xml(f'<a:solidFill {nsdecls("a")}><a:srgbClr val="{bg_hex}"/></a:solidFill>'))

    for c_i, h_text in enumerate(headers):
        style_cell(tbl.cell(0, c_i), h_text, is_header=True, is_highlight=False)

    for r_i, row_vals in enumerate(rows):
        is_hl = highlight_row_idx is not None and r_i == highlight_row_idx
        for c_i, val in enumerate(row_vals):
            style_cell(tbl.cell(r_i + 1, c_i), val, is_header=False, is_highlight=is_hl)

    return shape


def generate_defense_pptx(fig_dir: str, out_pptx: str) -> None:
    """
    Build the complete 18-slide Widescreen Defense Presentation following the
    exact editorial template of `GP1_Defense_Presentation_Final.pptx`.
    """
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)
    blank_layout = prs.slide_layouts[6]
    slide_fig_dir = os.path.join(fig_dir, "slides")

    # =========================================================================
    # SLIDE 1: DARK HERO COVER SLIDE (Matches Slide 1 of GP1_Defense_Presentation_Final)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_OBSIDIAN)

    # Subtle decorative geometric slate circles in top-right and bottom-right
    c1 = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.60), Inches(-1.60), Inches(5.60), Inches(5.60))
    c1.fill.solid()
    c1.fill.fore_color.rgb = C_DARK_CIRCLE
    c1.line.fill.background()

    c2 = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(11.30), Inches(4.60), Inches(3.40), Inches(3.40))
    c2.fill.solid()
    c2.fill.fore_color.rgb = C_DARK_CIRCLE
    c2.line.fill.background()

    add_text_block(
        s1, 0.85, 1.28, 9.50, 0.35,
        "DIGITAL SIGNAL PROCESSING  ·  END-TERM DEFENCE (2026–2027)",
        font_name=FONT_SANS, size_pt=12.0, bold=True, color=C_EMERALD, letter_spacing=240,
    )
    add_text_block(
        s1, 0.85, 1.82, 10.20, 1.95,
        "Wearable Heart Monitoring:\nECG & PPG Signal Conditioning and Beat Detection",
        font_name=FONT_SERIF, size_pt=37.0, bold=True, color=C_WHITE,
    )
    add_text_block(
        s1, 0.85, 3.88, 9.20, 0.72,
        "A dual-modal LTI, Z-domain and multirate filtering architecture — evaluated from Nyquist sampling "
        "and ADC quantization to a head-to-head benchmark against open-source beat detectors.",
        font_name=FONT_SANS, size_pt=14.0, italic=True, color=RGBColor(168, 188, 196),
    )

    # Left metadata column
    add_text_block(
        s1, 0.85, 5.10, 4.80, 0.30,
        "Presented by",
        font_name=FONT_SANS, size_pt=10.5, color=C_DARK_MUTED,
    )
    add_text_block(
        s1, 0.85, 5.40, 4.80, 0.45,
        "Mohannad Mahmoud Banat   202411643",
        font_name=FONT_SANS, size_pt=13.5, bold=True, color=C_WHITE,
    )
    add_text_block(
        s1, 0.85, 5.82, 4.80, 0.35,
        "Topic 1 · Wearable Heart Monitoring (ECG & PPG)",
        font_name=FONT_SANS, size_pt=11.0, color=C_DARK_MUTED,
    )

    # Right metadata column
    add_text_block(
        s1, 6.20, 5.10, 5.20, 0.30,
        "Supervisor",
        font_name=FONT_SANS, size_pt=10.5, color=C_DARK_MUTED,
    )
    add_text_block(
        s1, 6.20, 5.40, 5.20, 0.45,
        "Dr. W. Alamro",
        font_name=FONT_SANS, size_pt=13.5, bold=True, color=C_WHITE,
    )
    add_text_block(
        s1, 6.20, 5.82, 5.50, 0.35,
        "Faculty of Engineering · Al-Ahliyya Amman University",
        font_name=FONT_SANS, size_pt=11.0, color=C_DARK_MUTED,
    )

    # =========================================================================
    # SLIDE 2: THE PROBLEM (Matches Slide 2 of GP1_Defense_Presentation_Final)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, C_WHITE)
    add_kicker(s2, "THE PROBLEM")
    add_headline(s2, "Wearable heart signals arrive buried in noise")

    # Top Wide Stat Card (#EDF2F4)
    add_card(s2, 0.70, 1.55, 11.93, 1.85, C_LIGHT_CARD)
    add_text_block(s2, 1.15, 1.72, 3.40, 0.85, "−5.98 dB", font_name=FONT_SERIF, size_pt=43.0, bold=True, color=C_CORAL)
    add_text_block(s2, 1.15, 2.58, 3.40, 0.62, "raw wearable ECG SNR (noise power is 3.96× cardiac signal power)", font_name=FONT_SANS, size_pt=11.8, color=C_INK_MUTED)

    add_text_block(s2, 4.85, 1.72, 3.40, 0.85, "23 FPs", font_name=FONT_SERIF, size_pt=43.0, bold=True, color=C_CORAL)
    add_text_block(s2, 4.85, 2.58, 3.40, 0.62, "false heartbeat triggers in 60 s when fed unconditioned to a detector", font_name=FONT_SANS, size_pt=11.8, color=C_INK_MUTED)

    add_text_block(s2, 8.55, 1.72, 3.60, 0.85, "0.08–165 Hz", font_name=FONT_SERIF, size_pt=41.0, bold=True, color=C_INK_HEAD)
    add_text_block(s2, 8.55, 2.58, 3.60, 0.62, "interference span overlapping the 5–40 Hz diagnostic QRS passband", font_name=FONT_SANS, size_pt=11.8, color=C_INK_MUTED)

    # Bottom-Left Narrative Copy
    add_text_block(
        s2, 0.70, 3.75, 6.00, 1.25,
        "Chest-patch ECG monitors (360 Hz) and wrist-worn optical PPG smartwatches (100 Hz) do not operate "
        "in shielded hospital rooms. They record dry-electrode bioelectric potentials and microvascular "
        "reflections during respiration, walking, and AC mains coupling (Clifford et al., 2006; Allen, 2007).",
        font_name=FONT_SANS, size_pt=13.2, color=C_INK_BODY,
    )
    add_text_block(
        s2, 0.70, 5.05, 6.00, 1.25,
        "Without surgical LTI and Z-domain filtering, respiratory baseline wander (0.08–0.30 Hz) shifts the "
        "isoelectric ST segment, while 50 Hz power-line hum and skeletal muscle EMG (>40 Hz) swamp the P and "
        "T waves and trigger spurious alarms.",
        font_name=FONT_SANS, size_pt=13.2, color=C_INK_BODY,
    )

    # Bottom-Right Dark Callout Card (#0E1D28)
    add_card(s2, 7.10, 3.75, 5.53, 2.60, C_OBSIDIAN)
    add_text_block(s2, 7.50, 4.00, 4.80, 0.42, "Why dual-modal ECG + PPG matters", font_name=FONT_SERIF, size_pt=16.5, bold=True, color=C_WHITE)
    add_bullet_list(
        s2, 7.50, 4.52, 4.80, 1.70,
        [
            "Lead-II ECG (360 Hz) provides millisecond R-peak timing and P-Q-R-S-T chamber morphology.",
            "Wrist PPG (100 Hz) provides continuous optical pulse tracking with minimal user burden.",
            "Coupling both yields beat-to-beat arterial Pulse Transit Time (PTT ≈ 238.6 ms), a non-invasive marker of vascular stiffness.",
        ],
        size_pt=12.0, color=C_DARK_BODY, space_after_pt=6.0,
    )
    add_footer(s2, "Pan & Tompkins, 1985 · Clifford et al., 2006 · Allen, 2007 · Mukkamala et al., 2015")

    # =========================================================================
    # SLIDE 3: WHY EXISTING OPEN-SOURCE PIPELINES FAIL (Matches Slide 3 of GP1)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_WHITE)
    add_kicker(s3, "WHY OFF-THE-SHELF DETECTORS FAIL")
    add_headline(s3, "Phase lag and derivative noise break detectors")

    # Left Dark Card (#0E1D28)
    add_card(s3, 0.70, 1.60, 5.80, 3.45, C_OBSIDIAN)
    add_text_block(s3, 1.10, 1.90, 5.05, 0.48, "Causal filters shift the beat", font_name=FONT_SERIF, size_pt=18.5, bold=True, color=C_WHITE)
    add_text_block(
        s3, 1.10, 2.48, 5.05, 1.25,
        "In the widely cited py-ecg-detectors repository (Howell & Porr, 2023), causal 1st-order Butterworth "
        "filtering and a causal 54-sample moving-window integrator introduce an uncompensated group delay of "
        "66.83 ms.",
        font_name=FONT_SANS, size_pt=13.0, color=C_DARK_BODY,
    )
    add_text_block(
        s3, 1.10, 3.82, 5.05, 0.95,
        "Result on −5.98 dB wearable ECG: detected peaks lag the true R-apex by ~67 ms, collapsing clinical "
        "F1-score to 20.36% (61 missed beats, 72 false positives).",
        font_name=FONT_SANS, size_pt=12.0, italic=True, color=C_DARK_MUTED,
    )

    # Right Light Card (#EDF2F4)
    add_card(s3, 6.83, 1.60, 5.80, 3.45, C_LIGHT_CARD)
    add_text_block(s3, 7.23, 1.90, 5.05, 0.48, "What a derivative does to 50 Hz", font_name=FONT_SERIF, size_pt=18.5, bold=True, color=C_INK_HEAD)
    add_text_block(
        s3, 7.23, 2.45, 5.05, 0.65,
        "Every slope-based QRS detector differentiates the signal, multiplying spectral components by frequency ω.",
        font_name=FONT_SANS, size_pt=13.0, color=C_INK_BODY,
    )
    add_text_block(
        s3, 7.23, 3.12, 5.05, 0.90,
        "50 Hz hum is amplified 4× vs. the QRS.",
        font_name=FONT_SERIF, size_pt=20.0, bold=True, color=C_CORAL,
    )
    add_text_block(
        s3, 7.23, 4.10, 5.05, 0.75,
        "Without a Z-domain 50 Hz notch and 40 Hz LPF, HeartPy (van Gent et al., 2019) fires 67 false "
        "positives in 60 seconds (HR error = 42.05 BPM).",
        font_name=FONT_SANS, size_pt=12.0, italic=True, color=C_INK_MUTED,
    )

    # Bottom Alert Row
    add_circle_badge(s3, 0.70, 5.42, 0.50, "!", fill_color=C_CORAL, font_pt=16.0)
    add_text_block(
        s3, 1.38, 5.44, 11.20, 0.65,
        "Pre-filtering and zero-phase delay compensation are not cosmetic front-ends — they are the mathematical "
        "prerequisite that separates 20% F1 from 100% F1.",
        font_name=FONT_SANS, size_pt=13.5, color=C_INK_BODY,
    )
    add_footer(s3, "Benchmarked head-to-head on our 60-second wearable dataset (SNR = −5.98 dB) · Section 5.3 & Figure 12")

    # =========================================================================
    # SLIDE 4: DARK 3-PILLAR DESIGN REQUIREMENTS (Matches Slide 5 of GP1)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_OBSIDIAN)
    add_kicker(s4, "DESIGN REQUIREMENTS", dark_bg=True)
    add_headline(s4, "The pipeline is useful only if it is all three", dark_bg=True)

    pillars = [
        ("SURGICAL", C_EMERALD, "Eliminate 0.24 Hz respiration drift, 50 Hz mains (>60 dB null, Δf = 4.58 Hz), and >40 Hz muscle EMG without attenuating the 5–40 Hz QRS complex."),
        ("ZERO-PHASE", C_CYAN, "Preserve P-Q-R-S-T wave symmetry and exact R-peak timing via forward-backward zero-phase IIR (τ_g = 0 ms) or symmetric Type-I FIR (constant τ_g = 250.0 ms)."),
        ("SYNCHRONIZED", C_AMBER, "Bridge the 360 Hz electrical ECG clock and 100 Hz optical PPG clock via rational L/M = 5/18 polyphase resampling without aliasing."),
    ]
    for idx, (p_title, p_col, p_desc) in enumerate(pillars):
        x_left = 0.70 + idx * 4.08
        add_card(s4, x_left, 1.90, 3.78, 2.75, C_DARK_CARD_ALT, shadow=False)
        add_text_block(s4, x_left + 0.38, 2.30, 3.05, 0.50, p_title, font_name=FONT_SERIF, size_pt=24.0, bold=True, color=p_col)
        add_text_block(s4, x_left + 0.38, 3.05, 3.05, 1.35, p_desc, font_name=FONT_SANS, size_pt=12.5, color=C_DARK_BODY)

    add_text_block(
        s4, 0.70, 5.05, 11.50, 0.45,
        "Most implementations treat these in isolation.",
        font_name=FONT_SERIF, size_pt=19.5, bold=True, color=C_WHITE,
    )
    add_bullet_list(
        s4, 0.70, 5.58, 11.50, 0.95,
        [
            "A sharp causal IIR filter improves raw SNR on paper but nonlinearly distorts the ST segment and shifts every R-peak timestamp.",
            "Decimating or resampling between 360 Hz and 100 Hz without anti-aliasing folds 50 Hz mains interference directly into the 10 Hz QRS band.",
        ],
        size_pt=12.5, color=C_DARK_BODY, space_after_pt=5.0,
    )
    add_footer(s4, "Oppenheim & Schafer, 2009 · Van Alste & Schilder, 1985 · Gustafsson, 1996", dark_bg=True)

    # =========================================================================
    # SLIDE 5: THE CONTRIBUTION (Matches Slide 6 of GP1)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_WHITE)
    add_kicker(s5, "THE CONTRIBUTION")
    add_headline(s5, "What this project builds and proves")

    contribs = [
        ("1", C_TEAL, "Coupled ODE + Windkessel ground-truth benchmark",
         "We synthesize a 60 s dual-rate physiological dataset (McSharry 3-D ODE ECG at 360 Hz + Windkessel arterial PPG at 100 Hz) across rest, exercise ramp, and recovery, enabling exact SNR, RMSE, PRD, and timing verification."),
        ("2", C_EMERALD, "Complete 6-part mathematical DSP verification",
         "We prove M = 6 spectral folding (50 Hz → 10 Hz), L/M = 5/18 polyphase resampling, the 6.02 dB/bit ADC law (3–16 bits), exact LTI convolution equivalence (0.00e+00 error), and Z-plane pole-zero BIBO stability."),
        ("3", C_CORAL, "53× lower R-peak jitter than open-source baselines",
         "We benchmark py-ecg-detectors and HeartPy head-to-head on −5.98 dB wearable ECG and show that our zero-phase cascade + r = 0.96 notch + apex refinement cuts R-peak timing jitter to 0.14 ms at 100% F1."),
    ]
    for idx, (num_str, b_col, c_head, c_body) in enumerate(contribs):
        x_left = 0.70 + idx * 4.08
        add_card(s5, x_left, 1.55, 3.78, 3.55, C_LIGHT_CARD)
        add_circle_badge(s5, x_left + 0.35, 1.85, 0.52, num_str, fill_color=b_col, font_pt=15.0)
        add_text_block(s5, x_left + 0.35, 2.55, 3.10, 0.72, c_head, font_name=FONT_SERIF, size_pt=15.5, bold=True, color=C_INK_HEAD)
        add_text_block(s5, x_left + 0.35, 3.32, 3.10, 1.60, c_body, font_name=FONT_SANS, size_pt=11.8, color=C_INK_BODY)

    # Bottom Dark Thesis Banner (#0E1D28)
    add_card(s5, 0.70, 5.32, 11.93, 1.38, C_OBSIDIAN)
    add_text_block(s5, 1.10, 5.50, 4.50, 0.28, "THE ENGINEERING THESIS IN ONE SENTENCE", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=150)
    add_text_block(
        s5, 1.10, 5.82, 11.15, 0.75,
        "Combining Z-plane pole-zero placement (r = 0.96), zero-phase IIR/FIR conditioning, and LTI convolution "
        "lifts ECG SNR by +23.05 dB (−5.98 → +17.07 dB) and achieves 100.0% beat F1 on both ECG and PPG.",
        font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_WHITE,
    )

    # =========================================================================
    # SLIDE 6: COURSE OBJECTIVES & SYLLABUS MAPPING (Matches Slide 7 of GP1)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_WHITE)
    add_kicker(s6, "COURSE OBJECTIVES & ABET OUTCOME 1")
    add_headline(s6, "One architecture, three course objectives")

    # Top Dark Question Card
    add_card(s6, 0.70, 1.48, 11.93, 1.18, C_OBSIDIAN)
    add_text_block(
        s6, 1.10, 1.72, 11.15, 0.72,
        "How do we translate discrete-time sampling theory, LTI convolution, Z-transform pole-zero stability, "
        "and FIR/IIR filter design into a verified clinical-grade wearable heart monitor?",
        font_name=FONT_SERIF, size_pt=16.5, bold=True, color=C_WHITE,
    )

    objs = [
        ("O1", "Sampling, aliasing, quantization & reconstruction",
         "Justify f_s,ECG = 360 Hz and f_s,PPG = 100 Hz; prove M = 6 spectral folding (50 Hz → 10.0 Hz, ΔSNR = +13.32 dB with anti-aliasing LPF); synchronize clocks via L/M = 5/18 polyphase resampling; verify the 6.02 dB/bit ADC law across 3–16 bits."),
        ("O2", "LTI difference equations, convolution, Z-transform & DFT",
         "Verify 0.00e+00 numerical equivalence between difference equations and explicit convolution for the 5-point derivative and 54-point MWI; derive the 50 Hz Z-plane notch (r = 0.96, Q = 10.91) and prove BIBO stability; analyze stage-by-stage DFT/FFT spectra."),
        ("O3", "Digital FIR vs. IIR filter design & Pan–Tompkins detection",
         "Design and compare a 3-stage IIR Butterworth cascade (+17.07 dB SNR) against an Order-180 Type-I Linear-Phase FIR filter (+16.56 dB SNR, constant 250 ms delay); validate QRS & PPG beat detection (100% F1), PTT (238.6 ms), and Bland–Altman HR agreement."),
    ]
    for idx, (badge_txt, o_title, o_desc) in enumerate(objs):
        y_top = 2.88 + idx * 1.32
        add_card(s6, 0.70, y_top, 11.93, 1.15, C_LIGHT_CARD)
        add_circle_badge(s6, 1.02, y_top + 0.31, 0.52, badge_txt, fill_color=C_TEAL, font_pt=13.5)
        add_text_block(s6, 1.75, y_top + 0.25, 3.30, 0.65, o_title, font_name=FONT_SERIF, size_pt=14.5, bold=True, color=C_INK_HEAD)
        add_text_block(s6, 5.20, y_top + 0.22, 7.15, 0.75, o_desc, font_name=FONT_SANS, size_pt=11.6, color=C_INK_BODY)

    # =========================================================================
    # SLIDE 7: COUPLED DATASET & SYSTEM ARCHITECTURE (Matches Slide 8 of GP1)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_WHITE)
    add_kicker(s7, "O1 · DUAL-MODAL PHYSIOLOGICAL MODEL & ARCHITECTURE")
    add_headline(s7, "A coupled ECG + PPG model with known truth")

    kpis_s7 = [
        ("360 Hz", "Lead-II ECG sampling rate (f_N = 180 Hz)"),
        ("100 Hz", "Optical wrist PPG rate (f_N = 50 Hz)"),
        ("78 Beats", "60 s trajectory (68 → 94 → 72 BPM)"),
        ("238.6 ms", "Mean arterial Pulse Transit Time"),
    ]
    for idx, (k_val, k_lbl) in enumerate(kpis_s7):
        x_left = 0.70 + idx * 3.04
        add_card(s7, x_left, 1.52, 2.82, 1.55, C_LIGHT_CARD)
        add_text_block(s7, x_left + 0.26, 1.68, 2.35, 0.68, k_val, font_name=FONT_SERIF, size_pt=33.0, bold=True, color=C_TEAL)
        add_text_block(s7, x_left + 0.26, 2.42, 2.35, 0.50, k_lbl, font_name=FONT_SANS, size_pt=11.2, color=C_INK_MUTED)

    add_text_block(s7, 0.70, 3.32, 6.20, 0.35, "Coupled 60-second autonomic & interference protocol", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_clean_table(
        s7, 0.70, 3.72, 6.20, 2.55,
        headers=["Physiological Regime / Layer", "Window / Spec", "Heart Rate / Noise Profile", "Ground Truth"],
        rows=[
            ("Phase 1: Baseline Rest", "0 – 18 s", "~68 BPM + RSA (0.24 Hz)", "21 R-peaks"),
            ("Phase 2: Exercise Ramp", "18 – 42 s", "68 → 94 BPM sympathetic surge", "35 R-peaks"),
            ("Phase 3: Post-Exercise Recovery", "42 – 60 s", "94 → 72 BPM + Mayer (0.095 Hz)", "22 R-peaks"),
            ("Composite Wearable Noise", "0 – 60 s", "BW (0.24 Hz) + PLI (50/150 Hz) + EMG", "Raw SNR −5.98 dB"),
        ],
        col_widths=[2.05, 1.05, 1.85, 1.25],
        font_pt=10.5,
    )

    add_card(s7, 7.20, 3.32, 5.43, 3.10, C_OBSIDIAN)
    add_text_block(s7, 7.58, 3.58, 4.75, 0.45, "Dual-branch conditioning architecture", font_name=FONT_SERIF, size_pt=16.5, bold=True, color=C_WHITE)
    add_bullet_list(
        s7, 7.58, 4.12, 4.75, 2.15,
        [
            "Branch A (ECG @ 360 Hz): 4th-order Butterworth HPF (0.5 Hz) → 2nd-order Pole-Zero Notch (50 Hz, r = 0.96) → 4th-order Butterworth LPF or Order-180 FIR LPF (40 Hz) → 5-stage Pan–Tompkins QRS detector.",
            "Branch B (PPG @ 100 Hz): 4th-order Butterworth Bandpass (0.5–8.0 Hz) → Systolic Peak Detector.",
            "Multirate Bridge: Rational L/M = 5/18 polyphase converter synchronizes 360 Hz ECG to the 100 Hz PPG clock.",
        ],
        size_pt=11.6, color=C_DARK_BODY, space_after_pt=6.0,
    )
    add_footer(s7, "McSharry et al., 2003 (IEEE TBME) · Makowski et al., 2021 (NeuroKit2) · Seed = 42 for deterministic reproducibility")

    # =========================================================================
    # SLIDE 8: SAMPLING, ALIASING & MULTIRATE (Matches Slide 10 / 13 of GP1)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_WHITE)
    add_kicker(s8, "O1 · NYQUIST SAMPLING, ALIASING & MULTIRATE CONVERSION")
    add_headline(s8, "Without a pre-filter, 50 Hz folds to 10 Hz")

    s8_img = os.path.join(slide_fig_dir, "slide08_aliasing.png")
    if os.path.exists(s8_img):
        s8.shapes.add_picture(s8_img, Inches(0.68), Inches(1.50), width=Inches(7.35))

    # Top-Right Dark Callout Card
    add_card(s8, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s8, 8.62, 1.75, 3.70, 0.28, "SPECTRAL FOLDING PROOF (M = 6)", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=150)
    add_text_block(s8, 8.62, 2.08, 3.70, 0.58, "50 Hz  →  10.0 Hz", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s8, 8.62, 2.72, 3.70, 1.15,
        "At f_s' = 360 / 6 = 60 Hz (f_N' = 30 Hz), the 50 Hz mains tone folds to |50 − 60| = 10.0 Hz inside the QRS band (SNR = −2.11 dB). Pre-filtering at f_c = 26 Hz restores SNR to +11.21 dB (+13.32 dB gain).",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card
    add_card(s8, 8.28, 4.20, 4.35, 2.25, C_LIGHT_CARD)
    add_text_block(s8, 8.62, 4.40, 3.70, 0.38, "L/M = 5/18 clock sync", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_text_block(
        s8, 8.62, 4.82, 3.70, 1.45,
        "To align the 360 Hz ECG with the 100 Hz PPG without non-integer jitter, we upsample by L = 5 (to f_int = 1800 Hz), apply an anti-imaging FIR low-pass filter at f_c = 50 Hz, and decimate by M = 18 to 100.0 Hz.",
        font_name=FONT_SANS, size_pt=11.5, color=C_INK_BODY,
    )
    add_footer(s8, "Course Objective 1 · f_alias = |f_0 − k·f_s'| · Severe undersampling at 40 Hz (M = 9) clips R-peak apices (SNR = +4.18 dB)")

    # =========================================================================
    # SLIDE 9: UNIFORM ADC QUANTIZATION (Matches Slide 11 / 13 of GP1)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, C_WHITE)
    add_kicker(s9, "O1 · UNIFORM ADC QUANTIZATION")
    add_headline(s9, "Every ADC bit buys exactly 6.02 dB")

    s9_img = os.path.join(slide_fig_dir, "slide09_quantization.png")
    if os.path.exists(s9_img):
        s9.shapes.add_picture(s9_img, Inches(0.68), Inches(1.52), width=Inches(7.35))

    add_clean_table(
        s9, 0.70, 5.65, 7.30, 1.05,
        headers=["ADC Bit Depth B", "16-Bit", "12-Bit", "10-Bit", "8-Bit", "6-Bit", "4-Bit", "3-Bit"],
        rows=[
            ("Step Size Δ (mV)", "0.00004", "0.00070", "0.00281", "0.01125", "0.04501", "0.18005", "0.36009"),
            ("Empirical SQNR", "83.33 dB", "60.27 dB", "47.48 dB", "33.86 dB", "26.21 dB", "13.99 dB", "4.66 dB"),
        ],
        col_widths=[1.45, 0.85, 0.85, 0.85, 0.82, 0.82, 0.82, 0.84],
        font_pt=10.0,
    )

    # Top-Right Dark Callout Card
    add_card(s9, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s9, 8.62, 1.75, 3.70, 0.28, "EMPIRICAL SCALING SLOPE", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=150)
    add_text_block(s9, 8.62, 2.08, 3.70, 0.58, "+6.02 dB / bit", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s9, 8.62, 2.72, 3.70, 1.15,
        "Across B ∈ {3..16} bits, SQNR rises from 4.66 dB to 83.33 dB. ECG SQNR sits ~14.8 dB below the sinusoid bound (6.02B + 1.76 dB) because impulsive QRS peaks have a high crest factor (CF = 7.3 vs. √2).",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card
    add_card(s9, 8.28, 4.20, 4.35, 2.45, C_LIGHT_CARD)
    add_text_block(s9, 8.62, 4.40, 3.70, 0.38, "12 bits is the sweet spot", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_text_block(
        s9, 8.62, 4.82, 3.70, 1.65,
        "At B = 3 bits (8 levels, Δ = 0.360 mV), staircase quantization obliterates the low-amplitude P and T waves. At B ≥ 12 bits (4,096 levels, Δ = 0.70 µV, SQNR = 60.27 dB), P-Q-R-S-T morphology is indistinguishable from 64-bit float.",
        font_name=FONT_SANS, size_pt=11.5, color=C_INK_BODY,
    )
    add_footer(s9, "Course Objective 1 · Uniform mid-riser quantizer σ_e² = Δ²/12 · Pan–Tompkins QRS F1 remains 100.0% down to B = 4 bits")

    # =========================================================================
    # SLIDE 10: DISCRETE-TIME LTI SYSTEMS & CONVOLUTION (Matches Slide 9 of GP1)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_WHITE)
    add_kicker(s10, "O2 · DISCRETE-TIME LTI SYSTEMS & CONVOLUTION")
    add_headline(s10, "Difference equation = convolution, exactly")

    # Left Dark Card: 5-Point Derivative Filter
    add_card(s10, 0.70, 1.55, 5.80, 3.40, C_OBSIDIAN)
    add_text_block(s10, 1.10, 1.82, 5.05, 0.42, "Block 1: 5-point derivative", font_name=FONT_SERIF, size_pt=19.0, bold=True, color=C_WHITE)
    add_text_block(s10, 1.10, 2.28, 5.05, 0.28, "h_d[n] = (f_s / 8) · [1, 2, 0, −2, −1]   (Order M = 4 FIR)", font_name=FONT_SANS, size_pt=11.5, bold=True, color=C_EMERALD)
    add_bullet_list(
        s10, 1.10, 2.70, 5.05, 2.05,
        [
            "Difference equation: y[n] = (f_s/8)(x[n] + 2x[n−1] − 2x[n−3] − x[n−4]).",
            "Approximates ideal derivative dV/dt across 0–30 Hz to amplify steep QRS slopes while rolling off above 90 Hz.",
            "Sample-by-sample convolution sum Σ h_d[k] x[n−k] matches the difference equation with 0.00 × 10⁰ error.",
        ],
        size_pt=12.0, color=C_DARK_BODY, space_after_pt=6.0,
    )

    # Right Light Card: 54-Point Moving-Window Integrator
    add_card(s10, 6.83, 1.55, 5.80, 3.40, C_LIGHT_CARD)
    add_text_block(s10, 7.23, 1.82, 5.05, 0.42, "Block 2: 54-point integrator", font_name=FONT_SERIF, size_pt=19.0, bold=True, color=C_INK_HEAD)
    add_text_block(s10, 7.23, 2.28, 5.05, 0.28, "h_MA[n] = (1/54)(u[n] − u[n−54])  ·  150 ms", font_name=FONT_SANS, size_pt=11.5, bold=True, color=C_TEAL)
    add_bullet_list(
        s10, 7.23, 2.70, 5.05, 2.05,
        [
            "Non-recursive FIR form: y[n] = (1/54) Σ_{k=0..53} x[n−k] (requires 54 additions per sample).",
            "Recursive O(1) difference equation: y[n] = y[n−1] + (x[n] − x[n−54])/54 (requires only 1 addition and 1 subtraction per sample).",
            "Merges the double-peaked squared derivative into a single smooth QRS energy wave per heartbeat.",
        ],
        size_pt=12.0, color=C_INK_BODY, space_after_pt=6.0,
    )

    # Bottom Wide Verification Card
    add_card(s10, 0.70, 5.18, 11.93, 1.48, C_LIGHT_CARD)
    add_text_block(s10, 1.10, 5.38, 5.00, 0.28, "NUMERICAL CONVOLUTION EQUIVALENCE PROTOCOL", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_TEAL, letter_spacing=150)
    add_text_block(
        s10, 1.10, 5.72, 11.15, 0.78,
        "Explicit discrete-time convolution y_conv[n] = Σ_{k=0}^{M−1} h[k] x[n−k] was computed from scratch and compared "
        "sample-by-sample against the direct difference equations: maximum absolute discrepancy is 0.00 × 10⁰ (and 1.80 × 10⁻¹⁶ "
        "IEEE-754 machine epsilon for the O(1) recursive moving-average difference equation).",
        font_name=FONT_SANS, size_pt=12.2, color=C_INK_BODY,
    )
    add_footer(s10, "Course Objectives 1 & 2 · Verified across all 21,600 samples of the 360 Hz Lead-II ECG · Section 4.4 & Figure 5")

    # =========================================================================
    # SLIDE 11: Z-TRANSFORM POLE-ZERO PLACEMENT & BIBO STABILITY
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_WHITE)
    add_kicker(s11, "O2 · Z-TRANSFORM POLE–ZERO PLACEMENT & BIBO STABILITY")
    add_headline(s11, "Poles at r = 0.96 carve a 4.58 Hz notch")

    s11_img = os.path.join(slide_fig_dir, "slide11_zplane_stability.png")
    if os.path.exists(s11_img):
        s11.shapes.add_picture(s11_img, Inches(0.68), Inches(1.52), width=Inches(7.35))

    add_text_block(
        s11, 0.72, 5.85, 7.30, 0.85,
        "H_notch(z) = 0.9609 · (1 − 1.2856 z⁻¹ + z⁻²) / (1 − 1.2342 z⁻¹ + 0.9216 z⁻²)\n"
        "y[n] = 1.2342 y[n−1] − 0.9216 y[n−2] + 0.9609 x[n] − 1.2353 x[n−1] + 0.9609 x[n−2]",
        font_name=FONT_SANS, size_pt=11.0, bold=True, color=C_INK_HEAD,
    )

    # Top-Right Dark Card: BIBO Stable
    add_card(s11, 8.28, 1.55, 4.35, 2.50, C_OBSIDIAN)
    add_text_block(s11, 8.62, 1.75, 3.70, 0.28, "CAUSAL ROC |z| > 0.96 INCLUDES |z| = 1", font_name=FONT_SANS, size_pt=10.0, bold=True, color=C_EMERALD, letter_spacing=140)
    add_text_block(s11, 8.62, 2.08, 3.70, 0.55, "Q = 10.91", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s11, 8.62, 2.68, 3.70, 1.22,
        "Zeros on |z| = 1 at ω₀ = 2π(50/360) = 50° force an exact >60 dB null at 50 Hz. Poles inside |z| = 1 at r = 0.96 ensure exponential decay (Σ|h[n]| = 1.69 < ∞ ⇒ strictly BIBO stable).",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Rose Card: Unstable Poles
    add_card(s11, 8.28, 4.25, 4.35, 2.38, C_ROSE_CARD)
    add_text_block(s11, 8.62, 4.45, 3.70, 0.38, "Why |p| ≥ 1 fails BIBO stability", font_name=FONT_SERIF, size_pt=15.5, bold=True, color=C_CRIMSON_DARK)
    add_text_block(
        s11, 8.62, 4.88, 3.70, 1.58,
        "At r = 1.00 (poles on unit circle), h[n] oscillates forever without decay (Σ|h[n]| = ∞, marginally stable). At r = 1.02 (poles outside unit circle), causal ROC |z| > 1.02 excludes |z| = 1 and h[n] ∝ 1.02ⁿ explodes.",
        font_name=FONT_SANS, size_pt=11.4, color=C_CRIMSON_DARK,
    )
    add_footer(s11, "Course Objective 2 · Pei & Tseng, 1995 · Unity DC gain factor G₀ = (1 − 2r cos ω₀ + r²)/(2 − 2 cos ω₀) = 0.960883")

    # =========================================================================
    # SLIDE 12: DIGITAL FILTER DESIGN (IIR BUTTERWORTH VS. LINEAR-PHASE FIR)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, C_WHITE)
    add_kicker(s12, "O3 · DIGITAL FILTER DESIGN: IIR BUTTERWORTH VS. LINEAR-PHASE FIR")
    add_headline(s12, "IIR wins on SNR, FIR wins on constant delay")

    s12_img = os.path.join(slide_fig_dir, "slide12_iir_vs_fir.png")
    if os.path.exists(s12_img):
        s12.shapes.add_picture(s12_img, Inches(0.68), Inches(1.52), width=Inches(7.35))

    add_text_block(
        s12, 0.72, 5.82, 7.30, 0.85,
        "Why IIR for the 0.5 Hz High-Pass stage? At f_s = 360 Hz, a 0.25 Hz transition band in an FIR filter "
        "requires M ≈ 3.3 × 360 / 0.25 ≈ 4,750 taps (6.6 s delay), whereas a 4th-order Butterworth IIR HPF "
        "achieves −80 dB/decade roll-off using only 2 Second-Order Sections (SOS).",
        font_name=FONT_SANS, size_pt=11.2, italic=True, color=C_INK_MUTED,
    )

    # Top-Right Dark Card: Zero-Phase IIR
    add_card(s12, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s12, 8.62, 1.75, 3.70, 0.28, "3-STAGE ZERO-PHASE IIR CASCADE", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=140)
    add_text_block(s12, 8.62, 2.08, 3.70, 0.55, "+17.07 dB", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s12, 8.62, 2.68, 3.70, 1.18,
        "Forward-backward sosfiltfilt squares the magnitude |H(e^{jω})|² and cancels phase distortion identically (τ_g = 0 ms). Single-pass causal IIR distorts phase (unshifted r = 0.5610).",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card: Order-180 Linear-Phase FIR
    add_card(s12, 8.28, 4.20, 4.35, 2.42, C_LIGHT_CARD)
    add_text_block(s12, 8.62, 4.40, 3.70, 0.38, "Order-180 Symmetric Type-I FIR", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_text_block(
        s12, 8.62, 4.82, 3.70, 1.62,
        "Because h[n] = h[180 − n] (181 taps, Hamming & Kaiser β = 6.0 windows), phase is strictly linear and group delay is constant at τ_g = M/2 = 90 samples (250.0 ms) across all frequencies, reaching +16.56 dB SNR (r = 0.9889).",
        font_name=FONT_SANS, size_pt=11.4, color=C_INK_BODY,
    )
    add_footer(s12, "Course Objective 3 · Bilinear Transform s = (2/T_s)(z−1)/(z+1) vs. Windowed Sinc FIR · Section 4.6 & Figure 6")

    # =========================================================================
    # SLIDE 13: STAGE-BY-STAGE DFT/FFT SPECTRAL CLEANING (Matches Slide 13 of GP1)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, C_WHITE)
    add_kicker(s13, "O2 & O3 · STAGE-BY-STAGE DFT / FFT SPECTRAL ANALYSIS")
    add_headline(s13, "Each stage removes one noise source")

    s13_img = os.path.join(slide_fig_dir, "slide13_stage_snr_fft.png")
    if os.path.exists(s13_img):
        s13.shapes.add_picture(s13_img, Inches(0.68), Inches(1.48), width=Inches(7.35))

    add_clean_table(
        s13, 0.70, 5.15, 7.30, 1.52,
        headers=["Conditioning Stage", "SNR (dB)", "ΔSNR Gain", "RMSE (mV)", "PRD (%)", "Corr. r"],
        rows=[
            ("Stage 0: Raw Corrupted ECG", "−5.98 dB", "0.00 dB", "0.3913", "199.10%", "0.4494"),
            ("Stage 1: + 0.5 Hz Butterworth HPF", "−1.96 dB", "+4.02 dB", "0.2463", "125.30%", "0.6305"),
            ("Stage 2: + 50 Hz Pole-Zero Notch", "+5.73 dB", "+11.71 dB", "0.1016", "51.69%", "0.9163"),
            ("Stage 3a: + 40 Hz Butterworth LPF", "+17.07 dB", "+23.05 dB", "0.0275", "14.01%", "0.9901"),
            ("Stage 3b: + Order-180 Linear-Phase FIR", "+16.56 dB", "+22.54 dB", "0.0292", "14.86%", "0.9889"),
        ],
        col_widths=[2.45, 1.00, 1.00, 0.98, 0.95, 0.92],
        highlight_row_idx=3,
        font_pt=10.0,
    )

    # Top-Right Dark Callout Card
    add_card(s13, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s13, 8.62, 1.75, 3.70, 0.28, "CUMULATIVE ECG SNR LIFT", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=150)
    add_text_block(s13, 8.62, 2.08, 3.70, 0.58, "ΔSNR  +23.05 dB", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s13, 8.62, 2.72, 3.70, 1.15,
        "RMSE drops 14.2× (from 0.3913 mV to 0.0275 mV) and PRD drops from 199.1% to 14.01%. Single-sided DFT spectra confirm complete removal of 0.24 Hz, 50/150 Hz, and >40 Hz noise.",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card
    add_card(s13, 8.28, 4.20, 4.35, 2.45, C_LIGHT_CARD)
    add_text_block(s13, 8.62, 4.40, 3.70, 0.38, "LTI cascade vs. FFT/IFFT masking", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_text_block(
        s13, 8.62, 4.82, 3.70, 1.65,
        "Direct frequency-domain filtering (FFT → zeroing bins outside [0.5, 40] Hz and at 50±1.5 Hz → IFFT) reaches +15.46 dB SNR (r = 0.9859) — 1.61 dB below the zero-phase IIR cascade due to finite-window Gibbs ringing.",
        font_name=FONT_SANS, size_pt=11.4, color=C_INK_BODY,
    )
    add_footer(s13, "N = 21,600-point DFT (frequency resolution Δf = 0.0167 Hz) · Section 4.7, Section 5.1 & Figure 7")

    # =========================================================================
    # SLIDE 14: PAN-TOMPKINS QRS DETECTION PIPELINE
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14, C_WHITE)
    add_kicker(s14, "O3 · UPGRADED PAN–TOMPKINS QRS DETECTION")
    add_headline(s14, "From 23 false alarms to zero")

    s14_img = os.path.join(slide_fig_dir, "slide14_pan_tompkins.png")
    if os.path.exists(s14_img):
        s14.shapes.add_picture(s14_img, Inches(0.68), Inches(1.50), width=Inches(7.35))

    add_clean_table(
        s14, 0.70, 6.08, 7.30, 0.75,
        headers=["Input Condition", "GT Beats", "TP", "FP", "FN", "F1-Score", "HR MAE"],
        rows=[
            ("Raw Unfiltered ECG (−5.98 dB)", "78", "74", "23", "4", "84.57%", "15.92 BPM"),
            ("Conditioned ECG (+17.07 dB)", "78", "78", "0", "0", "100.00%", "0.06 BPM"),
        ],
        col_widths=[2.35, 0.85, 0.65, 0.65, 0.65, 1.05, 1.10],
        highlight_row_idx=1,
        font_pt=10.0,
    )

    # Top-Right Dark Callout Card
    add_card(s14, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s14, 8.62, 1.75, 3.70, 0.28, "BEAT DETECTION ACCURACY", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=150)
    add_text_block(s14, 8.62, 2.08, 3.70, 0.58, "100% F1", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s14, 8.62, 2.72, 3.70, 1.15,
        "On raw ECG, 50 Hz hum and EMG bursts trigger 23 False Positives (HR MAE = 15.92 BPM). After 3-stage conditioning, both IIR and FIR pipelines achieve 78 TP, 0 FP, 0 FN down to −10 dB input SNR.",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card
    add_card(s14, 8.28, 4.20, 4.35, 2.45, C_LIGHT_CARD)
    add_text_block(s14, 8.62, 4.40, 3.70, 0.38, "Five-stage Pan–Tompkins engine", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_bullet_list(
        s14, 8.62, 4.82, 3.70, 1.70,
        [
            "5–15 Hz zero-phase bandpass isolates QRS energy.",
            "5-point LTI derivative + pointwise squaring |y_d[n]|².",
            "54-sample (150 ms) moving-window integration + adaptive SPKI/NPKI threshold (240 ms refractory, ±50 ms R-apex refinement).",
        ],
        size_pt=11.2, color=C_INK_BODY, space_after_pt=5.0,
    )
    add_footer(s14, "Pan & Tompkins, 1985 (IEEE TBME) · Monte Carlo SNR sweep confirms 100.0% F1 across −10 dB to +20 dB · Figures 8 & 11")

    # =========================================================================
    # SLIDE 15: SMARTWATCH PPG CONDITIONING, PTT & BLAND-ALTMAN AGREEMENT
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_background(s15, C_WHITE)
    add_kicker(s15, "O3 · OPTICAL SMARTWATCH PPG & CROSS-MODAL VALIDATION")
    add_headline(s15, "Wrist PPG tracks ECG within 0.46 BPM")

    s15_img = os.path.join(slide_fig_dir, "slide15_ppg_bland_altman.png")
    if os.path.exists(s15_img):
        s15.shapes.add_picture(s15_img, Inches(0.68), Inches(1.52), width=Inches(7.35))

    add_text_block(
        s15, 0.72, 5.82, 7.30, 0.85,
        "4th-Order Butterworth Bandpass Filter (0.5–8.0 Hz at f_s,PPG = 100 Hz) boosts optical PPG SNR from "
        "+5.68 dB to +15.50 dB (+9.82 dB gain, r = 0.9860), eliminating wrist motion artefacts and achieving "
        "100.0% systolic peak detection F1 (77/77 beats, timing MAE = 2.08 ms).",
        font_name=FONT_SANS, size_pt=11.4, color=C_INK_BODY,
    )

    # Top-Right Dark Callout Card
    add_card(s15, 8.28, 1.55, 4.35, 2.45, C_OBSIDIAN)
    add_text_block(s15, 8.62, 1.75, 3.70, 0.28, "CROSS-MODAL CLINICAL AGREEMENT", font_name=FONT_SANS, size_pt=10.5, bold=True, color=C_EMERALD, letter_spacing=140)
    add_text_block(s15, 8.62, 2.08, 3.70, 0.58, "r = 0.9983", font_name=FONT_SERIF, size_pt=28.0, bold=True, color=C_WHITE)
    add_text_block(
        s15, 8.62, 2.72, 3.70, 1.15,
        "Bland–Altman mean bias is +0.027 BPM with 95% Limits of Agreement [−1.43, +1.48] BPM — more than 3× tighter than the ±5.0 BPM AAMI clinical standard.",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )

    # Bottom-Right Light Card
    add_card(s15, 8.28, 4.20, 4.35, 2.42, C_LIGHT_CARD)
    add_text_block(s15, 8.62, 4.40, 3.70, 0.38, "Arterial Pulse Transit Time (PTT)", font_name=FONT_SERIF, size_pt=15.0, bold=True, color=C_INK_HEAD)
    add_text_block(
        s15, 8.62, 4.82, 3.70, 1.62,
        "Pairing each electrical ECG R-peak t_R[k] with its subsequent optical PPG systolic peak t_PPG[k] recovers the beat-to-beat biomechanical propagation delay: Mean PTT = 238.6 ± 8.1 ms across all 77 cardiac cycles.",
        font_name=FONT_SANS, size_pt=11.4, color=C_INK_BODY,
    )
    add_footer(s15, "Bland & Altman, 1986 (The Lancet) · Elgendi, 2012 · Mukkamala et al., 2015 · Figures 9 & 10")

    # =========================================================================
    # SLIDE 16: OPEN-SOURCE GITHUB BENCHMARK (Matches Slide 15 of GP1)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_background(s16, C_WHITE)
    add_kicker(s16, "HEAD-TO-HEAD OPEN-SOURCE GITHUB BENCHMARK")
    add_headline(s16, "Open-source detectors fail or jitter here")

    s16_img = os.path.join(slide_fig_dir, "slide16_github_benchmark.png")
    if os.path.exists(s16_img):
        s16.shapes.add_picture(s16_img, Inches(0.68), Inches(1.48), width=Inches(7.35))

    add_clean_table(
        s16, 0.70, 4.92, 7.30, 1.72,
        headers=["Architecture / Repository", "TP", "FP", "FN", "F1-Score", "Timing Jitter", "HR MAE"],
        rows=[
            ("py-ecg-detectors: Causal Pan–Tompkins", "17", "72", "61", "20.36%", "66.83 ms", "14.89 BPM"),
            ("HeartPy: Adaptive Rolling-Mean (2019)", "58", "67", "20", "57.14%", "8.96 ms", "42.05 BPM"),
            ("py-ecg-detectors: Hamilton (2002)", "78", "0", "0", "100.00%", "7.44 ms", "0.28 BPM"),
            ("py-ecg-detectors: Christov (2004)", "78", "0", "0", "100.00%", "2.07 ms", "0.28 BPM"),
            ("Upgraded Pipeline (Zero-Phase + Notch)", "78", "0", "0", "100.00%", "0.14 ms", "0.04 BPM"),
        ],
        col_widths=[2.75, 0.55, 0.55, 0.55, 0.90, 1.00, 1.00],
        highlight_row_idx=4,
        font_pt=9.8,
    )

    # Top-Right Rose Alert Card
    add_card(s16, 8.28, 1.55, 4.35, 2.48, C_ROSE_CARD)
    add_text_block(s16, 8.62, 1.78, 3.70, 0.38, "Why causal baselines break", font_name=FONT_SERIF, size_pt=16.0, bold=True, color=C_CRIMSON_DARK)
    add_text_block(
        s16, 8.62, 2.22, 3.70, 1.65,
        "Unmodified causal Pan–Tompkins in py-ecg-detectors lags by 66.83 ms (missing the ±80 ms clinical window). HeartPy lacks a Z-domain 50 Hz notch and 40 Hz LPF, triggering 67 False Positives on mains hum and EMG.",
        font_name=FONT_SANS, size_pt=11.3, color=C_CRIMSON_DARK,
    )

    # Bottom-Right Dark Card
    add_card(s16, 8.28, 4.22, 4.35, 2.42, C_OBSIDIAN)
    add_text_block(s16, 8.62, 4.42, 3.70, 0.38, "53× lower jitter than Hamilton", font_name=FONT_SERIF, size_pt=15.5, bold=True, color=C_WHITE)
    add_text_block(
        s16, 8.62, 4.86, 3.70, 1.62,
        "Even Hamilton (7.44 ms) and Christov (2.07 ms) suffer causal smoothing lag. Our zero-phase cascade + r = 0.96 notch + ±50 ms R-apex back-projection cuts jitter to 0.14 ms and HR MAE to 0.04 BPM.",
        font_name=FONT_SANS, size_pt=11.3, color=C_DARK_BODY,
    )
    add_footer(s16, "Howell & Porr, 2023 (berndporr/py-ecg-detectors) · van Gent et al., 2019 (HeartPy) · Section 5.3 & Figure 12")

    # =========================================================================
    # SLIDE 17: ENGINEERING TRADE-OFFS & DEPLOYMENT SCOPE (Matches Slide 18 of GP1)
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_background(s17, C_WHITE)
    add_kicker(s17, "ENGINEERING TRADE-OFFS & HARDWARE DEPLOYMENT")
    add_headline(s17, "When to deploy zero-phase IIR vs. FIR")

    # Left Light Card with Teal Checkmark
    add_card(s17, 0.70, 1.55, 5.80, 4.95, C_LIGHT_CARD)
    add_circle_badge(s17, 1.05, 1.85, 0.50, "✓", fill_color=C_EMERALD, font_pt=15.0)
    add_text_block(s17, 1.72, 1.88, 4.40, 0.45, "Block-Buffered Diagnostic", font_name=FONT_SERIF, size_pt=18.5, bold=True, color=C_INK_HEAD)
    add_bullet_list(
        s17, 1.05, 2.58, 5.10, 3.65,
        [
            "Architecture: 3-stage Zero-Phase IIR Butterworth + Pole-Zero Notch via forward-backward sosfiltfilt.",
            "Highest Waveform Fidelity: Achieves +17.07 dB SNR (+23.05 dB lift), RMSE = 0.0275 mV, and r = 0.9901.",
            "Identically Zero Phase Distortion: τ_g(ω) ≡ 0 ms across the entire passband, yielding 0.14 ms R-peak jitter.",
            "Ultra-Compact Order: Requires only 2 SOS sections per Butterworth stage + 1 biquad for the 50 Hz notch (15 coefficients total vs. 4,750 taps for a 0.5 Hz FIR).",
        ],
        size_pt=12.0, color=C_INK_BODY, space_after_pt=8.0,
    )

    # Right Dark Card with Cyan Badge
    add_card(s17, 6.83, 1.55, 5.80, 4.95, C_OBSIDIAN)
    add_circle_badge(s17, 7.18, 1.85, 0.50, "⚡", fill_color=C_TEAL, font_pt=14.0)
    add_text_block(s17, 7.85, 1.88, 4.45, 0.45, "Real-Time Streaming", font_name=FONT_SERIF, size_pt=18.5, bold=True, color=C_WHITE)
    add_bullet_list(
        s17, 7.18, 2.58, 5.10, 3.65,
        [
            "Causal Constraint: Forward-backward filtfilt cannot run sample-by-sample without block buffering.",
            "Linear-Phase FIR Solution: Our Order-180 Type-I symmetric FIR filter (h[n] = h[180−n]) guarantees exact linear phase with a deterministic 90-sample (250.0 ms) delay (+16.56 dB SNR).",
            "O(1) Recursive Integrator: Expressing the 54-point MWI as y[n] = y[n−1] + (x[n]−x[n−54])/54 cuts compute from 54 additions/sample to 2 ops/sample (1.80e−16 precision).",
            "ADC Hardware Floor: 12-bit uniform ADC resolution (Δ = 0.70 µV, SQNR = 60.27 dB) is sufficient for 100% F1.",
        ],
        size_pt=12.0, color=C_DARK_BODY, space_after_pt=8.0,
    )
    add_footer(s17, "Section 6 Discussion · Interactive live workstation (interactive_demo.html) lets you toggle every stage in real time")

    # =========================================================================
    # SLIDE 18: DARK CLOSING CONTRIBUTION SLIDE (Matches Slide 20 of GP1)
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_background(s18, C_OBSIDIAN)

    c18_1 = s18.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.50), Inches(-1.80), Inches(4.80), Inches(4.80))
    c18_1.fill.solid()
    c18_1.fill.fore_color.rgb = C_DARK_CIRCLE
    c18_1.line.fill.background()

    c18_2 = s18.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1.40), Inches(4.30), Inches(4.60), Inches(4.60))
    c18_2.fill.solid()
    c18_2.fill.fore_color.rgb = C_DARK_CIRCLE
    c18_2.line.fill.background()

    add_text_block(
        s18, 1.20, 1.85, 8.00, 0.38,
        "The contribution",
        font_name=FONT_SANS, size_pt=12.5, bold=True, color=C_EMERALD, letter_spacing=180,
    )
    add_text_block(
        s18, 1.20, 2.45, 10.60, 2.25,
        "A wearable heart monitor is only worth building if\n"
        "its filters remove noise without shifting the beat,\n"
        "and only worth trusting if its math holds up end to end.",
        font_name=FONT_SERIF, size_pt=28.5, bold=True, color=C_WHITE,
    )
    add_text_block(
        s18, 1.20, 4.95, 9.00, 0.50,
        "Thank you — live interactive DSP demonstration & questions welcome.",
        font_name=FONT_SANS, size_pt=16.0, italic=True, color=RGBColor(168, 188, 196),
    )
    add_text_block(
        s18, 1.20, 6.32, 11.20, 0.40,
        "Mohannad Mahmoud Banat (202411643)   |   Supervisor: Dr. W. Alamro   |   Faculty of Engineering · Al-Ahliyya Amman University",
        font_name=FONT_SANS, size_pt=11.0, color=RGBColor(126, 149, 158),
    )

    prs.save(out_pptx)
    print(f"Editorial Widescreen Defense Presentation generated ({len(prs.slides)} slides): {out_pptx}")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    generate_defense_pptx(
        os.path.join(base, "figures"),
        os.path.join(base, "presentation", "DSP_EndTerm_Presentation_Topic1_Wearable_Heart_Monitoring.pptx"),
    )
