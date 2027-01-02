"""Build the KKMM4833 Group 1 editable 16:9 PowerPoint presentation deck.

Generates presentation/KKMM4833_Group1_Presentation.pptx (Title + 15 Main + 7 Appendix = 23 slides)
using verified metrics from README.md, 300 DPI matplotlib mathtext equations for Appendices E-G,
and aspect-ratio-preserved PNG/GIF assets.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["font.family"] = "serif"

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
IMG_DIR = REPO_ROOT / "media" / "images"
PLOT_DIR = IMG_DIR / "python_plots"
GIF_DIR = REPO_ROOT / "media" / "gifs"
EQ_DIR = SCRIPT_DIR / "eq_pngs"
OUT_PPTX = SCRIPT_DIR / "KKMM4833_Group1_Presentation.pptx"

GITHUB_URL = "https://github.com/Kii88Kayama/kkmm4833-group-1-abb-irb140-vda355-dispensing"
GITHUB_SHORT = "github.com/Kii88Kayama/kkmm4833-group-1-abb-irb140-vda355-dispensing"

# ---------------------------------------------------------------------------
# Palette (Light Projector-Safe Engineering Theme)
# ---------------------------------------------------------------------------
C_BG = RGBColor(0xF8, 0xFA, 0xFC)          # Off-white canvas
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x0F, 0x29, 0x42)        # Primary deep navy
C_NAVY_MID = RGBColor(0x1E, 0x3A, 0x5F)    # Secondary navy
C_NAVY_CARD = RGBColor(0x17, 0x38, 0x59)   # Dark card on title slide
C_ORANGE = RGBColor(0xE8, 0x5D, 0x04)      # Industrial orange accent
C_TEAL = RGBColor(0x0E, 0x74, 0x90)        # Steel teal accent
C_GREEN = RGBColor(0x15, 0x80, 0x3D)       # PASS / 5/5 green
C_RED = RGBColor(0xB9, 0x1C, 0x1C)         # JAM red
C_AMBER = RGBColor(0xB4, 0x53, 0x09)       # EMPTY / warning amber
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)      # Subtle card border
C_ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)     # Zebra table row
C_TINT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)   # Soft steel-blue highlight
C_TINT_TEAL = RGBColor(0xEC, 0xFE, 0xFF)   # Soft teal highlight
C_TINT_ORANGE = RGBColor(0xFF, 0xF7, 0xED) # Soft warm callout
C_TINT_RED = RGBColor(0xFE, 0xF2, 0xF2)
C_TINT_GREEN = RGBColor(0xF0, 0xFD, 0xF4)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)        # Primary body charcoal
C_MUTED = RGBColor(0x47, 0x55, 0x69)       # Secondary text
C_SUBTLE = RGBColor(0x64, 0x74, 0x8B)      # Footer/caption text
C_SKY = RGBColor(0xBA, 0xE6, 0xFD)         # Light accent text on dark bg

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = 13.333
SLIDE_H = 7.500


# ---------------------------------------------------------------------------
# Low-level XML & Helper Utilities
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_cell_border(cell, color_hex: str = "CBD5E1", width_pt: float = 0.75) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    w = str(int(width_pt * 12700))
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        for existing in tcPr.findall(qn(f"a:{edge}")):
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", w)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = OxmlElement("a:solidFill")
        srgbClr = OxmlElement("a:srgbClr")
        srgbClr.set("val", color_hex)
        solidFill.append(srgbClr)
        ln.append(solidFill)
        tcPr.append(ln)


def _crop_transparent_png(path: Path, pad_px: int = 10) -> None:
    """Tightly crop transparent whitespace around rendered math PNG with uniform margin."""
    with Image.open(path) as im:
        rgba = im.convert("RGBA")
        alpha = rgba.getchannel("A")
        bbox = alpha.getbbox()
        if bbox is None:
            return
        x0 = max(0, bbox[0] - pad_px)
        y0 = max(0, bbox[1] - pad_px)
        x1 = min(rgba.width, bbox[2] + pad_px)
        y1 = min(rgba.height, bbox[3] + pad_px)
        cropped = rgba.crop((x0, y0, x1, y1))
        cropped.save(path)


def render_math_expr(
    filename: str,
    expr: str,
    fontsize: float = 20.0,
    color: str = "#0F2942",
    dpi: int = 300,
) -> Path:
    """Render a matplotlib Computer Modern mathtext expression to a tight 300 DPI transparent PNG."""
    EQ_DIR.mkdir(parents=True, exist_ok=True)
    out = EQ_DIR / filename
    fig = plt.figure(figsize=(10.0, 2.0), dpi=dpi)
    fig.patch.set_alpha(0.0)
    fig.text(0.5, 0.5, expr, ha="center", va="center", fontsize=fontsize, color=color)
    fig.savefig(out, dpi=dpi, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    _crop_transparent_png(out, pad_px=8)
    return out


def render_composed_math(
    filename: str,
    parts: list[tuple],
    fontsize: float = 18.0,
    color: str = "#0F2942",
    dpi: int = 300,
    col_gap_pt: float = 14.0,
    row_gap_pt: float = 7.0,
    part_gap_pt: float = 6.0,
) -> Path:
    """Render a sequence of ('text', tex_str) and ('matrix', rows_of_tex) parts on one crisp 300 DPI PNG.

    Uses matplotlib Computer Modern mathtext (usetex=False) and exact rendered glyph bounding boxes
    so matrix columns align tightly with crisp vector square brackets.
    """
    EQ_DIR.mkdir(parents=True, exist_ok=True)
    out = EQ_DIR / filename

    # Measurement pass on a scratch canvas in points (72 pt = 1 inch)
    m_fig = plt.figure(figsize=(14.0, 4.0), dpi=dpi)
    m_fig.canvas.draw()
    renderer = m_fig.canvas.get_renderer()
    px_to_pt = 72.0 / dpi

    def measure(tex: str) -> tuple[float, float]:
        t = m_fig.text(0.5, 0.5, tex, fontsize=fontsize, color=color)
        m_fig.canvas.draw()
        bb = t.get_window_extent(renderer=renderer)
        t.remove()
        return bb.width * px_to_pt, bb.height * px_to_pt

    layout_parts = []
    max_h = 0.0
    total_w = 0.0
    bracket_pad = fontsize * 0.28
    bracket_foot = fontsize * 0.26

    for kind, payload in parts:
        if kind == "text":
            tw, th = measure(payload)
            layout_parts.append(("text", payload, tw, th))
            total_w += tw
            max_h = max(max_h, th)
        elif kind == "matrix":
            n_r = len(payload)
            n_c = len(payload[0])
            col_ws = [0.0] * n_c
            row_hs = [0.0] * n_r
            for i in range(n_r):
                for j in range(n_c):
                    cw, ch = measure(payload[i][j])
                    col_ws[j] = max(col_ws[j], cw)
                    row_hs[i] = max(row_hs[i], ch)
            inner_w = sum(col_ws) + col_gap_pt * (n_c - 1)
            mw = inner_w + 2 * bracket_pad + 2 * (fontsize * 0.08)
            mh = sum(row_hs) + row_gap_pt * (n_r - 1) + fontsize * 0.45
            layout_parts.append(("matrix", payload, mw, mh, col_ws, row_hs))
            total_w += mw
            max_h = max(max_h, mh)
        elif kind == "space":
            layout_parts.append(("space", None, float(payload), 0.0))
            total_w += float(payload)

    plt.close(m_fig)

    total_w += part_gap_pt * max(0, len(layout_parts) - 1)
    pad_pt = 10.0
    fig_w_in = max(0.5, (total_w + 2 * pad_pt) / 72.0)
    fig_h_in = max(0.35, (max_h + 2 * pad_pt) / 72.0)

    fig = plt.figure(figsize=(fig_w_in, fig_h_in), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, total_w + 2 * pad_pt)
    ax.set_ylim(0.0, max_h + 2 * pad_pt)
    ax.axis("off")

    cy = (max_h + 2 * pad_pt) / 2.0
    cur_x = pad_pt
    lw = max(1.15, fontsize * 0.072)

    for idx, lp in enumerate(layout_parts):
        kind = lp[0]
        if kind == "text":
            _, tex, tw, _ = lp
            ax.text(cur_x + tw / 2.0, cy, tex, ha="center", va="center", fontsize=fontsize, color=color)
            cur_x += tw
        elif kind == "space":
            cur_x += lp[2]
        elif kind == "matrix":
            _, rows, mw, mh, col_ws, row_hs = lp
            y_bot = cy - mh / 2.0
            y_top = cy + mh / 2.0
            x_left = cur_x + fontsize * 0.04
            x_right = cur_x + mw - fontsize * 0.04
            # Left square bracket [
            ax.plot(
                [x_left + bracket_foot, x_left, x_left, x_left + bracket_foot],
                [y_top, y_top, y_bot, y_bot],
                color=color,
                linewidth=lw,
                solid_capstyle="butt",
                solid_joinstyle="miter",
            )
            # Right square bracket ]
            ax.plot(
                [x_right - bracket_foot, x_right, x_right, x_right - bracket_foot],
                [y_top, y_top, y_bot, y_bot],
                color=color,
                linewidth=lw,
                solid_capstyle="butt",
                solid_joinstyle="miter",
            )
            # Matrix cells
            n_r = len(rows)
            n_c = len(rows[0])
            inner_h = sum(row_hs) + row_gap_pt * (n_r - 1)
            row_y_top = cy + inner_h / 2.0
            for i in range(n_r):
                ry = row_y_top - row_hs[i] / 2.0
                cx = x_left + bracket_pad
                for j in range(n_c):
                    ax.text(
                        cx + col_ws[j] / 2.0,
                        ry,
                        rows[i][j],
                        ha="center",
                        va="center",
                        fontsize=fontsize,
                        color=color,
                    )
                    cx += col_ws[j] + col_gap_pt
                row_y_top -= row_hs[i] + row_gap_pt
            cur_x += mw

        if idx < len(layout_parts) - 1:
            cur_x += part_gap_pt

    fig.savefig(out, dpi=dpi, transparent=True)
    plt.close(fig)
    _crop_transparent_png(out, pad_px=8)
    return out


_MATH_TOKEN_RE = re.compile(r"(_\{[^}]+\}|\^\{[^}]+\})")


def add_math_runs(
    p,
    expr: str,
    font_size: float = 11.0,
    color: RGBColor = C_TEXT,
    bold: bool = False,
    italic: bool = False,
    font_name: str = FONT_MAIN,
) -> None:
    """Append formatted runs to paragraph p, turning _{sub} and ^{sup} into native OOXML sub/superscripts."""
    for part in _MATH_TOKEN_RE.split(expr):
        if not part:
            continue
        baseline = None
        txt = part
        if part.startswith("_{") and part.endswith("}"):
            txt = part[2:-1]
            baseline = "-25000"
        elif part.startswith("^{") and part.endswith("}"):
            txt = part[2:-1]
            baseline = "32000"
        r = p.add_run()
        r.text = txt
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        if baseline is not None:
            rPr = r._r.get_or_add_rPr()
            rPr.set("baseline", baseline)


def add_math_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[tuple[str, bool, RGBColor]] | list[str],
    font_size: float = 11.0,
    default_color: RGBColor = C_TEXT,
    font_name: str = FONT_MAIN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    space_after: float = 3.5,
    line_spacing: float = 1.12,
    margin: tuple[float, float, float, float] = (0.04, 0.04, 0.02, 0.02),
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    for idx, item in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if isinstance(item, tuple):
            expr, is_bold, col = item
        else:
            expr, is_bold, col = item, False, default_color
        add_math_runs(p, expr, font_size=font_size, color=col, bold=is_bold, font_name=font_name)
    return tb


def set_cell_margins(cell, left: float = 0.07, right: float = 0.07, top: float = 0.04, bottom: float = 0.04) -> None:
    cell.margin_left = Inches(left)
    cell.margin_right = Inches(right)
    cell.margin_top = Inches(top)
    cell.margin_bottom = Inches(bottom)


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor | None = C_WHITE,
    border: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.035
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if border is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    shp.shadow.inherit = False
    return shp


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str = "",
    font_size: float = 13.5,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_TEXT,
    font_name: str = FONT_MAIN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    margin: tuple[float, float, float, float] = (0.04, 0.04, 0.02, 0.02),
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_rich_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    font_size: float = 13.5,
    color: RGBColor = C_TEXT,
    lead_color: RGBColor = C_NAVY,
    bullet_char: str = "• ",
    space_after: float = 5.5,
    line_spacing: float = 1.12,
    margin: tuple[float, float, float, float] = (0.05, 0.05, 0.03, 0.03),
):
    """Add bullets where each item is (bold_lead, regular_body)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet_char:
            rb = p.add_run()
            rb.text = bullet_char
            rb.font.name = FONT_MAIN
            rb.font.size = Pt(font_size)
            rb.font.bold = True
            rb.font.color.rgb = C_ORANGE
        if lead:
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = lead_color
        if body:
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_MAIN
            rt.font.size = Pt(font_size)
            rt.font.color.rgb = color
    return tb


def add_pill(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    fill: RGBColor = C_TEAL,
    text_color: RGBColor = C_WHITE,
    font_size: float = 10.5,
    bold: bool = True,
):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.45
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return shp


def add_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str | None = None,
    accent: RGBColor | None = None,
    fill: RGBColor = C_WHITE,
    border: RGBColor = C_BORDER,
    title_size: float = 13.5,
    title_right_pad: float = 0.0,
):
    add_rect(slide, x, y, w, h, fill=fill, border=border, border_pt=1.0, rounded=True)
    if accent is not None:
        inset = min(0.14, w * 0.03)
        add_rect(slide, x + inset, y + 0.01, w - 2 * inset, 0.055, fill=accent, border=None, rounded=False)
    if title:
        top_offset = 0.12 if accent is not None else 0.08
        add_textbox(
            slide,
            x + 0.14,
            y + top_offset,
            w - 0.28 - title_right_pad,
            0.32,
            text=title,
            font_size=title_size,
            bold=True,
            color=C_NAVY,
            margin=(0.0, 0.0, 0.0, 0.0),
        )


def add_kpi_tile(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    value: str,
    label: str,
    sub: str = "",
    accent: RGBColor = C_TEAL,
    value_size: float = 20.0,
):
    add_rect(slide, x, y, w, h, fill=C_WHITE, border=C_BORDER, border_pt=1.0, rounded=True)
    add_rect(slide, x, y + 0.06, 0.08, h - 0.12, fill=accent, border=None, rounded=False)
    add_textbox(
        slide,
        x + 0.16,
        y + 0.06,
        w - 0.24,
        0.42,
        text=value,
        font_size=value_size,
        bold=True,
        color=accent,
        margin=(0.0, 0.0, 0.0, 0.0),
    )
    add_textbox(
        slide,
        x + 0.16,
        y + 0.46,
        w - 0.24,
        0.28,
        text=label,
        font_size=11.5,
        bold=True,
        color=C_NAVY,
        margin=(0.0, 0.0, 0.0, 0.0),
    )
    if sub:
        add_textbox(
            slide,
            x + 0.16,
            y + 0.72,
            w - 0.24,
            max(0.24, h - 0.76),
            text=sub,
            font_size=10.0,
            color=C_MUTED,
            margin=(0.0, 0.0, 0.0, 0.0),
        )


def add_picture_fit(
    slide,
    img_path: Path,
    x: float,
    y: float,
    w: float,
    h: float,
    valign: str = "center",
    halign: str = "center",
):
    """Insert an image preserving its exact native pixel aspect ratio inside (x, y, w, h)."""
    if not img_path.exists():
        raise FileNotFoundError(f"Missing media asset: {img_path}")
    with Image.open(img_path) as im:
        pw, ph = im.size
    aspect = pw / ph
    box_aspect = w / h
    if aspect > box_aspect:
        draw_w = w
        draw_h = w / aspect
    else:
        draw_h = h
        draw_w = h * aspect

    if halign == "left":
        px = x
    elif halign == "right":
        px = x + (w - draw_w)
    else:
        px = x + (w - draw_w) / 2.0

    if valign == "top":
        py = y
    elif valign == "bottom":
        py = y + (h - draw_h)
    else:
        py = y + (h - draw_h) / 2.0

    return slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(draw_w), height=Inches(draw_h))


def add_table(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    font_size: float = 11.5,
    header_size: float = 11.5,
    col_aligns: list[PP_ALIGN] | None = None,
    highlight_col: int | None = None,
    mono_cols: set[int] | None = None,
    header_fill: RGBColor = C_NAVY,
    row_height_ratio: list[float] | None = None,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    tbl.first_row = True
    tbl.horz_banding = False

    total_cw = sum(col_widths)
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(w * (cw / total_cw))

    if row_height_ratio:
        s_r = sum(row_height_ratio)
        for i, rr in enumerate(row_height_ratio):
            tbl.rows[i].height = Inches(h * (rr / s_r))
    else:
        # Slightly taller header, equal body rows
        hdr_h = h * (1.12 / (n_rows + 0.12))
        body_h = (h - hdr_h) / len(rows)
        tbl.rows[0].height = Inches(hdr_h)
        for i in range(1, n_rows):
            tbl.rows[i].height = Inches(body_h)

    mono_cols = mono_cols or set()

    # Header row
    for j, text in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TEAL if (highlight_col == j) else header_fill
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(cell, 0.06, 0.06, 0.03, 0.03)
        set_cell_border(cell, "CBD5E1", 0.6)
        p = cell.text_frame.paragraphs[0]
        p.alignment = col_aligns[j] if col_aligns else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = FONT_MAIN
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Body rows
    for i, row_vals in enumerate(rows):
        base_bg = C_WHITE if i % 2 == 0 else C_ROW_ALT
        for j, val in enumerate(row_vals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            if highlight_col == j:
                cell.fill.fore_color.rgb = C_TINT_TEAL
            else:
                cell.fill.fore_color.rgb = base_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_margins(cell, 0.06, 0.06, 0.03, 0.03)
            set_cell_border(cell, "CBD5E1", 0.6)
            p = cell.text_frame.paragraphs[0]
            p.alignment = col_aligns[j] if col_aligns else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MONO if j in mono_cols else FONT_MAIN
            r.font.size = Pt(font_size)
            is_pass = val.strip() == "PASS"
            r.font.bold = (j == 0) or (highlight_col == j) or is_pass
            if is_pass:
                r.font.color.rgb = C_GREEN
            elif highlight_col == j:
                r.font.color.rgb = C_NAVY
            else:
                r.font.color.rgb = C_TEXT
    return tbl_shape


def setup_standard_slide(
    prs: Presentation,
    title: str,
    section_tag: str,
    role_label: str,
    presenter: str,
    tag_color: RGBColor = C_TEAL,
):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_BG)

    # Top header bar
    add_rect(slide, 0.0, 0.0, SLIDE_W, 0.74, fill=C_NAVY, border=None)
    add_rect(slide, 0.0, 0.74, SLIDE_W, 0.05, fill=C_ORANGE, border=None)

    # Title text
    add_textbox(
        slide,
        0.40,
        0.13,
        10.45,
        0.52,
        text=title,
        font_size=20.5,
        bold=True,
        color=C_WHITE,
        valign=MSO_ANCHOR.MIDDLE,
        margin=(0.0, 0.0, 0.0, 0.0),
    )

    # Section tag pill
    add_pill(slide, 11.00, 0.20, 1.93, 0.34, section_tag, fill=tag_color, text_color=C_WHITE, font_size=10.0)

    # Footer separator & metadata (clean: course/project left, slide role right)
    add_rect(slide, 0.40, 7.06, SLIDE_W - 0.80, 0.015, fill=C_BORDER, border=None)
    add_textbox(
        slide,
        0.40,
        7.11,
        9.40,
        0.30,
        text="KKMM4833 Manufacturing Automation — Group 1  |  ABB IRB 140 VDA 355 Dispensing",
        font_size=9.5,
        color=C_SUBTLE,
        valign=MSO_ANCHOR.MIDDLE,
        margin=(0.0, 0.0, 0.0, 0.0),
    )
    add_textbox(
        slide,
        10.20,
        7.11,
        2.73,
        0.30,
        text=role_label,
        font_size=9.5,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
        margin=(0.0, 0.0, 0.0, 0.0),
    )
    return slide


# ---------------------------------------------------------------------------
# Slide Builders (1 through 20)
# ---------------------------------------------------------------------------
def build_slide_01_title(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_BG)

    # Left dark hero panel + vertical orange edge bar
    add_rect(slide, 0.0, 0.0, 8.20, SLIDE_H, fill=C_NAVY, border=None)
    add_rect(slide, 0.0, 0.0, 0.14, SLIDE_H, fill=C_ORANGE, border=None)

    # Top institution badge
    add_pill(
        slide,
        0.52,
        0.46,
        5.55,
        0.34,
        "UKM · FKAB · KKMM4833 MANUFACTURING AUTOMATION",
        fill=C_ORANGE,
        text_color=C_WHITE,
        font_size=10.5,
    )

    # Main Title
    add_textbox(
        slide,
        0.52,
        0.96,
        7.35,
        1.78,
        text="Automated Conveyor-Integrated\nAdhesive Dispensing for VDA 355\nEV Battery Modules",
        font_size=26.5,
        bold=True,
        color=C_WHITE,
        margin=(0.0, 0.0, 0.0, 0.0),
    )

    # Subtitle
    add_textbox(
        slide,
        0.52,
        2.78,
        7.30,
        0.64,
        text="ABB IRB 140 6-DOF Manipulator with Optical Sensor Interlock\nand Dual-Threshold Safety Watchdog Control",
        font_size=14.5,
        color=C_SKY,
        margin=(0.0, 0.0, 0.0, 0.0),
    )

    # Divider
    add_rect(slide, 0.52, 3.55, 7.25, 0.025, fill=C_TEAL, border=None)

    # Lecturers & Group Roster Card
    add_rect(slide, 0.52, 3.74, 7.25, 2.72, fill=C_NAVY_CARD, border=C_TEAL, border_pt=0.9, rounded=True)

    # Lecturers column
    add_textbox(
        slide, 0.72, 3.88, 3.20, 0.28, text="COURSE LECTURERS", font_size=10.0, bold=True, color=C_SKY, margin=(0, 0, 0, 0)
    )
    add_textbox(
        slide,
        0.72,
        4.18,
        3.25,
        1.15,
        text="Prof. Madya Ir. Dr. Rizauddin bin Ramli\n\nDr. Hawa binti Hishamuddin",
        font_size=12.5,
        bold=True,
        color=C_WHITE,
        margin=(0, 0, 0, 0),
    )
    add_textbox(
        slide,
        0.72,
        5.42,
        3.25,
        0.85,
        text="Dept. of Mechanical & Manufacturing\nEngineering, Faculty of Engineering &\nBuilt Environment (FKAB), UKM",
        font_size=10.5,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        margin=(0, 0, 0, 0),
    )

    # Vertical split inside card
    add_rect(slide, 4.08, 3.92, 0.015, 2.34, fill=C_TEAL, border=None)

    # Group 1 Roster column
    add_textbox(
        slide, 4.26, 3.88, 3.35, 0.28, text="GROUP 1 ROSTER", font_size=10.0, bold=True, color=C_SKY, margin=(0, 0, 0, 0)
    )
    roster_lines = [
        ("Ooi Jiazan  ", "(A200032)"),
        ("Nur 'Ain Jasmeen binti Jamal  ", "(A202511)"),
        ("Muhammad Qayyum Haikal bin Hateem  ", "(A203074)"),
        ("Nur Azreen Ayuni binti Muhamad Faizul  ", "(A203798)"),
    ]
    tb = slide.shapes.add_textbox(Inches(4.26), Inches(4.18), Inches(3.38), Inches(2.15))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, (nm, mat) in enumerate(roster_lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6.5)
        r1 = p.add_run()
        r1.text = nm
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(11.5)
        r1.font.bold = True
        r1.font.color.rgb = C_WHITE
        r2 = p.add_run()
        r2.text = mat
        r2.font.name = FONT_MONO
        r2.font.size = Pt(10.0)
        r2.font.color.rgb = C_SKY

    # GitHub URL bar
    add_textbox(
        slide,
        0.52,
        6.62,
        7.30,
        0.24,
        text="GITHUB REPOSITORY (SCENES · LUA · MATLAB · PYTHON TELEMETRY)",
        font_size=8.8,
        bold=True,
        color=C_SKY,
        margin=(0, 0, 0, 0),
    )
    add_textbox(
        slide,
        0.52,
        6.86,
        7.35,
        0.34,
        text=GITHUB_URL,
        font_size=10.5,
        color=C_WHITE,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )

    # Right hero visual panel
    add_card(slide, 8.48, 0.46, 4.46, 4.82, title="ABB IRB 140 + 150 mm Dispensing Nozzle", accent=C_ORANGE, title_size=12.5)
    add_picture_fit(slide, IMG_DIR / "fig_robot_iso_closeup.png", 8.62, 0.96, 4.18, 4.18)

    # Right bottom quick specs grid (2x2)
    tiles = [
        ("6-DOF", "ABB IRB 140", "±0.03 mm · 810 mm reach", C_TEAL),
        ("1,012 mm", "VDA 355 Flange", "6.0 mm bead · 5.0 mm Z", C_ORANGE),
        ("≤ 0.010°", "MATLAB vs. Sim", "10⁻¹⁴–10⁻¹³ mm FK err", C_NAVY),
        ("4 / 4 PASS", "Watchdog Tests", "188.98 mod/hr Standard", C_GREEN),
    ]
    for i, (val, lbl, sub, col) in enumerate(tiles):
        col_i = i % 2
        row_i = i // 2
        tx = 8.48 + col_i * 2.28
        ty = 5.44 + row_i * 0.92
        add_rect(slide, tx, ty, 2.18, 0.82, fill=C_WHITE, border=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(slide, tx, ty + 0.06, 0.07, 0.70, fill=col, border=None)
        add_textbox(slide, tx + 0.14, ty + 0.05, 1.98, 0.30, val, font_size=14.0, bold=True, color=col, margin=(0, 0, 0, 0))
        add_textbox(slide, tx + 0.14, ty + 0.34, 1.98, 0.22, lbl, font_size=10.5, bold=True, color=C_NAVY, margin=(0, 0, 0, 0))
        add_textbox(slide, tx + 0.14, ty + 0.56, 1.98, 0.22, sub, font_size=9.0, color=C_MUTED, margin=(0, 0, 0, 0))


def build_slide_02_case_study(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Industrial Case Study & Project Objectives",
        "CASE STUDY",
        "Main 1 / 15",
        "Azreen",
        C_TEAL,
    )

    # Top Process Flow Banner (4 stages)
    add_textbox(
        slide, 0.42, 0.88, 12.5, 0.26, text="EV BATTERY PACK SEALING PROCESS LINE (DISCRETE MANUFACTURING)", font_size=10.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0)
    )
    stages = [
        ("1. Housing Prep", "Aluminum enclosure cleaning & surface activation", False),
        ("2. Perimeter Dispensing", "ABB IRB 140 continuous 6.0 mm bead (THIS WORKCELL)", True),
        ("3. Lid Placement", "Top-lid alignment & compression sealing", False),
        ("4. Curing & Test", "Adhesive curing & IP67/IP68 leak verification", False),
    ]
    sw = 2.86
    gap = 0.36
    for i, (st_title, st_sub, active) in enumerate(stages):
        sx = 0.42 + i * (sw + gap)
        sy = 1.18
        fill = C_NAVY if active else C_WHITE
        border = C_ORANGE if active else C_BORDER
        add_rect(slide, sx, sy, sw, 0.96, fill=fill, border=border, border_pt=2.0 if active else 1.0, rounded=True)
        add_textbox(
            slide, sx + 0.12, sy + 0.08, sw - 0.24, 0.30, st_title, font_size=12.5, bold=True, color=C_ORANGE if active else C_NAVY, margin=(0, 0, 0, 0)
        )
        add_textbox(
            slide, sx + 0.12, sy + 0.38, sw - 0.24, 0.52, st_sub, font_size=10.5, color=C_WHITE if active else C_MUTED, margin=(0, 0, 0, 0)
        )
        if i < 3:
            add_textbox(
                slide, sx + sw + 0.03, sy + 0.22, 0.30, 0.45, "➔", font_size=18.0, bold=True, color=C_ORANGE if active else C_TEAL, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0)
            )

    # Bottom Left: VDA 355 Case Study & Automation Classification
    add_card(slide, 0.42, 2.34, 6.12, 4.56, title="VDA 355 EV Module & Process Classification", accent=C_NAVY)

    # Mini dimension callout strip inside left card
    dims = [
        ("355 × 151 × 108", "Module Size (mm)"),
        ("1,012.0 mm", "Flange Perimeter"),
        ("6.0 mm / 5.0 mm", "Bead / Standoff"),
        ("IP67 / IP68", "Ingress Target"),
    ]
    for i, (dv, dl) in enumerate(dims):
        dx = 0.58 + i * 1.46
        add_rect(slide, dx, 2.84, 1.38, 0.74, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.8, rounded=True)
        add_textbox(slide, dx + 0.04, 2.90, 1.30, 0.32, dv, font_size=11.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0))
        add_textbox(slide, dx + 0.04, 3.24, 1.30, 0.28, dl, font_size=9.2, color=C_MUTED, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0))

    add_rich_bullets(
        slide,
        0.58,
        3.74,
        5.80,
        3.05,
        [
            ("Top Flange Elevation: ", "Z = 245.0 mm; nozzle tracks Z = 250.0 mm at 100.0 mm/s with fixed 90° vertical orientation."),
            ("Sealing Criticality: ", "Void-free continuous bead required to block dust and moisture ingress in EV traction packs."),
            ("Discrete Manufacturing: ", "Standardized individual VDA 355 modules sealed as distinct units prior to pack assembly."),
            ("Programmable Automation: ", "Software-defined paths and watchdog tolerances adapt to new module sizes without mechanical re-tooling."),
        ],
        font_size=13.5,
        space_after=8.0,
    )

    # Bottom Right: 4 Crisp Objectives
    add_card(slide, 6.76, 2.34, 6.15, 4.56, title="Project Engineering Objectives", accent=C_ORANGE)
    objs = [
        ("01", "Workcell Modeling", "Build a 3D CoppeliaSim EDU cell integrating the ABB IRB 140, 10 m indexing conveyor, and optical sensor interlock."),
        ("02", "Kinematic Derivation & Verification", "Formulate Standard DH, analytical FK, and decoupled IK; cross-validate MATLAB solutions against CoppeliaSim V4."),
        ("03", "Closed-Loop FSM & Watchdog Control", "Implement a 6-state Lua FSM with Jacobian DLS IK, dynamic (cx, cy) centering, and [0.70, 1.60] ud spacing protection."),
        ("04", "Quantitative Telemetry Validation", "Evaluate throughput, path geometry, speed stability, and joint limits across 4 spacing scenarios using Python."),
    ]
    for i, (num, ot, od) in enumerate(objs):
        oy = 2.86 + i * 0.96
        add_rect(slide, 6.94, oy, 5.79, 0.84, fill=C_ROW_ALT if i % 2 == 0 else C_WHITE, border=C_BORDER, border_pt=0.8, rounded=True)
        add_pill(slide, 7.06, oy + 0.22, 0.48, 0.40, num, fill=C_NAVY if i % 2 == 0 else C_TEAL, text_color=C_WHITE, font_size=12.0)
        add_textbox(slide, 7.66, oy + 0.06, 4.96, 0.28, ot, font_size=13.0, bold=True, color=C_NAVY, margin=(0, 0, 0, 0))
        add_textbox(slide, 7.66, oy + 0.34, 4.96, 0.46, od, font_size=11.5, color=C_TEXT, margin=(0, 0, 0, 0))


def build_slide_03_robot_selection(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Manipulator Selection & ABB IRB 140 Specifications",
        "ROBOT SELECTION",
        "Main 2 / 15",
        "Azreen",
        C_TEAL,
    )

    # Left Top: 4-Type Manipulator Comparison Table
    add_textbox(slide, 0.42, 0.88, 6.50, 0.26, "MANIPULATOR CONFIGURATION TRADE-OFF", font_size=10.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0))
    add_table(
        slide,
        0.42,
        1.16,
        6.56,
        2.94,
        headers=["Criteria", "Cartesian", "SCARA", "Delta", "Articulated (Sel.)"],
        rows=[
            ["Typical DOF", "3", "4", "3–4", "6"],
            ["Movement", "Linear", "Planar", "Parallel", "Flexible 3D"],
            ["Orientation Flex.", "Low", "Moderate", "Limited", "High"],
            ["Operating Speed", "High", "High", "Very high", "High"],
            ["Workspace", "Rectangular", "Cylindrical", "Dome", "Complex 3D"],
            ["Dispensing Fit", "Suitable", "Suitable", "App-dep.", "Highly suitable"],
        ],
        col_widths=[1.45, 1.05, 1.05, 1.05, 1.55],
        font_size=11.0,
        header_size=11.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_col=4,
    )

    # Left Bottom: Key Specs KPIs + Justification
    add_card(slide, 0.42, 4.26, 6.56, 2.64, title="ABB IRB 140 Key Specs (3HAC041346-001)", accent=C_ORANGE)
    kpis = [
        ("6 kg", "Payload"),
        ("810 mm", "Reach (A5)"),
        ("±0.03 mm", "ISO 9283 Rep."),
        ("IP67", "Protection"),
    ]
    for i, (kv, kl) in enumerate(kpis):
        kx = 0.56 + i * 1.59
        add_rect(slide, kx, 4.74, 1.50, 0.72, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.8, rounded=True)
        add_textbox(slide, kx + 0.04, 4.78, 1.42, 0.34, kv, font_size=14.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0))
        add_textbox(slide, kx + 0.04, 5.14, 1.42, 0.24, kl, font_size=10.0, color=C_MUTED, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0))

    add_rich_bullets(
        slide,
        0.56,
        5.56,
        6.28,
        1.26,
        [
            ("Dynamic Rating: ", "Max TCP speed 2.5 m/s, accel 20 m/s², manipulator mass 98 kg."),
            ("Selection Basis: ", "3-axis spherical wrist enables decoupled IK for 90° nozzle control, 3D enclosure flexibility, and native CoppeliaSim EDU commissioning."),
        ],
        font_size=12.5,
        space_after=4.5,
    )

    # Right: Annotated Robot Figure Card + Joint Ranges
    add_card(slide, 7.18, 0.96, 5.73, 5.94, title="Annotated Kinematic Breakdown (d6 = 215.0 mm)", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "fig_robot_annotated.png", 7.34, 1.44, 5.41, 3.68)

    add_textbox(
        slide,
        7.34,
        5.20,
        5.41,
        0.28,
        "Links (mm): d1 = 352, a1 = 70, a2 = 360, d4 = 380, Flange = 65, Nozzle = 150",
        font_size=10.2,
        bold=True,
        color=C_NAVY_MID,
        align=PP_ALIGN.CENTER,
        margin=(0, 0, 0, 0),
    )

    # Compact 6-joint range & max-speed strip
    add_table(
        slide,
        7.34,
        5.56,
        5.41,
        1.20,
        headers=["J1", "J2", "J3", "J4", "J5", "J6"],
        rows=[
            ["±180°", "+110/-90°", "+50/-230°", "±200°", "±115°", "±400°"],
            ["200°/s", "200°/s", "260°/s", "360°/s", "360°/s", "450°/s"],
        ],
        col_widths=[1, 1, 1, 1, 1, 1],
        font_size=9.5,
        header_size=10.0,
        col_aligns=[PP_ALIGN.CENTER] * 6,
        header_fill=C_NAVY_MID,
    )


def build_slide_04_dh_model(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Standard DH Model & Coordinate Geometry",
        "KINEMATICS",
        "Main 3 / 15",
        "Qayyum",
        C_NAVY_MID,
    )

    # Left: DH Frame Figure Card
    add_card(slide, 0.42, 0.96, 5.45, 5.94, title="Standard DH Frames at Zero Calibration Pose", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "fig3_1_irb140_dh_frames.png", 0.58, 1.46, 5.13, 4.78)
    add_textbox(
        slide,
        0.58,
        6.32,
        5.13,
        0.48,
        "Zero-calibration TCP = (665, 0, 712) mm with d6 = 215 mm.\nCrossed circles indicate +Y joint axes directed into the XZ plane.",
        font_size=10.5,
        color=C_MUTED,
        align=PP_ALIGN.CENTER,
        margin=(0, 0, 0, 0),
    )

    # Right Top: 6-Row Standard DH Parameter Table
    add_textbox(slide, 6.08, 0.92, 6.82, 0.26, "STANDARD DENAVIT–HARTENBERG (DH) PARAMETER TABLE", font_size=10.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0))
    add_table(
        slide,
        6.08,
        1.20,
        6.83,
        3.22,
        headers=["Joint i", "θi (DH, rad)", "di (mm)", "ai (mm)", "αi (rad)"],
        rows=[
            ["1 (Base Yaw)", "θ1", "352", "70", "−π/2"],
            ["2 (Shoulder)", "θ2 − π/2", "0", "360", "0"],
            ["3 (Elbow)", "θ3", "0", "0", "−π/2"],
            ["4 (Forearm)", "θ4", "380", "0", "+π/2"],
            ["5 (Wrist Pitch)", "θ5", "0", "0", "−π/2"],
            ["6 (Tool / TCP)", "θ6", "215*", "0", "0"],
        ],
        col_widths=[1.75, 1.35, 1.15, 1.10, 1.15],
        font_size=12.0,
        header_size=12.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        mono_cols={1, 2, 3, 4},
    )
    add_textbox(
        slide,
        6.08,
        4.48,
        6.83,
        0.28,
        "*d6 = 65 mm flange + 150 mm nozzle = 215.0 mm (consistent in MATLAB & CoppeliaSim).",
        font_size=10.2,
        italic=True,
        color=C_ORANGE,
        margin=(0, 0, 0, 0),
    )

    # Right Bottom: Zero-Pose Coordinate Frame Origins Table + Chain
    add_card(slide, 6.08, 4.86, 6.83, 2.04, title="Zero-Pose Frame Origins & Homogeneous Chain", accent=C_TEAL)
    add_table(
        slide,
        6.22,
        5.32,
        4.22,
        1.46,
        headers=["Frame", "Origin (X, Y, Z) mm", "Physical Point"],
        rows=[
            ["{0} Base", "(0, 0, 0)", "Pedestal plane"],
            ["{1} / {2,3}", "(70,0,352) / (70,0,712)", "Shoulder / Elbow"],
            ["{4,5} Wrist", "(450, 0, 712)", "Spherical wrist"],
            ["{6} TCP", "(665, 0, 712)", "Nozzle tip (+215)"],
        ],
        col_widths=[1.05, 1.75, 1.42],
        font_size=10.0,
        header_size=10.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT],
        mono_cols={1},
        header_fill=C_NAVY_MID,
    )
    add_rect(slide, 10.56, 5.32, 2.22, 1.46, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.8, rounded=True)
    add_textbox(
        slide,
        10.66,
        5.42,
        2.02,
        1.28,
        "Kinematic Chain:\nT0⁶ = A1·A2·A3\n      ·A4·A5·A6\n\nDownward Nozzle:\nR0⁶ = diag(1,−1,−1)",
        font_size=10.5,
        bold=True,
        color=C_NAVY,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )


def build_slide_05_fk_ik(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Forward (T0⁶) & Decoupled Inverse Kinematics",
        "KINEMATICS",
        "Main 4 / 15",
        "Qayyum",
        C_NAVY_MID,
    )

    # Left Card: Forward Kinematics
    add_card(slide, 0.42, 0.96, 6.12, 3.84, title="Forward Kinematics — Arm Chain (T0³) & TCP (P0⁶)", accent=C_NAVY)

    add_textbox(
        slide, 0.58, 1.44, 5.80, 0.28, "Spherical Wrist Center Pw (extending d4 = 380 mm along z3):", font_size=12.0, bold=True, color=C_TEAL, margin=(0, 0, 0, 0)
    )
    add_rect(slide, 0.58, 1.76, 5.80, 1.12, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.9, rounded=True)
    add_textbox(
        slide,
        0.74,
        1.86,
        5.50,
        0.96,
        "Pwx = c1 · (70 + 360·s2 + 380·c23)\nPwy = s1 · (70 + 360·s2 + 380·c23)\nPwz = 352 + 360·c2 − 380·s23",
        font_size=13.5,
        bold=True,
        color=C_NAVY,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )

    add_textbox(
        slide, 0.58, 3.00, 5.80, 0.28, "Nozzle TCP Position P0⁶ (d6 = 215 mm along tool z6):", font_size=12.0, bold=True, color=C_TEAL, margin=(0, 0, 0, 0)
    )
    add_rect(slide, 0.58, 3.30, 5.80, 0.54, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.9, rounded=True)
    add_textbox(
        slide,
        0.74,
        3.40,
        5.50,
        0.36,
        "P0⁶ = Pw + 215 · R0⁶ · [0, 0, 1]ᵀ",
        font_size=13.5,
        bold=True,
        color=C_NAVY,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )

    add_rich_bullets(
        slide,
        0.58,
        3.94,
        5.80,
        0.80,
        [
            ("Vertical Nozzle Condition: ", "θ4 = 0° and θ2 + θ3 + θ5 = 90° enforce z6 = [0, 0, −1]ᵀ strictly downward across the flange."),
        ],
        font_size=12.5,
        space_after=2.0,
    )

    # Right Card: Decoupled Inverse Kinematics
    add_card(slide, 6.76, 0.96, 6.15, 3.84, title="Decoupled Inverse Kinematics (Spherical Wrist)", accent=C_ORANGE)

    add_textbox(
        slide, 6.92, 1.44, 5.82, 0.28, "1. Position Sub-Problem (Joints 1–3 via Law of Cosines):", font_size=12.0, bold=True, color=C_ORANGE, margin=(0, 0, 0, 0)
    )
    add_rect(slide, 6.92, 1.76, 5.82, 1.64, fill=C_TINT_ORANGE, border=C_BORDER, border_pt=0.9, rounded=True)
    add_textbox(
        slide,
        7.06,
        1.84,
        5.56,
        1.50,
        "Pw = P0⁶ − 215·[0, 0, −1]ᵀ   →  θ1 = atan2(Pwy, Pwx)\nr  = √(Pwx² + Pwy²) − 70,    s  = Pwz − 352\ncos β = (r² + s² − 360² − 380²) / (2 · 360 · 380)\nθ3 = β − 90°   (positive elbow-up root)\nθ2 = atan2(r, s) − atan2(380·sin β, 360 + 380·cos β)",
        font_size=12.0,
        bold=True,
        color=C_NAVY,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )

    add_textbox(
        slide, 6.92, 3.50, 5.82, 0.28, "2. Orientation Sub-Problem (Joints 4–6, R0⁶ = diag(1, −1, −1)):", font_size=12.0, bold=True, color=C_TEAL, margin=(0, 0, 0, 0)
    )
    add_rect(slide, 6.92, 3.80, 5.82, 0.84, fill=C_TINT_TEAL, border=C_BORDER, border_pt=0.9, rounded=True)
    add_textbox(
        slide,
        7.06,
        3.88,
        5.56,
        0.68,
        "R3⁶ = (R0³)ᵀ · R0⁶  ⇒  Direct closed-form wrist angles:\nθ4 = 0°,   θ5 = 90° − θ2 − θ3,   θ6 = θ1",
        font_size=12.5,
        bold=True,
        color=C_NAVY,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )

    # Bottom Full-Width Strip: Worked Corner 1 Verification
    add_card(slide, 0.42, 4.98, 12.49, 1.92, title="Worked Analytical Check — Module 1, Corner 1 Target: (424.5, −183.4, 250.0) mm", accent=C_GREEN)

    steps = [
        ("Wrist Center Pw", "(424.5, −183.4, 465.0) mm\nθ1 = −23.366°"),
        ("Planar Reach", "r = 392.42 mm\ns = 113.00 mm"),
        ("Elbow-Up Root", "cos β = −0.3919 → β = 113.075°\nθ2 = 15.057°,  θ3 = 23.075°"),
        ("Spherical Wrist & FK Check", "θ4 = 0.000°, θ5 = 51.868°, θ6 = −23.366°\nθ2+θ3+θ5 = 90.000°  |  FK Err: 8.04e−14 mm"),
    ]
    widths = [2.70, 2.15, 3.05, 3.92]
    cx = 0.58
    for i, (st, sv) in enumerate(steps):
        w = widths[i]
        is_last = i == 3
        add_rect(slide, cx, 5.46, w, 1.28, fill=C_TINT_GREEN if is_last else C_ROW_ALT, border=C_GREEN if is_last else C_BORDER, border_pt=1.2 if is_last else 0.8, rounded=True)
        add_textbox(slide, cx + 0.10, 5.54, w - 0.20, 0.28, st, font_size=11.5, bold=True, color=C_GREEN if is_last else C_NAVY, margin=(0, 0, 0, 0))
        add_textbox(slide, cx + 0.10, 5.84, w - 0.20, 0.82, sv, font_size=11.0, bold=is_last, color=C_TEXT, font_name=FONT_MONO, margin=(0, 0, 0, 0))
        cx += w + 0.12


def build_slide_06_matlab_verification(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "MATLAB Analytical vs. CoppeliaSim V4 Verification",
        "VERIFICATION",
        "Main 5 / 15",
        "Qayyum",
        C_GREEN,
    )

    # Top 4 KPI Tiles
    kpis = [
        ("5.68e−14 – 1.42e−13", "MATLAB FK Residual (mm)", "Orient. error ≤ 2.29e−16", C_TEAL, 16.5),
        ("0.010°", "Max |Δq| (24 Joints)", "MATLAB vs. CoppeliaSim V4", C_GREEN, 21.0),
        ("0.043 mm", "Mean CoppeliaSim FK Err", "Range: 0.030 – 0.057 mm", C_NAVY, 20.0),
        ("(+69, 0, −77.1)", "J1 Axis Offset (mm)", "Plus J2, J3, J5 sign flip", C_ORANGE, 16.5),
    ]
    for i, (val, lbl, sub, col, vsz) in enumerate(kpis):
        add_kpi_tile(slide, 0.42 + i * 3.16, 0.96, 3.00, 1.06, val, lbl, sub, accent=col, value_size=vsz)

    # Bottom Left: MATLAB Command Window Screenshot + Scene Mapping Notes
    add_card(slide, 0.42, 2.18, 6.45, 4.72, title="MATLAB Command Window Verification Output", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "fig3_2_matlab_fk_ik_verification.png", 0.56, 2.66, 6.17, 2.98)
    add_rect(slide, 0.56, 5.74, 6.17, 1.02, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.8, rounded=True)
    add_rich_bullets(
        slide,
        0.66,
        5.80,
        5.98,
        0.92,
        [
            ("Reconciled Scene Conventions: ", "/IRB140 root at (0, 0, 0); J1 axis origin at (+69.0, 0.0, −77.1) mm."),
            ("Pitch Sign Alignment: ", "Inverted positive rotation signs on J2, J3, and J5 vs. Standard DH."),
        ],
        font_size=11.5,
        space_after=3.5,
        margin=(0.02, 0.02, 0.01, 0.01),
    )

    # Bottom Right: 4-Corner Reconciliation Table
    add_card(slide, 7.06, 2.18, 5.85, 4.72, title="4-Corner Reconciliation Summary (Module 1)", accent=C_GREEN)
    add_table(
        slide,
        7.20,
        2.68,
        5.57,
        2.84,
        headers=["Corner", "Target (X, Y, Z) mm", "MATLAB FK", "CSim FK", "Max |Δq|"],
        rows=[
            ["C1", "(424.5, −183.4, 250.0)", "8.04e−14", "0.030 mm", "0.008°"],
            ["C2", "(575.5, −183.4, 250.0)", "1.42e−13", "0.044 mm", "0.005°"],
            ["C3", "(575.5, +171.6, 250.0)", "8.04e−14", "0.041 mm", "0.007°"],
            ["C4", "(424.5, +171.6, 250.0)", "5.68e−14", "0.057 mm", "0.010°"],
        ],
        col_widths=[0.65, 2.05, 0.98, 0.98, 0.90],
        font_size=10.5,
        header_size=10.5,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_col=4,
        mono_cols={1, 2, 3, 4},
    )
    add_rich_bullets(
        slide,
        7.20,
        5.64,
        5.57,
        1.16,
        [
            ("Double-Precision Closure: ", "Analytical FK reproduces every corner to 10⁻¹⁴–10⁻¹³ mm."),
            ("Sim-to-Math Match: ", "All 24 joint angles agree within 0.010° (full matrix in Appendix C)."),
        ],
        font_size=12.0,
        space_after=4.5,
    )


def build_slide_07_workcell_setup(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "3D Conveyor-Integrated Workcell Setup",
        "WORKCELL",
        "Main 6 / 15",
        "Jiazan",
        C_ORANGE,
    )

    # Top Left: Full Isometric Workcell
    add_card(slide, 0.42, 0.96, 7.62, 4.02, title="CoppeliaSim EDU Isometric Workcell Overview", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "fig4_1_workcell_isometric.png", 0.56, 1.42, 7.34, 3.44)

    # Top Right: Dispensing Bead Close-Up
    add_card(slide, 8.24, 0.96, 4.67, 4.02, title="Dispensing Bead & 5.0 mm Standoff", accent=C_ORANGE)
    add_picture_fit(slide, IMG_DIR / "figB_2a_dispensing_bead_closeup.png", 8.38, 1.42, 4.39, 3.10)
    add_textbox(
        slide,
        8.38,
        4.56,
        4.39,
        0.34,
        "6.0 mm module-parented bead deposited at Z = 250.0 mm (90°).",
        font_size=10.5,
        bold=True,
        color=C_NAVY_MID,
        align=PP_ALIGN.CENTER,
        margin=(0, 0, 0, 0),
    )

    # Bottom Strip: 5 Workcell Parameter Cards
    cards = [
        ("Conveyor Belt", "10 m Belt · 200 mm/s", "Kinematic indexing conveyor (efficientConveyor)", C_NAVY),
        ("Workpiece Batch", "5 × VDA 355 Modules", "355 × 151 × 108 mm; 1.00 ud = 700 mm pitch", C_TEAL),
        ("Optical Interlock", "Station_Sensor (Y = 0)", "−X beam detects arrival, triggers halt & capture", C_ORANGE),
        ("Dispense Standoff", "5.0 mm (Z = 250 mm)", "150 mm vertical nozzle; 100.0 mm/s TCP speed", C_NAVY_MID),
        ("Bead Persistence", "6.0 mm Parented Bead", "Drawn directly onto active module; moves downstream", C_GREEN),
    ]
    cw = 2.38
    cg = 0.145
    for i, (ct, cv, cd, col) in enumerate(cards):
        cx = 0.42 + i * (cw + cg)
        add_rect(slide, cx, 5.16, cw, 1.74, fill=C_WHITE, border=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(slide, cx + 0.02, 5.18, cw - 0.04, 0.07, fill=col, border=None)
        add_textbox(slide, cx + 0.12, 5.30, cw - 0.24, 0.26, ct.upper(), font_size=9.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0))
        add_textbox(slide, cx + 0.12, 5.58, cw - 0.24, 0.34, cv, font_size=12.5, bold=True, color=col, margin=(0, 0, 0, 0))
        add_textbox(slide, cx + 0.12, 5.96, cw - 0.24, 0.84, cd, font_size=11.0, color=C_TEXT, margin=(0, 0, 0, 0))


def build_slide_08_fsm_watchdog(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Closed-Loop FSM, Jacobian DLS IK & Dual Watchdog",
        "CONTROL LOGIC",
        "Main 7 / 15",
        "Jiazan",
        C_ORANGE,
    )

    # Dominant Left/Main Space for fig4_2_fsm_watchdog_architecture.png
    add_card(slide, 0.42, 0.96, 8.62, 5.94, title="Closed-Loop 6-State FSM & Safety Watchdog Architecture", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "fig4_2_fsm_watchdog_architecture.png", 0.54, 1.42, 8.38, 5.38)

    # Right Callout Column (4 clean cards)
    callouts = [
        (
            "6-State FSM Sequence",
            "STARTUP_CHECK → INFEED_START → SETTLE (0.25 s) → DISPENSE (8 segs) → INDEX → STANDBY",
            C_NAVY,
            C_TINT_BLUE,
        ),
        (
            "Online Jacobian DLS IK",
            "Custom 6-DOF Damped Least Squares solver (λ = 0.03, max 50 iter/step) locks 90° vertical nozzle at Z = 250.0 mm.",
            C_TEAL,
            C_TINT_TEAL,
        ),
        (
            "Dynamic (cx, cy) Centering",
            "Optical Station_Sensor halts belt and captures each module's live centroid before generating the 8-segment perimeter path.",
            C_NAVY_MID,
            C_WHITE,
        ),
        (
            "Dual-Threshold Watchdog",
            "Valid window: [0.70, 1.60] ud (490–1,120 mm).\n• < 0.70 ud  →  JAM halt + Home lock\n• > 1.60 ud  →  EMPTY standby + Home lock",
            C_ORANGE,
            C_TINT_ORANGE,
        ),
    ]
    cy = 0.96
    heights = [1.34, 1.42, 1.38, 1.50]
    for (ct, cd, acc, bg), ch in zip(callouts, heights):
        add_rect(slide, 9.22, cy, 3.69, ch, fill=bg, border=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(slide, 9.22, cy + 0.06, 0.08, ch - 0.12, fill=acc, border=None)
        add_textbox(slide, 9.40, cy + 0.08, 3.40, 0.28, ct, font_size=12.5, bold=True, color=acc, margin=(0, 0, 0, 0))
        add_textbox(slide, 9.40, cy + 0.38, 3.40, ch - 0.44, cd, font_size=11.5, color=C_TEXT, margin=(0, 0, 0, 0))
        cy += ch + 0.10


def build_slide_09_demo_valid(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Simulation Demo 1 (2.0×): Valid Production Runs",
        "LIVE DEMO",
        "Main 8 / 15",
        "Jiazan",
        C_GREEN,
    )

    # Left Card: Scenario 1 Standard
    add_card(slide, 0.42, 0.96, 6.14, 5.94, title="Scenario 1 — Standard (1.00 ud)", accent=C_GREEN, title_right_pad=1.80)
    add_pill(slide, 4.70, 1.11, 1.70, 0.30, "PASS · 5/5 COMPLETE", fill=C_GREEN, font_size=9.5)
    add_rect(slide, 0.58, 1.52, 5.82, 3.24, fill=C_NAVY, border=C_BORDER, border_pt=1.0, rounded=False)
    add_picture_fit(slide, GIF_DIR / "Scenario1_Standard_Iso_CloseUp_2x.gif", 0.62, 1.56, 5.74, 3.16)

    add_rich_bullets(
        slide,
        0.58,
        4.90,
        5.82,
        1.88,
        [
            ("Uniform Pitch: ", "1.00 ud (700.0 mm C-to-C) across all 5 VDA 355 modules."),
            ("Verified Production: ", "95.25 s active batch | 19.05 s/mod takt | 188.98 mod/hr."),
            ("Clean Completion: ", "Enters STANDBY via EMPTY watchdog at 1.61 ud (1,130 mm) after Module 5."),
        ],
        font_size=13.0,
        space_after=6.5,
    )

    # Right Card: Scenario 2 Irregular
    add_card(slide, 6.77, 0.96, 6.14, 5.94, title="Scenario 2 — Irregular (0.75–1.40 ud)", accent=C_TEAL, title_right_pad=1.80)
    add_pill(slide, 11.05, 1.11, 1.70, 0.30, "PASS · 5/5 COMPLETE", fill=C_TEAL, font_size=9.5)
    add_rect(slide, 6.93, 1.52, 5.82, 3.24, fill=C_NAVY, border=C_BORDER, border_pt=1.0, rounded=False)
    add_picture_fit(slide, GIF_DIR / "Scenario2_Irregular_Iso_CloseUp_2x.gif", 6.97, 1.56, 5.74, 3.16)

    add_rich_bullets(
        slide,
        6.93,
        4.90,
        5.82,
        1.88,
        [
            ("Varying Pitches: ", "0.80, 1.40, 0.75, 1.20 ud — all inside [0.70, 1.60] ud window."),
            ("Dynamic Centering: ", "Live (cx, cy) capture keeps every bead centered on the top flange."),
            ("Throughput Resilience: ", "96.00 s batch | 187.50 mod/hr — only 0.78% drop vs. Standard."),
        ],
        font_size=13.0,
        space_after=6.5,
    )


def build_slide_10_demo_faults(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Simulation Demo 2 (2.0×): Safety Watchdog Halts",
        "SAFETY DEMO",
        "Main 9 / 15",
        "Jiazan",
        C_RED,
    )

    # Left Card: Scenario 3 Abnormal_Small (JAM)
    add_card(slide, 0.42, 0.96, 6.14, 5.94, title="Scenario 3 — Abnormal_Small (0.58 ud)", accent=C_RED, title_right_pad=1.95)
    add_pill(slide, 4.56, 1.11, 1.84, 0.30, "JAM HALT · HOME LOCK", fill=C_RED, font_size=9.5)
    add_rect(slide, 0.58, 1.52, 5.82, 3.24, fill=C_NAVY, border=C_RED, border_pt=1.2, rounded=False)
    add_picture_fit(slide, GIF_DIR / "Scenario3_Abnormal_Small_Iso_CloseUp_2x.gif", 0.62, 1.56, 5.74, 3.16)

    add_rich_bullets(
        slide,
        0.58,
        4.90,
        5.82,
        1.88,
        [
            ("Fault Injection: ", "M3 spaced at 0.58 ud (50 mm scene gap), below 0.70 ud minimum."),
            ("Watchdog Trigger: ", "JAM detected at 0.56 ud (40 mm logged gap) after 2 modules (36.60 s)."),
            ("Safe Action: ", "Conveyor stops immediately; /IRB140 locks at safe Home pose."),
        ],
        font_size=13.0,
        space_after=6.5,
    )

    # Right Card: Scenario 4 Abnormal_Large (EMPTY)
    add_card(slide, 6.77, 0.96, 6.14, 5.94, title="Scenario 4 — Abnormal_Large (2.01 ud)", accent=C_AMBER, title_right_pad=1.80)
    add_pill(slide, 11.05, 1.11, 1.70, 0.30, "EMPTY · STANDBY", fill=C_AMBER, font_size=9.5)
    add_rect(slide, 6.93, 1.52, 5.82, 3.24, fill=C_NAVY, border=C_AMBER, border_pt=1.2, rounded=False)
    add_picture_fit(slide, GIF_DIR / "Scenario4_Abnormal_Large_Iso_CloseUp_2x.gif", 6.97, 1.56, 5.74, 3.16)

    add_rich_bullets(
        slide,
        6.93,
        4.90,
        5.82,
        1.88,
        [
            ("Fault Injection: ", "M3 spaced at 2.01 ud (1,050 mm scene gap), above 1.60 ud limit."),
            ("Watchdog Trigger: ", "EMPTY timeout at 1.63 ud (1,140 mm travel) after 2 modules (41.10 s)."),
            ("Safe Action: ", "Belt halts automatically in STANDBY; avoids idle running & dry cycles."),
        ],
        font_size=13.0,
        space_after=6.5,
    )


def build_slide_11_throughput(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Cycle Time, Takt & Production Throughput",
        "TELEMETRY",
        "Main 10 / 15",
        "Ain",
        C_TEAL,
    )

    # Left: Batch Processing Time Plot + Key Takeaways
    add_card(slide, 0.42, 0.96, 5.88, 4.46, title="Active Batch Processing Time Across Scenarios", accent=C_NAVY)
    add_picture_fit(slide, PLOT_DIR / "13_Batch_Processing_Time.png", 0.56, 1.42, 5.60, 3.86)

    add_rect(slide, 0.42, 5.56, 5.88, 1.34, fill=C_TINT_TEAL, border=C_TEAL, border_pt=1.0, rounded=True)
    add_rich_bullets(
        slide,
        0.56,
        5.66,
        5.60,
        1.16,
        [
            ("Dispense Repeatability: ", "Exact 10.15 s mean dispense duration across all 4 runs."),
            ("Irregular Feed Sensitivity: ", "Valid spacing (0.75–1.40 ud) lowers throughput by just 0.78% (188.98 → 187.50 mod/hr)."),
        ],
        font_size=12.5,
        space_after=5.0,
    )

    # Right Top: 3 KPI Tiles
    kpis = [
        ("95.25 s", "Standard Batch", "5/5 modules complete", C_NAVY),
        ("19.05 s", "Avg Line Takt", "10.15 s dispense / mod", C_TEAL),
        ("188.98", "Modules / hr", "0.78% drop on Irregular", C_ORANGE),
    ]
    for i, (kv, kl, ks, kc) in enumerate(kpis):
        add_kpi_tile(slide, 6.50 + i * 2.18, 0.96, 2.06, 1.12, kv, kl, ks, accent=kc, value_size=19.5)

    # Right Middle: 4-Scenario Summary Table
    add_card(slide, 6.50, 2.24, 6.41, 3.32, title="Quantitative Production & Watchdog Summary", accent=C_NAVY_MID)
    add_table(
        slide,
        6.64,
        2.72,
        6.13,
        2.68,
        headers=["Scenario", "Mods", "Batch (s)", "Disp. (s)", "Takt (s)", "Rate (/hr)"],
        rows=[
            ["Standard", "5", "95.25", "10.15", "19.05", "188.98"],
            ["Irregular", "5", "96.00", "10.15", "19.20", "187.50"],
            ["Abn. Small", "2", "36.60", "10.15", "18.30*", "196.72*"],
            ["Abn. Large", "2", "41.10", "10.15", "20.55*", "175.18*"],
        ],
        col_widths=[1.42, 0.65, 1.00, 0.96, 0.98, 1.12],
        font_size=11.5,
        header_size=11.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        mono_cols={1, 2, 3, 4, 5},
    )

    # Right Bottom: Explicit Short-Batch Caveat Box
    add_rect(slide, 6.50, 5.70, 6.41, 1.20, fill=C_TINT_ORANGE, border=C_ORANGE, border_pt=1.0, rounded=True)
    add_textbox(
        slide,
        6.64,
        5.78,
        6.13,
        1.06,
        "*Short-Batch Caveat: Abnormal Small (JAM at 0.56 ud / 40 mm) and Abnormal Large (EMPTY at 1.63 ud / 1,140 mm) terminate after 2 modules when the watchdog triggers. Their takt and hourly rates reflect truncated runs, not steady-state 5-module production.",
        font_size=11.2,
        color=C_TEXT,
        margin=(0, 0, 0, 0),
    )


def build_slide_12_tcp_precision(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "TCP Path Precision & Velocity Stability",
        "TELEMETRY",
        "Main 11 / 15",
        "Ain",
        C_TEAL,
    )

    # Top KPI Bar (4 tiles)
    kpis = [
        ("151.001 × 355.000", "Mean Path (mm)", "≤ 0.0010 mm X · ≤ 0.0002 mm Y", C_NAVY, 15.5),
        ("0.001 mm", "Max |ΔZ| Standoff", "Mean Z = 249.9999 mm", C_GREEN, 19.5),
        ("98.97 mm/s", "Mean TCP Speed", "Target: 100.0 mm/s", C_TEAL, 19.5),
        ("98.53%", "Speed In-Band", "Within 95–105 mm/s (all 4 runs)", C_ORANGE, 19.5),
    ]
    for i, (kv, kl, ks, kc, vsz) in enumerate(kpis):
        add_kpi_tile(slide, 0.42 + i * 3.16, 0.96, 3.00, 1.06, kv, kl, ks, accent=kc, value_size=vsz)

    # Bottom Left: X-Y Dispensing Trajectory
    add_card(slide, 0.42, 2.18, 5.75, 4.72, title="Standard X–Y Dispensing Trajectory (5 Modules)", accent=C_NAVY)
    add_picture_fit(slide, PLOT_DIR / "03_Standard_Dispensing_Trajectory.png", 0.56, 2.66, 5.47, 3.62)
    add_textbox(
        slide,
        0.56,
        6.34,
        5.47,
        0.48,
        "Closed 151.0 × 355.0 mm perimeter verified on all 5 modules; minor vertical spread reflects dynamic (cx, cy) flange centering.",
        font_size=11.0,
        color=C_MUTED,
        margin=(0, 0, 0, 0),
    )

    # Bottom Right: TCP Velocity Profile
    add_card(slide, 6.37, 2.18, 6.54, 4.72, title="Standard TCP Dispensing Velocity vs. Time", accent=C_TEAL)
    add_picture_fit(slide, PLOT_DIR / "05_Standard_TCP_Velocity.png", 6.51, 2.66, 6.26, 3.62)
    add_textbox(
        slide,
        6.51,
        6.34,
        6.26,
        0.48,
        "Steady 100.0 mm/s plateaus (98.53% in 95–105 mm/s). Diagonal drops bridge indexing gaps; 20 mm/s dips are 50 ms end-of-edge remainders on 151 mm sides.",
        font_size=11.0,
        color=C_MUTED,
        margin=(0, 0, 0, 0),
    )


def build_slide_13_joint_envelopes(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Joint Envelopes & Wrist-Singularity Margin",
        "TELEMETRY",
        "Main 12 / 15",
        "Ain",
        C_GREEN,
    )

    # Top Left: Joint Movement Trajectories
    add_card(slide, 0.42, 0.96, 6.14, 3.92, title="Standard J1–J6 Joint Trajectories (5 Modules)", accent=C_NAVY)
    add_picture_fit(slide, PLOT_DIR / "09_Standard_Joint_Movement.png", 0.56, 1.42, 5.86, 3.34)

    # Top Right: Joint Range Comparison
    add_card(slide, 6.76, 0.96, 6.15, 3.92, title="All-Scenario Joint Operating Range Comparison", accent=C_TEAL)
    add_picture_fit(slide, PLOT_DIR / "10_Joint_Range_Comparison.png", 6.90, 1.42, 5.87, 3.34)

    # Bottom Left: Compact 6-Joint All-Scenario Envelope Table
    add_table(
        slide,
        0.42,
        5.04,
        8.05,
        1.86,
        headers=["Joint", "All-Scenario Envelope (°)", "ABB IRB 140 Limit (°)", "Status"],
        rows=[
            ["J1 / J6", "−27.69 to +26.51 (J6 = J1)", "±180 / ±400", "PASS"],
            ["J2", "−19.53 to +9.03", "−90 to +110", "PASS"],
            ["J3", "−34.86 to −3.61", "−230 to +50", "PASS"],
            ["J4", "0.00 to 0.00 (locked)", "−200 to +200", "PASS"],
            ["J5", "−66.86 to −63.42", "−115 to +115", "PASS"],
        ],
        col_widths=[1.10, 3.25, 2.35, 1.05],
        font_size=10.5,
        header_size=10.5,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        mono_cols={1, 2},
    )

    # Bottom Right: Singularity & Verification Highlight Card
    add_rect(slide, 8.66, 5.04, 4.25, 1.86, fill=C_TINT_GREEN, border=C_GREEN, border_pt=1.2, rounded=True)
    add_pill(slide, 8.82, 5.16, 1.68, 0.30, "24 / 24 PASS", fill=C_GREEN, font_size=10.5)
    add_textbox(slide, 10.60, 5.18, 2.20, 0.28, "All 4 Scenarios", font_size=11.0, bold=True, color=C_NAVY, margin=(0, 0, 0, 0))
    add_rich_bullets(
        slide,
        8.80,
        5.54,
        3.98,
        1.28,
        [
            ("Yaw Cancellation: ", "J4 = 0.00° and J6 = J1 identically across every module."),
            ("Singularity Safety: ", "J5 stays in [−66.86°, −63.42°], keeping ≥ 63.42° margin from J5 = 0°."),
        ],
        font_size=11.8,
        space_after=4.5,
        margin=(0.02, 0.02, 0.02, 0.02),
    )


def build_slide_14_evaluation(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Automation Evaluation & Simulation Boundaries",
        "EVALUATION",
        "Main 13 / 15",
        "Azreen",
        C_NAVY_MID,
    )

    # Top: Advantages vs. Limitations Table (7 verified aspects)
    add_table(
        slide,
        0.42,
        0.96,
        12.49,
        4.14,
        headers=["Aspect", "Key Advantages (Verified in Cell)", "Practical Limitations"],
        rows=[
            ["Productivity", "Repeatable cycles (188.98 mod/hr Standard; 187.50 Irregular)", "Production pauses during upstream spacing or system faults"],
            ["Precision", "TCP path ≤ 0.0010 mm X, ≤ 0.0002 mm Y, Max |ΔZ| = 0.001 mm", "Requires periodic TCP tool-frame & optical sensor calibration"],
            ["Safety", "Automated [0.70, 1.60] ud JAM/EMPTY watchdog with Home lock", "Software logic alone cannot replace certified physical guarding"],
            ["Product Quality", "Steady 100 mm/s dispense (98.53% in 95–105 mm/s band)", "Graphical bead only; rheology & curing not modeled in sim"],
            ["Labour", "Eliminates repetitive manual dispensing & adhesive exposure", "Requires skilled robotics & maintenance technicians"],
            ["Cost", "Long-term savings via stable takt and lower scrap risk", "High upfront robot/cell CAPEX and ongoing maintenance"],
            ["Flexibility", "Programmable paths adapt to new EV module footprints", "Geometry changes still require path reprogramming & testing"],
        ],
        col_widths=[1.75, 5.75, 5.00],
        font_size=11.5,
        header_size=12.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
    )

    # Bottom: 2 Explicit Simulation Boundary Callout Cards
    add_rect(slide, 0.42, 5.28, 6.12, 1.62, fill=C_TINT_ORANGE, border=C_ORANGE, border_pt=1.2, rounded=True)
    add_pill(slide, 0.58, 5.40, 2.38, 0.30, "PHYSICAL PROCESS BOUNDARY", fill=C_ORANGE, font_size=9.5)
    add_textbox(
        slide,
        0.58,
        5.78,
        5.80,
        1.02,
        "CoppeliaSim bead deposition is kinematic and graphical only. Physical pilot trials are required to validate adhesive viscosity, dispensing pump flow rate, curing behavior, and IP67/IP68 bond strength.",
        font_size=12.5,
        color=C_TEXT,
        margin=(0, 0, 0, 0),
    )

    add_rect(slide, 6.79, 5.28, 6.12, 1.62, fill=C_TINT_BLUE, border=C_NAVY_MID, border_pt=1.2, rounded=True)
    add_pill(slide, 6.95, 5.40, 2.38, 0.30, "INDUSTRIAL SAFETY BOUNDARY", fill=C_NAVY_MID, font_size=9.5)
    add_textbox(
        slide,
        6.95,
        5.78,
        5.80,
        1.02,
        "The Lua spacing watchdog functions as a software process-fault interlock. Factory deployment mandates certified safety fencing, E-stops, light curtains, and safety-rated PLCs.",
        font_size=12.5,
        color=C_TEXT,
        margin=(0, 0, 0, 0),
    )


def build_slide_15_industry40(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Implementation Challenges & Industry 4.0 Roadmap",
        "ROADMAP",
        "Main 14 / 15",
        "Azreen",
        C_TEAL,
    )

    # Left Column: 4 Challenges & Mitigations
    add_card(slide, 0.42, 0.96, 4.65, 5.94, title="Industrial Challenges & Mitigations", accent=C_ORANGE)
    challenges = [
        ("1. Robot & Sensor Calibration", "Scheduled TCP tool-frame and optical beam alignment checks."),
        ("2. High Initial Investment", "Structured CAPEX cost-benefit and ROI lifecycle assessment."),
        ("3. Equipment Breakdown", "Preventive schedules plus data-driven predictive maintenance."),
        ("4. Industrial Safety Standards", "Certified fencing, E-stops, light curtains, and safety PLCs."),
    ]
    for i, (ct, cm) in enumerate(challenges):
        cy = 1.48 + i * 1.32
        add_rect(slide, 0.58, cy, 4.33, 1.18, fill=C_ROW_ALT if i % 2 == 0 else C_TINT_ORANGE, border=C_BORDER, border_pt=0.9, rounded=True)
        add_textbox(slide, 0.72, cy + 0.10, 4.05, 0.30, ct, font_size=12.5, bold=True, color=C_NAVY, margin=(0, 0, 0, 0))
        add_textbox(slide, 0.72, cy + 0.44, 4.05, 0.66, f"Mitigation: {cm}", font_size=11.8, color=C_TEXT, margin=(0, 0, 0, 0))

    # Right Column: 6-Tile Industry 4.0 Grid (2 columns x 3 rows)
    add_card(slide, 5.28, 0.96, 7.63, 5.94, title="Industry 4.0 Upgrade Pathways for Factory Deployment", accent=C_TEAL)
    i40 = [
        ("Industrial IoT (IIoT)", "Stream live robot, conveyor & sensor states", "Continuous line monitoring & OEE tracking", C_NAVY),
        ("Machine Vision", "Inline 2D/3D bead width & flange inspection", "Automated zero-defect seal quality control", C_TEAL),
        ("Artificial Intelligence", "Telemetry analytics (Bousdekis et al. 2021)", "Early fault prediction & reduced downtime", C_ORANGE),
        ("Digital Twin", "Live cell–model sync (Huang et al. 2021)", "Real-time tuning & virtual commissioning", C_NAVY_MID),
        ("Advanced Sensors", "Inline standoff, pressure & adhesive flow", "Closed-loop bead stability across viscosity drift", C_GREEN),
        ("PLC & SCADA", "Supervisory factory-floor integration", "Standardized line coordination & traceability", C_TEAL),
    ]
    tw = 3.55
    th = 1.66
    for idx, (t_name, t_int, t_ben, t_col) in enumerate(i40):
        c = idx % 2
        r = idx // 2
        tx = 5.46 + c * (tw + 0.17)
        ty = 1.48 + r * (th + 0.16)
        add_rect(slide, tx, ty, tw, th, fill=C_WHITE, border=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(slide, tx, ty + 0.06, 0.08, th - 0.12, fill=t_col, border=None)
        add_textbox(slide, tx + 0.18, ty + 0.10, tw - 0.28, 0.30, t_name, font_size=13.0, bold=True, color=t_col, margin=(0, 0, 0, 0))
        add_textbox(slide, tx + 0.18, ty + 0.44, tw - 0.28, 0.54, f"Integration: {t_int}", font_size=11.2, color=C_TEXT, margin=(0, 0, 0, 0))
        add_textbox(slide, tx + 0.18, ty + 1.02, tw - 0.28, 0.54, f"Benefit: {t_ben}", font_size=11.2, bold=True, color=C_NAVY_MID, margin=(0, 0, 0, 0))


def build_slide_16_conclusions(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Conclusions & Verified KPI Summary",
        "CONCLUSION",
        "Main 15 / 15",
        "Jiazan",
        C_GREEN,
    )

    # Top 4 Verified KPI Tiles
    kpis = [
        ("≤ 0.010°", "MATLAB vs. Sim IK", "10⁻¹⁴–10⁻¹³ mm FK residual", C_NAVY, 21.0),
        ("188.98 /hr", "Standard Throughput", "19.05 s/mod · 0.78% irreg. drop", C_TEAL, 20.5),
        ("98.53%", "Speed In-Band", "95–105 mm/s · 0.001 mm |ΔZ|", C_ORANGE, 21.0),
        ("4 / 4 PASS", "Watchdog Validation", "5/5 valid · JAM & EMPTY halts", C_GREEN, 20.5),
    ]
    for i, (kv, kl, ks, kc, vsz) in enumerate(kpis):
        add_kpi_tile(slide, 0.42 + i * 3.16, 0.96, 3.00, 1.12, kv, kl, ks, accent=kc, value_size=vsz)

    # Middle Conclusions Card
    add_card(slide, 0.42, 2.24, 12.49, 2.80, title="Key Engineering Takeaways", accent=C_NAVY)
    add_rich_bullets(
        slide,
        0.60,
        2.70,
        12.12,
        2.24,
        [
            ("Verified Kinematics: ", "Standard DH, analytical FK, and decoupled IK reconciled with CoppeliaSim V4 to ≤ 0.010° across 24 joints (mean Sim FK err 0.043 mm)."),
            ("Precision Closed-Loop Dispensing: ", "6-state Lua FSM with Jacobian DLS IK and dynamic (cx, cy) centering held 151.001 × 355.000 mm path and 5.0 mm standoff within 0.001 mm."),
            ("Robust Process Protection: ", "Dual-threshold [0.70, 1.60] ud watchdog absorbed irregular valid pitches with 0.78% throughput loss while halting safely on JAM (0.58 ud) & EMPTY (2.01 ud)."),
            ("Industrial Readiness Path: ", "Clear transition from virtual commissioning to factory floor via physical adhesive trials, certified safety hardware, machine vision, and IIoT/Digital Twin."),
        ],
        font_size=12.8,
        space_after=5.5,
    )

    # Bottom Dark Thank You & Q&A Banner
    add_rect(slide, 0.42, 5.20, 12.49, 1.70, fill=C_NAVY, border=None, rounded=True)
    add_rect(slide, 0.42, 5.20, 0.14, 1.70, fill=C_ORANGE, border=None)

    add_textbox(
        slide, 0.78, 5.38, 5.20, 0.56, "Thank You  —  Q & A", font_size=26.0, bold=True, color=C_WHITE, margin=(0, 0, 0, 0)
    )
    add_textbox(
        slide,
        0.78,
        6.00,
        5.20,
        0.66,
        "KKMM4833 Manufacturing Automation — Group 1\nUniversiti Kebangsaan Malaysia (FKAB)",
        font_size=12.5,
        color=C_SKY,
        margin=(0, 0, 0, 0),
    )

    add_rect(slide, 6.20, 5.40, 0.015, 1.30, fill=C_TEAL, border=None)
    add_textbox(
        slide,
        6.46,
        5.42,
        6.20,
        0.30,
        "FULL REPRODUCIBLE REPOSITORY (SCENES, LUA, MATLAB & PYTHON):",
        font_size=10.0,
        bold=True,
        color=C_SKY,
        margin=(0, 0, 0, 0),
    )
    add_textbox(
        slide,
        6.46,
        5.76,
        6.25,
        0.50,
        GITHUB_URL,
        font_size=11.0,
        bold=True,
        color=C_WHITE,
        font_name=FONT_MONO,
        margin=(0, 0, 0, 0),
    )
    add_textbox(
        slide,
        6.46,
        6.30,
        6.20,
        0.42,
        "Backup slides (Appendices A–G) available for multi-view standoff, hierarchy, 4-corner matrix, full DH/FK/IK derivations, and references.",
        font_size=10.5,
        italic=True,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        margin=(0, 0, 0, 0),
    )


def build_slide_17_app_a(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix A: Multi-View Robot & Standoff Inspection",
        "APPENDIX A",
        "Appendix A",
        "Backup",
        C_MUTED,
    )

    views = [
        ("fig_view_front_standoff.png", "(a) Front Standoff — 90° vertical nozzle at 5.0 mm (Z = 250.0 mm)"),
        ("fig_view_side_standoff.png", "(b) Side View — Station_Sensor (−X beam) aligned to module centroid"),
        ("fig_view_top_dispense.png", "(c) Top View — Closed 355.0 × 151.0 mm (1,012.0 mm) dispensing path"),
        ("fig_robot_front_profile.png", "(d) Front Profile — Pedestal base, wrist flange & vertical nozzle mount"),
    ]
    cw = 6.14
    ch = 2.88
    for idx, (fname, cap) in enumerate(views):
        c = idx % 2
        r = idx // 2
        cx = 0.42 + c * (cw + 0.21)
        cy = 0.96 + r * (ch + 0.18)
        add_card(slide, cx, cy, cw, ch, accent=C_TEAL if idx % 2 == 0 else C_NAVY)
        add_picture_fit(slide, IMG_DIR / fname, cx + 0.14, cy + 0.14, cw - 0.28, ch - 0.56)
        add_textbox(
            slide, cx + 0.14, cy + ch - 0.38, cw - 0.28, 0.32, cap, font_size=10.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0)
        )


def build_slide_18_app_b(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix B: Scene Hierarchy & Watchdog Fault Snapshots",
        "APPENDIX B",
        "Appendix B",
        "Backup",
        C_MUTED,
    )

    # Left Column: Scene Hierarchy Tree
    add_card(slide, 0.42, 0.96, 3.85, 5.94, title="CoppeliaSim Scene Hierarchy", accent=C_NAVY)
    add_picture_fit(slide, IMG_DIR / "figB_1a_scene_hierarchy_main.png", 0.56, 1.44, 3.57, 4.30)
    add_picture_fit(slide, IMG_DIR / "figB_1b_scene_hierarchy_sensor.png", 0.56, 5.82, 3.57, 0.72)
    add_textbox(
        slide, 0.56, 6.56, 3.57, 0.28, "/IRB140, conveyor, VDA 355 & Station_Sensor", font_size=9.5, color=C_MUTED, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0)
    )

    # Right Top: Two Fault Snapshots side-by-side
    add_card(slide, 4.46, 0.96, 4.12, 4.48, title="Scenario 3 — JAM Halt (0.58 ud)", accent=C_RED)
    add_picture_fit(slide, IMG_DIR / "figB_2b_watchdog_jam_halt.png", 4.58, 1.44, 3.88, 3.44)
    add_textbox(
        slide, 4.58, 4.94, 3.88, 0.42, "50 mm gap (< 0.70 ud); conveyor halted & /IRB140 locked at Home.", font_size=10.5, color=C_TEXT, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0)
    )

    add_card(slide, 8.78, 0.96, 4.13, 4.48, title="Scenario 4 — EMPTY Halt (2.01 ud)", accent=C_AMBER)
    add_picture_fit(slide, IMG_DIR / "fig_watchdog_empty_halt.png", 8.90, 1.44, 3.89, 3.44)
    add_textbox(
        slide, 8.90, 4.94, 3.89, 0.42, "1,050 mm gap (> 1.60 ud); belt stopped automatically in STANDBY.", font_size=10.5, color=C_TEXT, align=PP_ALIGN.CENTER, margin=(0, 0, 0, 0)
    )

    # Right Bottom: Threshold Summary Strip
    add_rect(slide, 4.46, 5.58, 8.45, 1.32, fill=C_TINT_BLUE, border=C_BORDER, border_pt=1.0, rounded=True)
    add_rich_bullets(
        slide,
        4.62,
        5.66,
        8.15,
        1.18,
        [
            ("Normalized Pitch Unit: ", "1.00 ud = 700.0 mm C-to-C (355 mm module + 345 mm nominal edge gap)."),
            ("Watchdog Window: ", "minPitchUd = 0.70 (490 mm / 135 mm clear gap)  |  maxPitchUd = 1.60 (1,120 mm)."),
            ("Fault Containment: ", "Both abnormal runs stop the belt and lock /IRB140 at Home to prevent collisions."),
        ],
        font_size=11.2,
        space_after=3.5,
    )


def build_slide_19_app_c(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix C: Full 4-Corner Joint Reconciliation & FK Residuals",
        "APPENDIX C",
        "Appendix C",
        "Backup",
        C_MUTED,
    )

    # Top Table: MATLAB vs CoppeliaSim V4 Joint Angles
    add_textbox(
        slide, 0.42, 0.90, 12.49, 0.26, "1. MATLAB (SCENE CONVENTION) VS. COPPELIASIM V4 JOINT ANGLES [J1, J2, J3, J4, J5, J6] (°)", font_size=10.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0)
    )
    add_table(
        slide,
        0.42,
        1.18,
        12.49,
        2.56,
        headers=["Waypoint", "MATLAB Scene-Convention [J1..J6] (°)", "CoppeliaSim V4 Log [J1..J6] (°)", "Max |Δq|"],
        rows=[
            ["Corner 1", "[−27.289, +1.576, −28.128, 0.000, −63.448, −27.289]", "[−27.29, +1.57, −28.13, 0.00, −63.44, −27.29]", "0.008°"],
            ["Corner 2", "[−19.905, −19.367, −3.822, 0.000, −66.811, −19.905]", "[−19.91, −19.37, −3.82, 0.00, −66.81, −19.91]", "0.005°"],
            ["Corner 3", "[+18.716, −18.795, −4.587, 0.000, −66.618, +18.716]", "[+18.71, −18.80, −4.58, 0.00, −66.62, +18.71]", "0.007°"],
            ["Corner 4", "[+25.767, +2.430, −28.951, 0.000, −63.480, +25.767]", "[+25.76, +2.42, −28.95, 0.00, −63.48, +25.76]", "0.010°"],
        ],
        col_widths=[1.25, 5.15, 4.95, 1.14],
        font_size=10.5,
        header_size=11.0,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_col=3,
        mono_cols={1, 2, 3},
    )

    # Bottom Table: CoppeliaSim V4 FK Residuals
    add_textbox(
        slide, 0.42, 3.90, 12.49, 0.26, "2. COPPELIASIM V4 FORWARD KINEMATICS VERIFICATION (run_FK_verification.lua — MODULE 1 CORNERS)", font_size=10.5, bold=True, color=C_MUTED, margin=(0, 0, 0, 0)
    )
    add_table(
        slide,
        0.42,
        4.18,
        12.49,
        2.16,
        headers=["Waypoint", "Expected World TCP (mm)", "CoppeliaSim FK World TCP (mm)", "DH-Frame TCP rel. J1 (mm)", "FK Pos. Err"],
        rows=[
            ["Corner 1", "(424.5, −183.4, 250.0)", "(424.51, −183.41, 249.97)", "(355.51, −183.41, 327.07)", "0.030 mm"],
            ["Corner 2", "(575.5, −183.4, 250.0)", "(575.49, −183.44, 250.00)", "(506.49, −183.44, 327.10)", "0.044 mm"],
            ["Corner 3", "(575.5, +171.6, 250.0)", "(575.51, +171.56, 250.02)", "(506.51, +171.56, 327.12)", "0.041 mm"],
            ["Corner 4", "(424.5, +171.6, 250.0)", "(424.47, +171.56, 249.96)", "(355.47, +171.56, 327.06)", "0.057 mm"],
        ],
        col_widths=[1.30, 2.75, 3.05, 3.15, 1.45],
        font_size=10.5,
        header_size=10.5,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_col=4,
        mono_cols={1, 2, 3, 4},
        header_fill=C_NAVY_MID,
    )

    # Bottom Reconciliation Key
    add_rect(slide, 0.42, 6.46, 12.49, 0.46, fill=C_TINT_BLUE, border=C_BORDER, border_pt=0.8, rounded=True)
    add_textbox(
        slide,
        0.56,
        6.53,
        12.20,
        0.32,
        "Mean CoppeliaSim FK Error = 0.043 mm (0.030–0.057 mm)  |  Reconciliation: /IRB140 root (0,0,0), J1 offset (+69.0, 0.0, −77.1) mm, inverted pitch signs on J2, J3, J5.",
        font_size=10.5,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.CENTER,
        margin=(0, 0, 0, 0),
    )


def build_slide_20_app_d(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix D: Extra Telemetry, References & AI Declaration",
        "APPENDIX D",
        "Appendix D",
        "Backup",
        C_MUTED,
    )

    # Top Row: Two Extra Telemetry Plots
    add_card(slide, 0.42, 0.96, 6.14, 2.94, title="Standard TCP X, Y, Z Position vs. Time", accent=C_NAVY)
    add_picture_fit(slide, PLOT_DIR / "02_Standard_TCP_Position.png", 0.56, 1.40, 5.86, 2.40)

    add_card(slide, 6.76, 0.96, 6.15, 2.94, title="Cross-Scenario TCP Flange Dimension Comparison", accent=C_TEAL)
    add_picture_fit(slide, PLOT_DIR / "15_TCP_Dimension_Comparison.png", 6.90, 1.40, 5.87, 2.40)

    # Middle Note: 20 mm/s Step Remainder Explanation
    add_rect(slide, 0.42, 4.00, 12.49, 0.44, fill=C_TINT_ORANGE, border=C_ORANGE, border_pt=0.8, rounded=True)
    add_textbox(
        slide,
        0.56,
        4.07,
        12.20,
        0.30,
        "Velocity Note (Slide 12): Isolated 20 mm/s dips are 50 ms end-of-edge remainders on 151 mm sides (30×5 mm + 1 mm → 1 mm / 0.05 s = 20 mm/s).",
        font_size=10.2,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
        margin=(0, 0, 0, 0),
    )

    # Bottom Left: 5 GayaUKM References
    add_card(slide, 0.42, 4.58, 8.20, 2.34, title="References (GayaUKM Format)", accent=C_NAVY)
    refs = [
        "1. ABB Robotics. 2019. Product Specification: IRB 140 (Document ID: 3HAC041346-001). Västerås: ABB AB Robotics.",
        "2. Bousdekis, A., Lepenioti, K., Apostolou, D. & Mentzas, G. 2021. A review of data-driven decision-making methods for Industry 4.0 maintenance applications. Electronics 10(7): 828.",
        "3. Huang, Z., Shen, Y., Li, J., Fey, M. & Brecher, C. 2021. A survey on AI-driven digital twins in Industry 4.0: smart manufacturing and advanced robotics. Sensors 21(19): 6340.",
        "4. Nakamura, Y. & Hanafusa, H. 1986. Inverse kinematic solutions with singularity robustness for robot manipulator control. J. Dynamic Systems, Measurement, and Control 108(3): 163–171.",
        "5. Rohmer, E., Singh, S.P.N. & Freese, M. 2013. V-REP: A versatile and scalable robot simulation framework. Proc. IEEE/RSJ IROS, pp. 1321–1326.",
    ]
    tb = slide.shapes.add_textbox(Inches(0.56), Inches(5.02), Inches(7.92), Inches(1.82))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, rtext in enumerate(refs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(2.5)
        r = p.add_run()
        r.text = rtext
        r.font.name = FONT_MAIN
        r.font.size = Pt(8.8)
        r.font.color.rgb = C_TEXT

    # Bottom Right: Declaration of AI Assistance
    add_card(slide, 8.80, 4.58, 4.11, 2.34, title="Declaration of AI Assistance", accent=C_TEAL)
    add_textbox(
        slide,
        8.94,
        5.04,
        3.83,
        1.78,
        "Gemini and Google Antigravity were used as engineering support tools during this project for Lua, MATLAB, and Markdown documentation structuring, simulation debugging assistance, and repository organization.\n\nAll kinematic derivations, CoppeliaSim scene parameters, control logic, and verification outputs were independently checked and validated by Group 1.",
        font_size=9.8,
        color=C_TEXT,
        margin=(0, 0, 0, 0),
    )


def build_slide_21_app_e(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix E: Standard DH Link Transforms (Aᵢ & A₁–A₆)",
        "APPENDIX E",
        "Appendix E",
        "Backup",
        C_MUTED,
    )

    # Render 300 DPI Computer Modern LaTeX PNGs (README Sec. 7.1 & 7.2)
    eq_ai = render_composed_math(
        "appE_Ai.png",
        [
            ("text", r"$A_i = $"),
            (
                "matrix",
                [
                    [
                        r"$\cos\theta_i^{\mathrm{DH}}$",
                        r"$-\sin\theta_i^{\mathrm{DH}}\cos\alpha_i$",
                        r"$\sin\theta_i^{\mathrm{DH}}\sin\alpha_i$",
                        r"$a_i\cos\theta_i^{\mathrm{DH}}$",
                    ],
                    [
                        r"$\sin\theta_i^{\mathrm{DH}}$",
                        r"$\cos\theta_i^{\mathrm{DH}}\cos\alpha_i$",
                        r"$-\cos\theta_i^{\mathrm{DH}}\sin\alpha_i$",
                        r"$a_i\sin\theta_i^{\mathrm{DH}}$",
                    ],
                    [r"$0$", r"$\sin\alpha_i$", r"$\cos\alpha_i$", r"$d_i$"],
                    [r"$0$", r"$0$", r"$0$", r"$1$"],
                ],
            ),
        ],
        fontsize=16.5,
        col_gap_pt=14.0,
        row_gap_pt=6.0,
    )
    eq_t06 = render_composed_math(
        "appE_T06.png",
        [
            ("text", r"$T_0^6 = A_1 A_2 A_3 A_4 A_5 A_6 = $"),
            ("matrix", [[r"$R_0^6$", r"$P_0^6$"], [r"$0$", r"$1$"]]),
        ],
        fontsize=16.5,
        col_gap_pt=14.0,
        row_gap_pt=5.0,
    )

    # Top Left Card: General 4x4 Ai + Full Chain T0^6
    add_card(slide, 0.42, 0.88, 8.15, 2.02, accent=C_NAVY)
    add_math_textbox(
        slide,
        0.56,
        0.96,
        7.85,
        0.24,
        [("General Standard DH Transform A_{i} & Full Kinematic Chain T_{0}^{6} (README Sec. 7.1)", True, C_NAVY)],
        font_size=10.5,
        margin=(0, 0, 0, 0),
    )
    add_picture_fit(slide, eq_ai, 0.54, 1.19, 7.90, 1.05)
    add_picture_fit(slide, eq_t06, 0.54, 2.26, 7.90, 0.60)

    # Top Right Card: Notation & Link Lengths Key
    add_card(slide, 8.73, 0.88, 4.18, 2.02, accent=C_TEAL, fill=C_TINT_TEAL)
    add_math_textbox(
        slide,
        8.87,
        0.97,
        3.90,
        1.86,
        [
            ("Shorthand & Calibration Key", True, C_TEAL),
            ("c_{i} = cos θ_{i},   s_{i} = sin θ_{i}", False, C_TEXT),
            ("c_{23} = cos(θ_{2} + θ_{3}),   s_{23} = sin(θ_{2} + θ_{3})", False, C_TEXT),
            ("Joint 2 offset:  θ_{2}^{DH} = θ_{2} − 90°", True, C_NAVY_MID),
            ("  cos(θ_{2} − 90°) = s_{2},   sin(θ_{2} − 90°) = −c_{2}", False, C_TEXT),
            ("Links (mm):  d_{1} = 352,  a_{1} = 70,  a_{2} = 360,", True, C_NAVY),
            ("  d_{4} = 380,  d_{6} = 215 (65 flange + 150 nozzle)", True, C_NAVY),
        ],
        font_size=9.8,
        space_after=2.6,
        margin=(0, 0, 0, 0),
    )

    # Bottom 3x2 Grid: Explicit A1-A6 Transforms (README Sec. 7.2)
    explicit_mats = [
        (
            "appE_A1.png",
            r"$A_1 = $",
            "Joint 1  (d_{1} = 352,  a_{1} = 70,  α_{1} = −π/2)",
            [
                [r"$c_1$", r"$0$", r"$-s_1$", r"$70c_1$"],
                [r"$s_1$", r"$0$", r"$c_1$", r"$70s_1$"],
                [r"$0$", r"$-1$", r"$0$", r"$352$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
        (
            "appE_A2.png",
            r"$A_2 = $",
            "Joint 2  (θ_{2} − π/2,  a_{2} = 360,  α_{2} = 0)",
            [
                [r"$s_2$", r"$c_2$", r"$0$", r"$360s_2$"],
                [r"$-c_2$", r"$s_2$", r"$0$", r"$-360c_2$"],
                [r"$0$", r"$0$", r"$1$", r"$0$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
        (
            "appE_A3.png",
            r"$A_3 = $",
            "Joint 3  (d_{3} = 0,  a_{3} = 0,  α_{3} = −π/2)",
            [
                [r"$c_3$", r"$0$", r"$-s_3$", r"$0$"],
                [r"$s_3$", r"$0$", r"$c_3$", r"$0$"],
                [r"$0$", r"$-1$", r"$0$", r"$0$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
        (
            "appE_A4.png",
            r"$A_4 = $",
            "Joint 4  (d_{4} = 380,  a_{4} = 0,  α_{4} = +π/2)",
            [
                [r"$c_4$", r"$0$", r"$s_4$", r"$0$"],
                [r"$s_4$", r"$0$", r"$-c_4$", r"$0$"],
                [r"$0$", r"$1$", r"$0$", r"$380$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
        (
            "appE_A5.png",
            r"$A_5 = $",
            "Joint 5  (d_{5} = 0,  a_{5} = 0,  α_{5} = −π/2)",
            [
                [r"$c_5$", r"$0$", r"$-s_5$", r"$0$"],
                [r"$s_5$", r"$0$", r"$c_5$", r"$0$"],
                [r"$0$", r"$-1$", r"$0$", r"$0$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
        (
            "appE_A6.png",
            r"$A_6 = $",
            "Joint 6 / TCP  (d_{6} = 215 mm,  α_{6} = 0)",
            [
                [r"$c_6$", r"$-s_6$", r"$0$", r"$0$"],
                [r"$s_6$", r"$c_6$", r"$0$", r"$0$"],
                [r"$0$", r"$0$", r"$1$", r"$215$"],
                [r"$0$", r"$0$", r"$0$", r"$1$"],
            ],
        ),
    ]

    cw = 4.05
    ch = 1.91
    gx = 0.17
    gy = 0.12
    for idx, (fname, lhs, subtitle, mrows) in enumerate(explicit_mats):
        eq_path = render_composed_math(
            fname,
            [("text", lhs), ("matrix", mrows)],
            fontsize=17.5,
            col_gap_pt=14.0,
            row_gap_pt=6.5,
        )
        c = idx % 3
        r = idx // 3
        cx = 0.42 + c * (cw + gx)
        cy = 3.02 + r * (ch + gy)
        add_card(slide, cx, cy, cw, ch, accent=C_NAVY_MID if r == 0 else C_ORANGE)
        add_math_textbox(
            slide, cx + 0.14, cy + 0.09, cw - 0.28, 0.24, [(subtitle, True, C_MUTED)], font_size=9.5, margin=(0, 0, 0, 0)
        )
        add_picture_fit(slide, eq_path, cx + 0.14, cy + 0.36, cw - 0.28, ch - 0.46)


def build_slide_22_app_f(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix F: Forward Kinematics (T₀⁶) & Worked Corner 1 (Sec. 7.2)",
        "APPENDIX F",
        "Appendix F",
        "Backup",
        C_MUTED,
    )

    # Render 300 DPI Computer Modern LaTeX PNGs (README Sec. 7.2 verbatim)
    eq_t03 = render_composed_math(
        "appF_T03.png",
        [
            ("text", r"$T_0^3 = A_1 A_2 A_3 = $"),
            (
                "matrix",
                [
                    [r"$c_1 s_{23}$", r"$s_1$", r"$c_1 c_{23}$", r"$c_1(70 + 360 s_2)$"],
                    [r"$s_1 s_{23}$", r"$-c_1$", r"$s_1 c_{23}$", r"$s_1(70 + 360 s_2)$"],
                    [r"$c_{23}$", r"$0$", r"$-s_{23}$", r"$352 + 360 c_2$"],
                    [r"$0$", r"$0$", r"$0$", r"$1$"],
                ],
            ),
        ],
        fontsize=15.5,
        col_gap_pt=12.0,
        row_gap_pt=6.0,
    )
    eq_r36 = render_composed_math(
        "appF_R36.png",
        [
            ("text", r"$R_3^6 = $"),
            (
                "matrix",
                [
                    [r"$c_4 c_5 c_6 - s_4 s_6$", r"$-c_4 c_5 s_6 - s_4 c_6$", r"$-c_4 s_5$"],
                    [r"$s_4 c_5 c_6 + c_4 s_6$", r"$-s_4 c_5 s_6 + c_4 c_6$", r"$-s_4 s_5$"],
                    [r"$s_5 c_6$", r"$-s_5 s_6$", r"$c_5$"],
                ],
            ),
        ],
        fontsize=15.5,
        col_gap_pt=12.0,
        row_gap_pt=7.0,
    )
    eq_pw_p06 = render_composed_math(
        "appF_Pw_P06.png",
        [
            ("text", r"$P_w = $"),
            (
                "matrix",
                [
                    [r"$c_1(70 + 360 s_2 + 380 c_{23})$"],
                    [r"$s_1(70 + 360 s_2 + 380 c_{23})$"],
                    [r"$352 + 360 c_2 - 380 s_{23}$"],
                ],
            ),
            ("text", r"$,$"),
            ("space", 36.0),
            ("text", r"$P_0^6 = P_w + 215\, R_0^6$"),
            ("matrix", [[r"$0$"], [r"$0$"], [r"$1$"]]),
        ],
        fontsize=16.5,
        col_gap_pt=10.0,
        row_gap_pt=6.0,
    )

    # Top Row: T0^3 (left) & R3^6 (right)
    add_card(slide, 0.42, 0.88, 6.08, 1.66, accent=C_NAVY)
    add_math_textbox(
        slide, 0.56, 0.96, 5.80, 0.24, [("Positioning Arm Chain  T_{0}^{3} = A_{1} A_{2} A_{3}", True, C_NAVY)], font_size=10.2, margin=(0, 0, 0, 0)
    )
    add_picture_fit(slide, eq_t03, 0.52, 1.22, 5.88, 1.24)

    add_card(slide, 6.66, 0.88, 6.25, 1.66, accent=C_TEAL)
    add_math_textbox(
        slide, 6.80, 0.96, 5.96, 0.24, [("Spherical Wrist Rotation  R_{3}^{6} = R_{3}^{4} R_{4}^{5} R_{5}^{6}", True, C_TEAL)], font_size=10.2, margin=(0, 0, 0, 0)
    )
    add_picture_fit(slide, eq_r36, 6.76, 1.22, 6.05, 1.24)

    # Middle Strip: Wrist Center Pw & Nozzle TCP P0^6
    add_card(slide, 0.42, 2.64, 12.49, 1.32, accent=C_NAVY_MID, fill=C_TINT_BLUE)
    add_math_textbox(
        slide,
        0.56,
        2.72,
        12.20,
        0.22,
        [("Wrist Center P_{w} (d_{4} = 380 mm along z_{3})  &  Nozzle TCP Position P_{0}^{6} (d_{6} = 215 mm along z_{6})", True, C_NAVY_MID)],
        font_size=10.0,
        margin=(0, 0, 0, 0),
    )
    add_picture_fit(slide, eq_pw_p06, 0.60, 2.96, 12.12, 0.92)

    # Bottom Half: Worked FK Example (Module 1, Corner 1 — README Sec. 7.2 verbatim)
    add_card(slide, 0.42, 4.06, 12.49, 2.88, accent=C_GREEN)
    add_math_textbox(
        slide,
        0.56,
        4.14,
        12.20,
        0.24,
        [("Worked FK Example — Module 1, Corner 1  (θ_{4} = 0°, θ_{2}+θ_{3}+θ_{5} = 90°  ⇒  R_{0}^{6}[0, 0, 1]^{T} = [0, 0, −1]^{T})", True, C_GREEN)],
        font_size=10.5,
        margin=(0, 0, 0, 0),
    )

    # Native 7-column angle & sum check table
    add_table(
        slide,
        0.56,
        4.42,
        12.21,
        0.68,
        headers=["θ₁", "θ₂", "θ₃", "θ₄", "θ₅", "θ₆", "Sum Check"],
        rows=[
            [
                "−23.366°",
                "15.057°",
                "23.075°",
                "0.000°",
                "51.868°",
                "−23.366°",
                "θ₂ + θ₃ = 38.132°,   θ₂ + θ₃ + θ₅ = 90.000°",
            ]
        ],
        col_widths=[1.15, 1.10, 1.10, 1.05, 1.10, 1.15, 4.55],
        font_size=10.2,
        header_size=10.2,
        col_aligns=[PP_ALIGN.CENTER] * 7,
        mono_cols={0, 1, 2, 3, 4, 5},
        header_fill=C_NAVY,
        row_height_ratio=[1.0, 1.15],
    )

    # 4 Numbered Worked Steps (2x2 clean grid)
    fk_steps = [
        (
            "1. Radial Wrist Reach",
            "70 + 360 sin(15.057°) + 380 cos(38.132°) = 70 + 93.52 + 298.90 = 462.42 mm",
            C_ROW_ALT,
            C_BORDER,
        ),
        (
            "2. Wrist Center (P_{wx}, P_{wy})",
            "P_{wx} = 462.42 cos(−23.366°) = 424.50 mm;   P_{wy} = 462.42 sin(−23.366°) = −183.40 mm",
            C_ROW_ALT,
            C_BORDER,
        ),
        (
            "3. Wrist Elevation P_{wz}",
            "P_{wz} = 352 + 360 cos(15.057°) − 380 sin(38.132°) = 352 + 347.64 − 234.64 = 465.00 mm",
            C_ROW_ALT,
            C_BORDER,
        ),
        (
            "4. Nozzle TCP P_{0}^{6} (215 mm Downward Offset)",
            "P_{0}^{6} = (424.50, −183.40, 465.00 − 215.00) = (424.5, −183.4, 250.0) mm   |   MATLAB residual: 8.04×10^{−14} mm",
            C_TINT_GREEN,
            C_GREEN,
        ),
    ]
    sw = 6.02
    sh = 0.78
    for idx, (st_lbl, st_eq, bg, bd) in enumerate(fk_steps):
        c = idx % 2
        r = idx // 2
        sx = 0.56 + c * (sw + 0.17)
        sy = 5.20 + r * (sh + 0.10)
        add_rect(slide, sx, sy, sw, sh, fill=bg, border=bd, border_pt=1.0 if idx == 3 else 0.75, rounded=True)
        add_math_textbox(
            slide,
            sx + 0.10,
            sy + 0.05,
            sw - 0.20,
            sh - 0.08,
            [(st_lbl, True, C_GREEN if idx == 3 else C_NAVY), (st_eq, idx == 3, C_TEXT)],
            font_size=9.7,
            space_after=2.0,
            margin=(0, 0, 0, 0),
        )


def build_slide_23_app_g(prs: Presentation) -> None:
    slide = setup_standard_slide(
        prs,
        "Appendix G: Decoupled Inverse Kinematics & Worked Corner 1 (Sec. 7.3)",
        "APPENDIX G",
        "Appendix G",
        "Backup",
        C_MUTED,
    )

    # Render 300 DPI Computer Modern LaTeX PNGs (README Sec. 7.3 verbatim)
    eq_r06 = render_composed_math(
        "appG_R06.png",
        [
            ("text", r"$R_0^6 = $"),
            ("matrix", [[r"$1$", r"$0$", r"$0$"], [r"$0$", r"$-1$", r"$0$"], [r"$0$", r"$0$", r"$-1$"]]),
        ],
        fontsize=17.0,
        col_gap_pt=14.0,
        row_gap_pt=5.0,
    )
    eq_pw_t1 = render_composed_math(
        "appG_Pw_t1.png",
        [
            ("text", r"$P_w = P_0^6 - 215$"),
            ("matrix", [[r"$0$"], [r"$0$"], [r"$-1$"]]),
            ("text", r"$,$"),
            ("space", 18.0),
            ("text", r"$\theta_1 = \mathrm{atan2}(P_{wy},\, P_{wx})$"),
        ],
        fontsize=16.5,
        col_gap_pt=8.0,
        row_gap_pt=4.0,
    )
    eq_rs = render_math_expr(
        "appG_rs.png",
        r"$r = \sqrt{P_{wx}^2 + P_{wy}^2} - 70, \qquad s = P_{wz} - 352$",
        fontsize=17.0,
    )
    eq_beta = render_math_expr(
        "appG_beta.png",
        r"$\cos\beta = \frac{r^2 + s^2 - 360^2 - 380^2}{2(360)(380)}, \qquad \theta_3 = \beta - 90^\circ$",
        fontsize=17.0,
    )
    eq_t2 = render_math_expr(
        "appG_t2.png",
        r"$\theta_2 = \mathrm{atan2}(r,\, s) - \mathrm{atan2}(380\sin\beta,\, 360 + 380\cos\beta)$",
        fontsize=16.0,
    )
    eq_ori1 = render_math_expr(
        "appG_ori1.png",
        r"$M = R_3^6 = (R_0^3)^T R_0^6$",
        fontsize=17.5,
    )
    eq_ori2 = render_math_expr(
        "appG_ori2.png",
        r"$\theta_4 = 0^\circ, \qquad \theta_5 = 90^\circ - \theta_2 - \theta_3, \qquad \theta_6 = \theta_1$",
        fontsize=17.0,
    )

    # Left Column Top: Downward Nozzle R0^6
    add_card(slide, 0.42, 0.88, 6.18, 1.24, accent=C_NAVY)
    add_math_textbox(
        slide,
        0.56,
        0.96,
        3.55,
        1.08,
        [
            ("Spherical Wrist Decoupling", True, C_NAVY),
            ("Axes z_{3}, z_{4}, z_{5} intersect at P_{w}, decoupling 3-DOF position (J1–J3) and 3-DOF orientation (J4–J6) for downward nozzle R_{0}^{6}.", False, C_TEXT),
        ],
        font_size=10.2,
        space_after=3.5,
        margin=(0, 0, 0, 0),
    )
    add_picture_fit(slide, eq_r06, 4.18, 1.00, 2.28, 1.02)

    # Left Column Middle: Position Sub-Problem (Joints 1-3)
    add_card(slide, 0.42, 2.22, 6.18, 3.22, accent=C_ORANGE)
    add_math_textbox(
        slide, 0.56, 2.31, 5.90, 0.24, [("Position Sub-Problem (Joints 1–3)", True, C_ORANGE)], font_size=11.0, margin=(0, 0, 0, 0)
    )
    add_picture_fit(slide, eq_pw_t1, 0.56, 2.55, 5.90, 0.96)
    add_picture_fit(slide, eq_rs, 0.56, 3.56, 5.90, 0.44)
    add_picture_fit(slide, eq_beta, 0.56, 4.06, 5.90, 0.72)
    add_picture_fit(slide, eq_t2, 0.56, 4.86, 5.90, 0.42)

    # Left Column Bottom: Orientation Sub-Problem (Joints 4-6)
    add_card(slide, 0.42, 5.54, 6.18, 1.40, accent=C_TEAL, fill=C_TINT_TEAL)
    add_math_textbox(
        slide,
        0.56,
        5.62,
        5.90,
        0.24,
        [("Orientation Sub-Problem (Joints 4–6, R_{0}^{6} = diag(1, −1, −1))", True, C_TEAL)],
        font_size=10.5,
        margin=(0, 0, 0, 0),
    )
    add_picture_fit(slide, eq_ori1, 0.56, 5.90, 5.90, 0.42)
    add_picture_fit(slide, eq_ori2, 0.56, 6.38, 5.90, 0.46)

    # Right Column Top: Worked IK Table (Module 1, Corner 1 — README Sec. 7.3 verbatim)
    add_card(slide, 6.78, 0.88, 6.13, 4.66, accent=C_NAVY)
    add_math_textbox(
        slide,
        6.92,
        0.97,
        5.85,
        0.28,
        [("Worked IK Example — Module 1, Corner 1: (424.5, −183.4, 250.0) mm", True, C_NAVY)],
        font_size=10.8,
        margin=(0, 0, 0, 0),
    )
    add_table(
        slide,
        6.92,
        1.32,
        5.85,
        4.08,
        headers=["Step", "Result"],
        rows=[
            ["Wrist center  Pw = P₀⁶ − 215[0, 0, −1]ᵀ", "(424.5, −183.4, 465.0) mm"],
            ["Base yaw  θ₁ = atan2(−183.4, 424.5)", "−23.366°"],
            ["Planar reach r and elevation s", "r = 392.42 mm,  s = 113.00 mm"],
            ["Elbow angle  cos β = −0.3919 (positive elbow-up root)", "β = 113.075°,  θ₃ = 23.075°"],
            ["Shoulder pitch  θ₂ = 73.936° − 58.879°", "15.057°"],
            ["Spherical wrist  (θ₄, θ₅, θ₆)", "θ₄ = 0.000°, θ₅ = 51.868°, θ₆ = −23.366°"],
        ],
        col_widths=[3.10, 2.75],
        font_size=10.5,
        header_size=11.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        highlight_col=1,
        mono_cols={1},
    )

    # Right Column Bottom: Elbow-Up Root & Singularity Safety Note
    add_rect(slide, 6.78, 5.66, 6.13, 1.28, fill=C_TINT_GREEN, border=C_GREEN, border_pt=1.2, rounded=True)
    add_pill(slide, 6.94, 5.78, 2.65, 0.28, "ELBOW-UP SINGULARITY SAFETY", fill=C_GREEN, font_size=9.2)
    add_math_textbox(
        slide,
        6.94,
        6.12,
        5.82,
        0.74,
        [
            (
                "Selecting the positive elbow-up root of β keeps all four VDA 355 perimeter corners comfortably inside ABB IRB 140 joint limits and well clear of the θ_{5} = 0° wrist singularity (verified ≥ 63.42° margin across all 4 scenarios).",
                False,
                C_TEXT,
            )
        ],
        font_size=10.4,
        margin=(0, 0, 0, 0),
    )


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    builders = [
        build_slide_01_title,
        build_slide_02_case_study,
        build_slide_03_robot_selection,
        build_slide_04_dh_model,
        build_slide_05_fk_ik,
        build_slide_06_matlab_verification,
        build_slide_07_workcell_setup,
        build_slide_08_fsm_watchdog,
        build_slide_09_demo_valid,
        build_slide_10_demo_faults,
        build_slide_11_throughput,
        build_slide_12_tcp_precision,
        build_slide_13_joint_envelopes,
        build_slide_14_evaluation,
        build_slide_15_industry40,
        build_slide_16_conclusions,
        build_slide_17_app_a,
        build_slide_18_app_b,
        build_slide_19_app_c,
        build_slide_20_app_d,
        build_slide_21_app_e,
        build_slide_22_app_f,
        build_slide_23_app_g,
    ]
    for fn in builders:
        fn(prs)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    size_mb = OUT_PPTX.stat().st_size / (1024 * 1024)
    print(f"Built {OUT_PPTX} ({len(prs.slides)} slides, {size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
