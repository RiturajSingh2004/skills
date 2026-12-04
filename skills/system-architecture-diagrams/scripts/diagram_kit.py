"""
diagram_kit.py — Pure-Python Vector Primitives for All 4 Architecture Styles

Requires ONLY `matplotlib` + `numpy` (no external Graphviz binary needed).
Always keeps 1 coordinate unit == 1 inch so circles, icons, and fonts never
distort across aspect ratios.
"""

from __future__ import annotations

import html
import io
import json
import math
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Wedge

# ── Shared Palettes ─────────────────────────────────────────────────
PALETTE_STYLE1 = {
    "blue": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "teal": ("#F0FDFA", "#0D9488", "#115E59"),
    "purple": ("#F5F3FF", "#7C3AED", "#4C1D95"),
    "amber": ("#FFFBEB", "#D97706", "#78350F"),
    "green": ("#F0FDF4", "#16A34A", "#14532D"),
    "slate": ("#F8FAFC", "#64748B", "#1E293B"),
    "gcp": ("#EFF6FF", "#1A73E8", "#174EA6"),
}

CLOUD_TILE_COLORS = {
    "network": ("#7C3AED", "#5B21B6"),
    "compute": ("#EA580C", "#C2410C"),
    "database": ("#2563EB", "#1D4ED8"),
    "storage": ("#16A34A", "#15803D"),
    "ai": ("#0D9488", "#0F766E"),
}

BLUEPRINT_CALLOUT_COLORS = {
    "metrics": ("#CCFBF1", "#0D9488", "#115E59"),
    "options": ("#DBEAFE", "#2563EB", "#1E3A8A"),
    "security": ("#FFE4E6", "#E11D48", "#881337"),
}

BLUEPRINT_BLOCK_COLORS = {
    "edge": ("#F59E0B", "#D97706", "#1E293B"),
    "backend": ("#475569", "#334155", "#FFFFFF"),
    "worker": ("#7E22CE", "#6B21A8", "#FFFFFF"),
    "storage": ("#92400E", "#78350F", "#FFFFFF"),
    "external": ("#FFFFFF", "#94A3B8", "#1E293B"),
}


# =====================================================================
#  CANVAS & SAVE
# =====================================================================
def new_canvas(w: float = 18.0, h: float = 10.6, bg: str = "#FAFBFD", dpi: int = 300):
    """Create a 1-unit-per-inch Matplotlib canvas with axes hidden."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(w, h), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save_canvas(fig, out_path: str, bg: str = "#FAFBFD", dpi: int = 300):
    fig.savefig(out_path, dpi=dpi, facecolor=bg, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


# =====================================================================
#  STYLE 1: ZONED PASTEL CARDS (CogInfera v2 Style)
# =====================================================================
def draw_zone(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    color_key: str = "slate",
    dashed: bool = True,
    pill_x_offset: float = 0.22,
):
    fill, border, title_color = PALETTE_STYLE1[color_key]
    rect = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.04,rounding_size=0.18",
        facecolor=fill if not dashed else "#FFFFFF",
        edgecolor=border,
        linewidth=1.5,
        linestyle="--" if dashed else "-",
        zorder=1,
    )
    ax.add_patch(rect)
    pill_w = max(len(title) * 0.095 + 0.35, 2.1)
    pill = FancyBboxPatch(
        (x + pill_x_offset, y + h - 0.17),
        pill_w,
        0.34,
        boxstyle="round,pad=0.03,rounding_size=0.10",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.2,
        zorder=3,
    )
    ax.add_patch(pill)
    ax.text(
        x + pill_x_offset + pill_w / 2,
        y + h,
        title,
        ha="center",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color=title_color,
        zorder=4,
    )


DIFF_BADGE_STYLES = {
    "added": ("+ NEW", "#DCFCE7", "#16A34A", "#14532D"),
    "modified": ("~ MOD", "#FEF3C7", "#D97706", "#78350F"),
    "deleted": ("- DEL", "#FFE4E6", "#E11D48", "#881337"),
}


def draw_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    color_key: str = "blue",
    step: int | str | None = None,
    dashed: bool = False,
    title_size: float = 9.3,
    sub_size: float = 7.6,
    gid: str | None = None,
    diff_status: str | None = None,
):
    fill, border, title_color = PALETTE_STYLE1[color_key]
    if diff_status == "deleted":
        dashed = True

    if diff_status in DIFF_BADGE_STYLES:
        _, dfill, dborder, _ = DIFF_BADGE_STYLES[diff_status]
        halo = FancyBboxPatch(
            (x - 0.05, y - 0.05),
            w + 0.10,
            h + 0.10,
            boxstyle="round,pad=0.03,rounding_size=0.17",
            facecolor="none",
            edgecolor=dborder,
            linewidth=2.2,
            linestyle="--" if diff_status == "deleted" else "-",
            alpha=0.85,
            zorder=2,
        )
        ax.add_patch(halo)

    shadow = FancyBboxPatch(
        (x + 0.04, y - 0.04),
        w,
        h,
        boxstyle="round,pad=0.03,rounding_size=0.14",
        facecolor="#E2E8F0",
        edgecolor="none",
        alpha=0.55,
        zorder=2,
    )
    ax.add_patch(shadow)

    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.03,rounding_size=0.14",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.6,
        linestyle="--" if dashed else "-",
        zorder=3,
    )
    if gid:
        box.set_gid(f"node-{gid}")
    ax.add_patch(box)

    if subtitle:
        title_frac = 0.76 if h >= 1.6 else 0.66
        sub_frac = 0.36 if h >= 1.6 else 0.29
        ax.text(
            x + w / 2,
            y + h * title_frac,
            title,
            ha="center",
            va="center",
            fontsize=title_size,
            fontweight="bold",
            color=title_color,
            zorder=4,
        )
        ax.text(
            x + w / 2,
            y + h * sub_frac,
            subtitle,
            ha="center",
            va="center",
            fontsize=sub_size,
            color="#475569",
            linespacing=1.32,
            zorder=4,
        )
    else:
        ax.text(
            x + w / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=title_size,
            fontweight="bold",
            color=title_color,
            zorder=4,
        )

    if step is not None:
        badge = Circle(
            (x + 0.02, y + h - 0.02),
            radius=0.19,
            facecolor=border,
            edgecolor="#FFFFFF",
            linewidth=1.5,
            zorder=6,
        )
        ax.add_patch(badge)
        ax.text(
            x + 0.02,
            y + h - 0.02,
            str(step),
            ha="center",
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color="#FFFFFF",
            zorder=7,
        )

    if diff_status in DIFF_BADGE_STYLES:
        dlabel, dfill, dborder, dink = DIFF_BADGE_STYLES[diff_status]
        dpill = FancyBboxPatch(
            (x + w - 0.72, y + h - 0.13),
            0.68,
            0.24,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=dfill,
            edgecolor=dborder,
            linewidth=1.2,
            zorder=6,
        )
        ax.add_patch(dpill)
        ax.text(
            x + w - 0.38,
            y + h - 0.01,
            dlabel,
            ha="center",
            va="center",
            fontsize=6.4,
            fontweight="bold",
            color=dink,
            zorder=7,
        )


def draw_arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    color: str = "#334155",
    label: str | None = None,
    label_offset: tuple[float, float] = (0.0, 0.16),
    dashed: bool = False,
    rad: float = 0.0,
    both: bool = False,
    gid: str | None = None,
):
    style = "<|-|>" if both else "-|>"
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle=f"{style},head_length=6,head_width=3.8",
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linewidth=1.5,
        linestyle="--" if dashed else "-",
        zorder=5,
    )
    if gid:
        arrow.set_gid(gid)
    ax.add_patch(arrow)
    if label:
        mx = (start[0] + end[0]) / 2 + label_offset[0]
        my = (start[1] + end[1]) / 2 + label_offset[1]
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=7.2,
            fontweight="bold",
            color=color,
            bbox=dict(
                boxstyle="round,pad=0.18",
                facecolor="#FFFFFF",
                edgecolor="#CBD5E1",
                linewidth=0.8,
            ),
            zorder=8,
        )


# =====================================================================
#  STYLE 2: CLOUD PROVIDER ICON CLUSTERS (Diagram-as-Code Style)
# =====================================================================
def draw_cloud_cluster(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    bg: str = "#EBF5FF",
    border: str = "#93C5FD",
):
    rect = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.04,rounding_size=0.16",
        facecolor=bg,
        edgecolor=border,
        linewidth=1.3,
        zorder=1,
    )
    ax.add_patch(rect)
    ax.text(
        x + 0.14,
        y + h - 0.18,
        label,
        ha="left",
        va="center",
        fontsize=8.5,
        color="#334155",
        zorder=2,
    )


def draw_cloud_tile(
    ax,
    cx: float,
    cy: float,
    label: str,
    kind: str = "compute",
    glyph: str = "cube",
    size: float = 0.96,
):
    """Draw a vibrant square rounded cloud service tile + crisp white glyph + bottom label."""
    fill, border = CLOUD_TILE_COLORS.get(kind, CLOUD_TILE_COLORS["compute"])
    x0, y0 = cx - size / 2, cy - size / 2

    shadow = FancyBboxPatch(
        (x0 + 0.03, y0 - 0.03),
        size,
        size,
        boxstyle="round,pad=0.02,rounding_size=0.16",
        facecolor="#CBD5E1",
        edgecolor="none",
        alpha=0.45,
        zorder=2,
    )
    ax.add_patch(shadow)

    tile = FancyBboxPatch(
        (x0, y0),
        size,
        size,
        boxstyle="round,pad=0.02,rounding_size=0.16",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.4,
        zorder=3,
    )
    ax.add_patch(tile)

    # White inner vector glyph
    w = "#FFFFFF"
    if glyph == "dns":
        shield = Polygon(
            [
                (cx - 0.25, cy + 0.24),
                (cx + 0.25, cy + 0.24),
                (cx + 0.22, cy - 0.06),
                (cx, cy - 0.28),
                (cx - 0.22, cy - 0.06),
            ],
            closed=True,
            facecolor="none",
            edgecolor=w,
            linewidth=2.0,
            zorder=4,
        )
        ax.add_patch(shield)
        ax.text(cx, cy + 0.01, "53", ha="center", va="center", fontsize=11, fontweight="bold", color=w, zorder=5)
    elif glyph == "lb":
        ax.add_patch(Circle((cx - 0.16, cy), 0.12, facecolor="none", edgecolor=w, linewidth=2.0, zorder=4))
        for dy in (0.20, 0.0, -0.20):
            ax.plot([cx - 0.04, cx + 0.18], [cy, cy + dy], color=w, linewidth=1.8, zorder=4)
            ax.add_patch(Circle((cx + 0.22, cy + dy), 0.045, facecolor=w, edgecolor=w, zorder=5))
    elif glyph == "cube":
        r = 0.27
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(30, 390, 60)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="none", edgecolor=w, linewidth=2.0, zorder=4))
        ax.plot([cx, pts[1][0]], [cy, pts[1][1]], color=w, linewidth=1.6, zorder=4)
        ax.plot([cx, pts[3][0]], [cy, pts[3][1]], color=w, linewidth=1.6, zorder=4)
        ax.plot([cx, pts[5][0]], [cy, pts[5][1]], color=w, linewidth=1.6, zorder=4)
    elif glyph == "db":
        ax.add_patch(Ellipse((cx, cy + 0.16), 0.42, 0.15, facecolor="none", edgecolor=w, linewidth=1.9, zorder=4))
        ax.plot([cx - 0.21, cx - 0.21], [cy - 0.16, cy + 0.16], color=w, linewidth=1.9, zorder=4)
        ax.plot([cx + 0.21, cx + 0.21], [cy - 0.16, cy + 0.16], color=w, linewidth=1.9, zorder=4)
        ax.add_patch(Ellipse((cx, cy - 0.16), 0.42, 0.15, facecolor="none", edgecolor=w, linewidth=1.9, zorder=4))
        ax.plot([cx - 0.21, cx + 0.21], [cy, cy], color=w, linewidth=1.2, linestyle=":", zorder=4)
    elif glyph == "cache":
        ax.add_patch(Rectangle((cx - 0.26, cy + 0.04), 0.52, 0.20, facecolor="none", edgecolor=w, linewidth=1.8, zorder=4))
        for dx in (-0.16, -0.05, 0.05, 0.16):
            ax.plot([cx + dx, cx + dx], [cy + 0.08, cy + 0.20], color=w, linewidth=1.4, zorder=4)
        ax.add_patch(Ellipse((cx, cy - 0.08), 0.34, 0.12, facecolor="none", edgecolor=w, linewidth=1.8, zorder=4))
        ax.add_patch(Ellipse((cx, cy - 0.22), 0.34, 0.12, facecolor="none", edgecolor=w, linewidth=1.8, zorder=4))
    else:
        ax.add_patch(Circle((cx, cy), 0.22, facecolor="none", edgecolor=w, linewidth=2.0, zorder=4))

    ax.text(
        cx,
        y0 - 0.17,
        label,
        ha="center",
        va="top",
        fontsize=8.3,
        color="#1E293B",
        zorder=5,
    )


def draw_ortho_connector(
    ax,
    points: list[tuple[float, float]],
    color: str = "#94A3B8",
    arrow: bool = True,
    dashed: bool = False,
):
    """Draw right-angle orthogonal connector segments with optional arrowhead on last segment."""
    if len(points) < 2:
        return
    if len(points) > 2 or not arrow:
        xs = [p[0] for p in (points[:-1] if arrow and len(points) > 2 else points)]
        ys = [p[1] for p in (points[:-1] if arrow and len(points) > 2 else points)]
        if len(xs) >= 2:
            ax.plot(xs, ys, color=color, linewidth=1.4, linestyle="--" if dashed else "-", zorder=2)
    if arrow:
        p_prev, p_end = points[-2], points[-1]
        if len(points) > 2:
            ax.plot([points[-3][0], p_prev[0]], [points[-3][1], p_prev[1]], color=color, linewidth=1.4, linestyle="--" if dashed else "-", zorder=2)
        arr = FancyArrowPatch(
            p_prev,
            p_end,
            arrowstyle="-|>,head_length=5.2,head_width=3.2",
            color=color,
            linewidth=1.4,
            linestyle="--" if dashed else "-",
            zorder=3,
        )
        ax.add_patch(arr)


# =====================================================================
#  STYLE 3: BYTEBYTEGO ILLUSTRATED ICON FLOW
# =====================================================================
def draw_bbg_group(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = "#FFFFFF",
    dotted: bool = True,
):
    rect = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.03,rounding_size=0.22",
        facecolor=fill,
        edgecolor="#334155",
        linewidth=1.6,
        linestyle=":" if dotted else "-",
        zorder=1,
    )
    ax.add_patch(rect)


def draw_bbg_step_label(
    ax,
    x: float,
    y: float,
    step: int | str,
    text: str = "",
    badge_fill: str = "#EDE9FE",
):
    """Draw ByteByteGo's circled step numeral + adjacent label."""
    badge = Circle(
        (x, y),
        radius=0.19,
        facecolor=badge_fill,
        edgecolor="#1E293B",
        linewidth=1.6,
        zorder=6,
    )
    ax.add_patch(badge)
    ax.text(x, y, str(step), ha="center", va="center", fontsize=8.8, fontweight="bold", color="#1E293B", zorder=7)
    if text:
        ax.text(x + 0.28, y, text, ha="left", va="center", fontsize=10.0, fontweight="normal", color="#1E293B", zorder=7)


def draw_bbg_node(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str = "",
    fill: str = "#EDE9FE",
    icon: str | None = None,
    label_below: str | None = None,
):
    """Draw a flat charcoal-outlined ByteByteGo component card or icon."""
    stroke = "#1E293B"
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.18",
        facecolor=fill,
        edgecolor=stroke,
        linewidth=1.8,
        zorder=3,
    )
    ax.add_patch(box)

    cx, cy = x + w / 2, y + h / 2
    if icon == "code":
        inner = FancyBboxPatch(
            (cx - 0.34, cy - 0.24),
            0.68,
            0.48,
            boxstyle="round,pad=0.02,rounding_size=0.10",
            facecolor="#FFFFFF",
            edgecolor=stroke,
            linewidth=1.7,
            zorder=4,
        )
        ax.add_patch(inner)
        ax.add_patch(Rectangle((cx - 0.34, cy + 0.10), 0.68, 0.14, facecolor="#C4B5FD", edgecolor=stroke, linewidth=1.4, zorder=5))
        ax.text(cx, cy - 0.06, "</>", ha="center", va="center", fontsize=10, fontweight="bold", color=stroke, zorder=6)
    elif icon == "chip":
        # Title on left, microchip icon on right inside pill
        ax.text(x + 0.22, cy, title, ha="left", va="center", fontsize=9.2, color=stroke, zorder=5)
        ix = x + w - 0.42
        ax.add_patch(Rectangle((ix - 0.14, cy - 0.14), 0.28, 0.28, facecolor="#93C5FD", edgecolor=stroke, linewidth=1.6, zorder=5))
        for d in (-0.08, 0.0, 0.08):
            ax.plot([ix - 0.22, ix - 0.14], [cy + d, cy + d], color=stroke, linewidth=1.4, zorder=4)
            ax.plot([ix + 0.14, ix + 0.22], [cy + d, cy + d], color=stroke, linewidth=1.4, zorder=4)
            ax.plot([ix + d, ix + d], [cy - 0.22, cy - 0.14], color=stroke, linewidth=1.4, zorder=4)
            ax.plot([ix + d, ix + d], [cy + 0.14, cy + 0.22], color=stroke, linewidth=1.4, zorder=4)
    elif icon == "lb":
        ax.add_patch(Circle((cx, cy), 0.15, facecolor="#A78BFA", edgecolor=stroke, linewidth=1.6, zorder=5))
    elif icon == "browser":
        ax.plot([x, x + w], [y + h * 0.72, y + h * 0.72], color=stroke, linewidth=1.5, zorder=4)
    elif icon == "mobile":
        ax.add_patch(Circle((cx, y + 0.14), 0.05, facecolor="#FFFFFF", edgecolor=stroke, linewidth=1.3, zorder=4))
    else:
        if title:
            ax.text(cx, cy, title, ha="center", va="center", fontsize=9.4, color=stroke, linespacing=1.25, zorder=5)

    if label_below:
        ax.text(cx, y - 0.16, label_below, ha="center", va="top", fontsize=8.8, color=stroke, linespacing=1.2, zorder=5)


def draw_bbg_cylinder(ax, cx: float, cy: float, w: float = 0.54, h: float = 0.56, fill: str = "#FDE047"):
    stroke = "#1E293B"
    eh = 0.16
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + eh / 2), w, h - eh, facecolor=fill, edgecolor="none", zorder=3))
    ax.add_patch(Ellipse((cx, cy - h / 2 + eh / 2), w, eh, facecolor=fill, edgecolor=stroke, linewidth=1.7, zorder=3))
    ax.plot([cx - w / 2, cx - w / 2], [cy - h / 2 + eh / 2, cy + h / 2 - eh / 2], color=stroke, linewidth=1.7, zorder=4)
    ax.plot([cx + w / 2, cx + w / 2], [cy - h / 2 + eh / 2, cy + h / 2 - eh / 2], color=stroke, linewidth=1.7, zorder=4)
    ax.add_patch(Ellipse((cx, cy + h / 2 - eh / 2), w, eh, facecolor="#FEF9C3", edgecolor=stroke, linewidth=1.7, zorder=5))


def draw_bbg_arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    rad: float = 0.0,
    dashed: bool = False,
    highlight: bool = True,
    envelope: bool = False,
):
    """Draw ByteByteGo's slate arrow with a middle lime-green directional highlight."""
    arr = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>,head_length=5.8,head_width=3.8",
        connectionstyle=f"arc3,rad={rad}",
        color="#475569",
        linewidth=1.6,
        linestyle="--" if dashed else "-",
        zorder=4,
    )
    ax.add_patch(arr)

    # Approximate quadratic Bezier midpoint & tangent for highlight / envelope
    x0, y0 = start
    x1, y1 = end
    dx, dy = x1 - x0, y1 - y0
    # Control point matching matplotlib arc3(rad)
    cx = 0.5 * (x0 + x1) + rad * dy
    cy = 0.5 * (y0 + y1) - rad * dx

    def bezier(t: float) -> tuple[float, float]:
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t**2 * x1
        by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t**2 * y1
        return bx, by

    if highlight and not dashed:
        ts = np.linspace(0.32, 0.66, 16)
        pts = [bezier(float(t)) for t in ts]
        ax.plot(
            [p[0] for p in pts],
            [p[1] for p in pts],
            color="#A3E635",
            linewidth=3.2,
            solid_capstyle="round",
            zorder=5,
        )

    if envelope:
        mx, my = bezier(0.52)
        env = FancyBboxPatch(
            (mx - 0.13, my - 0.09),
            0.26,
            0.18,
            boxstyle="round,pad=0.01,rounding_size=0.03",
            facecolor="#D9F99D",
            edgecolor="#1E293B",
            linewidth=1.3,
            zorder=7,
        )
        ax.add_patch(env)
        ax.plot([mx - 0.12, mx, mx + 0.12], [my + 0.07, my - 0.02, my + 0.07], color="#1E293B", linewidth=1.1, zorder=8)


def draw_png_icon(ax, cx: float, cy: float, path_or_url: str, size: float = 0.55, cache_dir: str = ".icon_cache"):
    """Embed an official PNG logo at (cx, cy) scaled to `size` inches."""
    import os
    import urllib.request

    local_path = path_or_url
    if path_or_url.startswith(("http://", "https://")):
        os.makedirs(cache_dir, exist_ok=True)
        fname = path_or_url.rstrip("/").split("/")[-1] or "icon.png"
        local_path = os.path.join(cache_dir, fname)
        if not os.path.isfile(local_path):
            urllib.request.urlretrieve(path_or_url, local_path)

    img = plt.imread(local_path)
    h_px = max(img.shape[0], 1)
    # At 300 DPI canvas, OffsetImage zoom=1 corresponds to 72 DPI points
    zoom = (size * 72.0) / h_px
    ab = AnnotationBbox(OffsetImage(img, zoom=zoom), (cx, cy), frameon=False, zorder=6)
    ax.add_artist(ab)


def draw_brand_logo(ax, cx: float, cy: float, brand: str, scale: float = 1.0):
    """Draw crisp vector brand logos & ByteByteGo duotone icons (never blank circles)."""
    s = scale
    stroke = "#1E293B"

    if brand == "prometheus":
        # Official Prometheus red-orange badge + white flame + base pedestal
        ax.add_patch(Circle((cx, cy), 0.30 * s, facecolor="#E6522C", edgecolor="none", zorder=4))
        flame = [
            (cx, cy + 0.22 * s),
            (cx + 0.09 * s, cy + 0.08 * s),
            (cx + 0.06 * s, cy + 0.14 * s),
            (cx + 0.15 * s, cy - 0.01 * s),
            (cx + 0.10 * s, cy - 0.10 * s),
            (cx - 0.10 * s, cy - 0.10 * s),
            (cx - 0.15 * s, cy - 0.01 * s),
            (cx - 0.06 * s, cy + 0.14 * s),
            (cx - 0.09 * s, cy + 0.08 * s),
        ]
        ax.add_patch(Polygon(flame, closed=True, facecolor="#FFFFFF", edgecolor="none", zorder=5))
        ax.plot([cx - 0.16 * s, cx + 0.16 * s], [cy - 0.14 * s, cy - 0.14 * s], color="#FFFFFF", linewidth=2.2 * s, zorder=6)
        ax.add_patch(Wedge((cx, cy - 0.16 * s), 0.09 * s, 180, 360, facecolor="#FFFFFF", edgecolor="none", zorder=6))

    elif brand == "grafana":
        # Official Grafana orange gear-spiral mark
        ax.add_patch(Circle((cx, cy), 0.30 * s, facecolor="#F46800", edgecolor="none", zorder=4))
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            gx = cx + 0.20 * s * math.cos(rad)
            gy = cy + 0.20 * s * math.sin(rad)
            ax.add_patch(Circle((gx, gy), 0.048 * s, facecolor="#FFFFFF", edgecolor="none", zorder=5))
        ax.add_patch(Circle((cx, cy), 0.18 * s, facecolor="#FFFFFF", edgecolor="none", zorder=5))
        ax.add_patch(Circle((cx + 0.02 * s, cy - 0.01 * s), 0.10 * s, facecolor="#F46800", edgecolor="none", zorder=6))
        ax.add_patch(Circle((cx + 0.04 * s, cy - 0.02 * s), 0.045 * s, facecolor="#FACC15", edgecolor="none", zorder=7))

    elif brand == "redis":
        # Official Redis 3-layer stacked isometric red prism + white top glyphs
        for idx, dy in enumerate((-0.18 * s, -0.09 * s, 0.0)):
            pts = [
                (cx - 0.36 * s, cy + dy),
                (cx, cy + dy + 0.16 * s),
                (cx + 0.36 * s, cy + dy),
                (cx, cy + dy - 0.16 * s),
            ]
            shade = "#A41E11" if idx < 2 else "#D82C20"
            ax.add_patch(Polygon(pts, closed=True, facecolor=shade, edgecolor="#FFFFFF", linewidth=1.1, zorder=4 + idx))
        # White geometric accents on top face
        ax.add_patch(Circle((cx - 0.11 * s, cy), 0.042 * s, facecolor="#FFFFFF", edgecolor="none", zorder=8))
        ax.add_patch(Polygon([(cx + 0.02 * s, cy + 0.06 * s), (cx + 0.16 * s, cy + 0.02 * s), (cx + 0.06 * s, cy - 0.06 * s)], closed=True, facecolor="#FFFFFF", edgecolor="none", zorder=8))
        ax.add_patch(Rectangle((cx - 0.04 * s, cy - 0.09 * s), 0.08 * s, 0.06 * s, facecolor="#FFFFFF", edgecolor="none", zorder=8))

    elif brand == "logstash":
        # Official Elastic Logstash tri-color mark (Yellow + Charcoal + Teal)
        ax.add_patch(Wedge((cx - 0.04 * s, cy + 0.14 * s), 0.22 * s, 90, 180, facecolor="#FEC514", edgecolor="none", zorder=5))
        ax.add_patch(Rectangle((cx - 0.26 * s, cy - 0.04 * s), 0.22 * s, 0.18 * s, facecolor="#FEC514", edgecolor="none", zorder=5))
        ax.add_patch(Wedge((cx - 0.04 * s, cy - 0.04 * s), 0.22 * s, 180, 270, facecolor="#231F20", edgecolor="none", zorder=5))
        ax.add_patch(Rectangle((cx + 0.00 * s, cy - 0.26 * s), 0.24 * s, 0.22 * s, facecolor="#00BFB3", edgecolor="none", zorder=5))

    elif brand == "elasticsearch":
        # Official Elasticsearch tri-band circular mark (Yellow cap, Charcoal bar, Teal cap)
        ax.add_patch(Wedge((cx, cy), 0.27 * s, 28, 152, facecolor="#FEC514", edgecolor="none", zorder=5))
        ax.add_patch(FancyBboxPatch((cx - 0.25 * s, cy - 0.055 * s), 0.44 * s, 0.11 * s, boxstyle="round,pad=0.01,rounding_size=0.05", facecolor="#343741", edgecolor="none", zorder=6))
        ax.add_patch(Wedge((cx, cy), 0.27 * s, 208, 332, facecolor="#00BFB3", edgecolor="none", zorder=5))

    elif brand == "kibana":
        # Official Kibana ribbon + teal arc mark
        ax.add_patch(Polygon([(cx - 0.24 * s, cy + 0.26 * s), (cx + 0.22 * s, cy + 0.26 * s), (cx - 0.24 * s, cy - 0.20 * s)], closed=True, facecolor="#F04E98", edgecolor="none", zorder=5))
        ax.add_patch(Polygon([(cx - 0.24 * s, cy + 0.04 * s), (cx - 0.02 * s, cy + 0.04 * s), (cx - 0.24 * s, cy - 0.18 * s)], closed=True, facecolor="#343741", edgecolor="none", zorder=6))
        ax.add_patch(Wedge((cx - 0.24 * s, cy - 0.26 * s), 0.48 * s, 0, 52, facecolor="#00BFB3", edgecolor="none", zorder=5))

    elif brand == "pie_chart":
        ax.add_patch(Wedge((cx, cy), 0.28 * s, 60, 360, facecolor="#ECFCCB", edgecolor=stroke, linewidth=1.7, zorder=4))
        ax.add_patch(Wedge((cx + 0.03 * s, cy + 0.02 * s), 0.28 * s, 0, 60, facecolor="#84CC16", edgecolor=stroke, linewidth=1.7, zorder=5))

    elif brand == "user_avatar":
        ax.add_patch(Circle((cx, cy), 0.38 * s, facecolor="#BFDBFE", edgecolor=stroke, linewidth=1.8, zorder=3))
        ax.add_patch(Circle((cx, cy + 0.10 * s), 0.12 * s, facecolor="#FFFFFF", edgecolor=stroke, linewidth=1.6, zorder=4))
        ax.add_patch(Wedge((cx, cy - 0.34 * s), 0.26 * s, 22, 158, facecolor="#FFFFFF", edgecolor=stroke, linewidth=1.6, zorder=4))

    elif brand == "iso_cubes":
        # 3 isometric 3D green cubes (Service Registry icon)
        for ox, oy in ((cx - 0.20 * s, cy - 0.14 * s), (cx + 0.20 * s, cy - 0.14 * s), (cx, cy + 0.18 * s)):
            r = 0.19 * s
            top = [(ox, oy + r), (ox + r * 0.86, oy + r * 0.5), (ox, oy), (ox - r * 0.86, oy + r * 0.5)]
            left = [(ox - r * 0.86, oy + r * 0.5), (ox, oy), (ox, oy - r * 0.9), (ox - r * 0.86, oy - r * 0.4)]
            right = [(ox, oy), (ox + r * 0.86, oy + r * 0.5), (ox + r * 0.86, oy - r * 0.4), (ox, oy - r * 0.9)]
            ax.add_patch(Polygon(top, closed=True, facecolor="#D9F99D", edgecolor=stroke, linewidth=1.4, zorder=5))
            ax.add_patch(Polygon(left, closed=True, facecolor="#A3E635", edgecolor=stroke, linewidth=1.4, zorder=5))
            ax.add_patch(Polygon(right, closed=True, facecolor="#84CC16", edgecolor=stroke, linewidth=1.4, zorder=5))

    elif brand == "queue_plus":
        # 2x2 grid of 3 green squares + bottom-right '+' sign
        for gx, gy in ((-0.16 * s, 0.04 * s), (0.04 * s, 0.04 * s), (-0.16 * s, -0.16 * s)):
            ax.add_patch(FancyBboxPatch((cx + gx, cy + gy), 0.14 * s, 0.14 * s, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="#A3E635", edgecolor=stroke, linewidth=1.5, zorder=5))
        px, py = cx + 0.11 * s, cy - 0.09 * s
        ax.plot([px - 0.07 * s, px + 0.07 * s], [py, py], color=stroke, linewidth=2.0, zorder=5)
        ax.plot([px, px], [py - 0.07 * s, py + 0.07 * s], color=stroke, linewidth=2.0, zorder=5)

    elif brand == "auth_badge":
        # Keycard + angled key icon (bottom-right of Authorization Server)
        ax.add_patch(FancyBboxPatch((cx - 0.22 * s, cy - 0.16 * s), 0.42 * s, 0.32 * s, boxstyle="round,pad=0.01,rounding_size=0.06", facecolor="#FFFFFF", edgecolor=stroke, linewidth=1.6, zorder=5))
        ax.add_patch(FancyBboxPatch((cx - 0.22 * s, cy + 0.04 * s), 0.42 * s, 0.12 * s, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="#FCA5A5", edgecolor=stroke, linewidth=1.4, zorder=6))
        ax.add_patch(Circle((cx + 0.12 * s, cy - 0.12 * s), 0.07 * s, facecolor="#FEF08A", edgecolor=stroke, linewidth=1.5, zorder=7))
        ax.plot([cx + 0.17 * s, cx + 0.29 * s], [cy - 0.17 * s, cy - 0.29 * s], color=stroke, linewidth=1.8, zorder=7)

    elif brand == "branch_tree":
        # Branching message router icon inside Distributed Messaging
        ax.add_patch(Circle((cx, cy - 0.16 * s), 0.065 * s, facecolor="#A3E635", edgecolor=stroke, linewidth=1.5, zorder=5))
        ax.plot([cx, cx], [cy - 0.09 * s, cy + 0.20 * s], color=stroke, linewidth=1.6, zorder=4)
        ax.plot([cx, cx - 0.16 * s], [cy - 0.02 * s, cy + 0.10 * s], color=stroke, linewidth=1.6, zorder=4)
        ax.plot([cx, cx + 0.18 * s], [cy - 0.04 * s, cy + 0.06 * s], color=stroke, linewidth=1.6, zorder=4)
        ax.add_patch(Circle((cx + 0.21 * s, cy + 0.08 * s), 0.05 * s, facecolor="#D9F99D", edgecolor=stroke, linewidth=1.4, zorder=5))

    elif brand == "clipboard_log":
        ax.add_patch(FancyBboxPatch((cx - 0.22 * s, cy - 0.28 * s), 0.44 * s, 0.52 * s, boxstyle="round,pad=0.01,rounding_size=0.06", facecolor="#BEF264", edgecolor=stroke, linewidth=1.7, zorder=4))
        ax.add_patch(FancyBboxPatch((cx - 0.10 * s, cy + 0.18 * s), 0.20 * s, 0.10 * s, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="#FFFFFF", edgecolor=stroke, linewidth=1.5, zorder=5))
        ax.text(cx, cy - 0.04 * s, "Log", ha="center", va="center", fontsize=8.0 * s, fontweight="bold", color=stroke, zorder=6)


# =====================================================================
#  STYLE 4: SYSTEM DESIGN BLUEPRINT POSTER
# =====================================================================
def draw_blueprint_header(ax, x: float, y: float, title: str):
    """Draw editorial serif poster title + 3-color legend (Metrics, Options/Algo, Security)."""
    ax.text(
        x,
        y,
        title,
        ha="center",
        va="center",
        fontfamily="DejaVu Serif",
        fontsize=22,
        fontweight="bold",
        color="#1E293B",
        linespacing=1.2,
    )
    legend_items = [
        ("Metrics", "metrics", -2.15),
        ("Options / Algo", "options", 0.0),
        ("Security", "security", 2.15),
    ]
    ly = y - 0.88
    for label, key, dx in legend_items:
        fill, border, ink = BLUEPRINT_CALLOUT_COLORS[key]
        box = FancyBboxPatch(
            (x + dx - 0.82, ly - 0.19),
            1.64,
            0.38,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fill,
            edgecolor=border,
            linewidth=1.2,
            zorder=3,
        )
        ax.add_patch(box)
        ax.text(x + dx, ly, label, ha="center", va="center", fontsize=8.3, fontweight="bold", color=ink, zorder=4)


def draw_blueprint_section(ax, x: float, y: float, w: float, h: float, title: str, title_right: bool = False):
    rect = Rectangle(
        (x, y),
        w,
        h,
        facecolor="#F4F6F8",
        edgecolor="#CBD5E1",
        linewidth=1.2,
        zorder=1,
    )
    ax.add_patch(rect)
    tx = (x + w - 0.22) if title_right else (x + 0.22)
    ha = "right" if title_right else "left"
    ax.text(
        tx,
        y + h - 0.26,
        title.upper(),
        ha=ha,
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color="#0F172A",
        zorder=2,
    )


def draw_blueprint_callout(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    bullets: list[str],
    kind: str = "metrics",
):
    fill, border, ink = BLUEPRINT_CALLOUT_COLORS[kind]
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.1,
        zorder=3,
    )
    ax.add_patch(box)
    text = "\n".join(f"• {b}" for b in bullets)
    ax.text(
        x + 0.12,
        y + h / 2,
        text,
        ha="left",
        va="center",
        fontsize=6.9,
        color=ink,
        linespacing=1.32,
        zorder=4,
    )


def draw_blueprint_block(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    tags: str = "",
    role: str = "edge",
):
    fill, border, ink = BLUEPRINT_BLOCK_COLORS.get(role, BLUEPRINT_BLOCK_COLORS["edge"])
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.3,
        zorder=3,
    )
    ax.add_patch(box)
    if tags:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=ink, zorder=4)
        ax.text(x + w / 2, y + h * 0.28, tags, ha="center", va="center", fontsize=7.0, fontweight="bold", color=ink, alpha=0.90, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=ink, zorder=4)


def draw_cylinder(ax, cx: float, cy: float, w: float, h: float, label: str, color: str = "#D97706"):
    eh = min(0.22, h * 0.24)
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + eh / 2), w, h - eh, facecolor=color, edgecolor="none", zorder=3))
    ax.add_patch(Ellipse((cx, cy - h / 2 + eh / 2), w, eh, facecolor=color, edgecolor="#FFFFFF", linewidth=0.8, zorder=3))
    ax.add_patch(Ellipse((cx, cy + h / 2 - eh / 2), w, eh, facecolor="#FDBA74" if color == "#D97706" else "#6EE7B7", edgecolor="#FFFFFF", linewidth=1.0, zorder=4))
    ax.text(cx, cy - 0.04, label, ha="center", va="center", fontsize=7.6, fontweight="bold", color="#FFFFFF", linespacing=1.2, zorder=5)


def draw_queue_bar(ax, x: float, y: float, w: float, h: float, items: list[str], label: str = ""):
    n = max(len(items), 1)
    cell_w = w / n
    for idx, item in enumerate(items):
        cx0 = x + idx * cell_w
        ax.add_patch(
            Rectangle(
                (cx0, y),
                cell_w,
                h,
                facecolor="#6366F1",
                edgecolor="#FFFFFF",
                linewidth=1.1,
                zorder=3,
            )
        )
        ax.text(cx0 + cell_w / 2, y + h / 2, item, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#FFFFFF", zorder=4)
    if label:
        ax.text(x + w / 2, y - 0.16, label, ha="center", va="top", fontsize=7.5, fontweight="bold", color="#334155", zorder=4)


def draw_mini_table(
    ax,
    x: float,
    y: float,
    w: float,
    headers: list[str],
    rows: list[list[str]],
    title: str = "",
):
    cols = len(headers)
    cw = w / cols
    rh = 0.24
    total_rows = 1 + len(rows)
    if title:
        ax.text(x, y + total_rows * rh + 0.08, title, ha="left", va="bottom", fontsize=7.0, fontweight="bold", style="italic", color="#334155", zorder=4)
    # Header
    hy = y + len(rows) * rh
    for c, htext in enumerate(headers):
        ax.add_patch(Rectangle((x + c * cw, hy), cw, rh, facecolor="#FED7AA", edgecolor="#EA580C", linewidth=0.9, zorder=3))
        ax.text(x + (c + 0.5) * cw, hy + rh / 2, htext, ha="center", va="center", fontsize=6.8, fontweight="bold", color="#7C2D12", zorder=4)
    # Rows
    for r_idx, row in enumerate(rows):
        ry = y + (len(rows) - 1 - r_idx) * rh
        for c, val in enumerate(row):
            ax.add_patch(Rectangle((x + c * cw, ry), cw, rh, facecolor="#FFF7ED", edgecolor="#FDBA74", linewidth=0.8, zorder=3))
            ax.text(x + (c + 0.5) * cw, ry + rh / 2, val, ha="center", va="center", fontsize=6.5, color="#431407", zorder=4)


# =====================================================================
#  STYLE 5: SEQUENCE DIAGRAM PRIMITIVES
# =====================================================================
def draw_lifeline(
    ax,
    x: float,
    y_top: float,
    y_bottom: float,
    title: str,
    subtitle: str = "",
    color_key: str = "blue",
    w: float = 2.1,
    h: float = 0.78,
):
    """Draw a sequence diagram participant header, dashed lifeline, and footer cap."""
    fill, border, ink = PALETTE_STYLE1.get(color_key, PALETTE_STYLE1["blue"])
    # Dashed vertical lifeline
    ax.plot([x, x], [y_bottom + 0.28, y_top - h], color="#94A3B8", linewidth=1.4, linestyle="--", zorder=1)
    # Top participant box
    draw_card(ax, x - w / 2, y_top - h, w, h, title, subtitle, color_key=color_key, title_size=8.8, sub_size=7.0)
    # Bottom anchor cap
    cap = FancyBboxPatch(
        (x - w * 0.36, y_bottom),
        w * 0.72,
        0.28,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.1,
        zorder=3,
    )
    ax.add_patch(cap)
    ax.text(x, y_bottom + 0.14, title, ha="center", va="center", fontsize=7.2, fontweight="bold", color=ink, zorder=4)


def draw_activation_bar(ax, x: float, y_top: float, y_bottom: float, color_key: str = "blue", w: float = 0.18):
    """Draw a vertical execution activation bar centered on a lifeline."""
    fill, border, _ = PALETTE_STYLE1.get(color_key, PALETTE_STYLE1["blue"])
    ax.add_patch(
        Rectangle((x - w / 2, y_bottom), w, y_top - y_bottom, facecolor=fill, edgecolor=border, linewidth=1.3, zorder=3)
    )


def draw_seq_message(
    ax,
    x1: float,
    x2: float,
    y: float,
    label: str,
    step: int | str | None = None,
    is_return: bool = False,
    is_async: bool = False,
    color: str = "#334155",
):
    """Draw a horizontal sequence message (or self-call loop when x1 == x2)."""
    ls = "--" if (is_return or is_async) else "-"
    if abs(x1 - x2) < 0.05:
        loop_w, loop_h = 0.65, 0.32
        ax.plot([x1 + 0.09, x1 + loop_w, x1 + loop_w], [y, y, y - loop_h], color=color, linewidth=1.5, linestyle=ls, zorder=4)
        arr = FancyArrowPatch(
            (x1 + loop_w, y - loop_h),
            (x1 + 0.09, y - loop_h),
            arrowstyle="-|>,head_length=6,head_width=3.5",
            color=color,
            linewidth=1.5,
            linestyle=ls,
            zorder=4,
        )
        ax.add_patch(arr)
        ax.text(
            x1 + loop_w + 0.10,
            y - loop_h / 2,
            f"{f'[{step}] ' if step is not None else ''}{label}",
            ha="left",
            va="center",
            fontsize=7.3,
            fontweight="bold" if not is_return else "normal",
            color=color,
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="#E2E8F0", linewidth=0.8),
            zorder=5,
        )
        return

    sign = 1 if x2 > x1 else -1
    sx, ex = x1 + sign * 0.10, x2 - sign * 0.10
    arr = FancyArrowPatch(
        (sx, y),
        (ex, y),
        arrowstyle="-|>,head_length=6.5,head_width=3.8",
        color=color,
        linewidth=1.6,
        linestyle=ls,
        zorder=4,
    )
    ax.add_patch(arr)
    mx = (sx + ex) / 2
    prefix = f"{step}. " if step is not None else ""
    ax.text(
        mx,
        y + 0.14,
        f"{prefix}{label}",
        ha="center",
        va="bottom",
        fontsize=7.6,
        fontweight="bold" if not is_return else "normal",
        color=color,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=0.75),
        zorder=5,
    )


def draw_seq_frame(ax, x: float, y: float, w: float, h: float, kind: str = "alt", condition: str = ""):
    """Draw a UML sequence interaction frame (alt / opt / loop / par)."""
    rect = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor="#F8FAFC",
        edgecolor="#64748B",
        linewidth=1.2,
        linestyle="--",
        alpha=0.55,
        zorder=1,
    )
    ax.add_patch(rect)
    tag_w = max(0.75, len(kind) * 0.11 + 0.35)
    ax.add_patch(Rectangle((x, y + h - 0.30), tag_w, 0.30, facecolor="#334155", edgecolor="none", zorder=2))
    ax.text(x + tag_w / 2, y + h - 0.15, kind.upper(), ha="center", va="center", fontsize=7.4, fontweight="bold", color="#FFFFFF", zorder=3)
    if condition:
        ax.text(
            x + tag_w + 0.15,
            y + h - 0.15,
            f"[{condition}]",
            ha="left",
            va="center",
            fontsize=7.5,
            fontweight="bold",
            color="#334155",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=0.7),
            zorder=6,
        )


# =====================================================================
#  STYLE 6: DATA-FLOW / ML PIPELINE PRIMITIVES
# =====================================================================
def draw_pipeline_stage(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    metric: str = "",
    color_key: str = "teal",
    step: int | str | None = None,
    gid: str | None = None,
    diff_status: str | None = None,
):
    """Draw a data/ML pipeline stage card with an optional inline telemetry pill."""
    draw_card(ax, x, y, w, h, title, subtitle, color_key=color_key, step=step, gid=gid, diff_status=diff_status)
    if metric:
        _, border, ink = PALETTE_STYLE1.get(color_key, PALETTE_STYLE1["teal"])
        pill_w = min(w - 0.24, max(1.15, len(metric) * 0.082 + 0.26))
        pill = FancyBboxPatch(
            (x + (w - pill_w) / 2, y - 0.14),
            pill_w,
            0.26,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#FFFFFF",
            edgecolor=border,
            linewidth=1.1,
            zorder=5,
        )
        ax.add_patch(pill)
        ax.text(x + w / 2, y - 0.01, metric, ha="center", va="center", fontsize=6.9, fontweight="bold", color=ink, zorder=6)


def draw_stream_bus(ax, x1: float, x2: float, y: float, label: str, color: str = "#6366F1"):
    """Draw a horizontal streaming/event bus bar with a centered topic badge."""
    ax.plot([x1, x2], [y, y], color=color, linewidth=3.4, solid_capstyle="round", zorder=3)
    ax.text(
        (x1 + x2) / 2,
        y,
        label,
        ha="center",
        va="center",
        fontsize=7.6,
        fontweight="bold",
        color="#FFFFFF",
        bbox=dict(boxstyle="round,pad=0.22", facecolor=color, edgecolor="#FFFFFF", linewidth=1.2),
        zorder=5,
    )


# =====================================================================
#  STYLE 7: ERD / DATABASE SCHEMA PRIMITIVES
# =====================================================================
def draw_erd_table(
    ax,
    x: float,
    y: float,
    w: float,
    table_name: str,
    columns: list[tuple[str, str, str]],
    header_color: str = "#1E3A8A",
    row_h: float = 0.30,
) -> dict[str, dict[str, tuple[float, float]]]:
    """
    Draw an ERD table box with PK/FK/UK badges.
    columns: list of (key_badge, col_name, col_type), e.g. [("PK", "id", "UUID"), ("FK", "user_id", "UUID")].
    Returns anchor points {"left": (x, cy), "right": (x+w, cy)} for every column name.
    """
    header_h = 0.40
    total_h = header_h + len(columns) * row_h
    # Shadow + outer frame
    ax.add_patch(
        FancyBboxPatch((x + 0.04, y - 0.04), w, total_h, boxstyle="round,pad=0.02,rounding_size=0.08", facecolor="#E2E8F0", edgecolor="none", alpha=0.6, zorder=2)
    )
    ax.add_patch(
        FancyBboxPatch((x, y), w, total_h, boxstyle="round,pad=0.02,rounding_size=0.08", facecolor="#FFFFFF", edgecolor="#94A3B8", linewidth=1.4, zorder=3)
    )
    # Header bar
    ax.add_patch(Rectangle((x, y + total_h - header_h), w, header_h, facecolor=header_color, edgecolor="none", zorder=4))
    ax.text(x + w / 2, y + total_h - header_h / 2, table_name, ha="center", va="center", fontsize=8.6, fontweight="bold", color="#FFFFFF", zorder=5)

    anchors: dict[str, dict[str, tuple[float, float]]] = {}
    badge_colors = {"PK": ("#FEF3C7", "#D97706", "#92400E"), "FK": ("#DBEAFE", "#2563EB", "#1E40AF"), "UK": ("#DCFCE7", "#16A34A", "#166534")}

    for idx, (badge, col_name, col_type) in enumerate(columns):
        ry = y + total_h - header_h - (idx + 1) * row_h
        cy = ry + row_h / 2
        if idx > 0:
            ax.plot([x + 0.04, x + w - 0.04], [ry + row_h, ry + row_h], color="#E2E8F0", linewidth=0.8, zorder=4)
        if badge and badge.upper() in badge_colors:
            bf, bb, bi = badge_colors[badge.upper()]
            ax.add_patch(
                FancyBboxPatch((x + 0.08, cy - 0.09), 0.34, 0.18, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor=bf, edgecolor=bb, linewidth=0.8, zorder=5)
            )
            ax.text(x + 0.25, cy, badge.upper(), ha="center", va="center", fontsize=6.0, fontweight="bold", color=bi, zorder=6)
        ax.text(x + 0.50, cy, col_name, ha="left", va="center", fontsize=7.4, fontweight="bold" if badge.upper() == "PK" else "normal", color="#0F172A", zorder=5)
        ax.text(x + w - 0.10, cy, col_type, ha="right", va="center", fontsize=6.8, color="#64748B", zorder=5)
        anchors[col_name] = {"left": (x, cy), "right": (x + w, cy)}
    return anchors


def draw_erd_relation(
    ax,
    p1: tuple[float, float],
    p2: tuple[float, float],
    cardinality: str = "1:N",
    label: str = "",
    color: str = "#475569",
    mid_x: float | None = None,
):
    """Draw an orthogonal ERD relationship connector with cardinality pill."""
    mx = mid_x if mid_x is not None else (p1[0] + p2[0]) / 2.0
    ax.plot([p1[0], mx, mx, p2[0]], [p1[1], p1[1], p2[1], p2[1]], color=color, linewidth=1.5, zorder=3)
    # Endpoint markers
    ax.add_patch(Circle(p1, 0.055, facecolor="#FFFFFF", edgecolor=color, linewidth=1.4, zorder=4))
    ax.add_patch(Circle(p2, 0.055, facecolor=color, edgecolor=color, linewidth=1.4, zorder=4))
    badge_text = f"{cardinality} {label}".strip()
    ax.text(
        mx,
        (p1[1] + p2[1]) / 2.0,
        badge_text,
        ha="center",
        va="center",
        fontsize=6.8,
        fontweight="bold",
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=0.9),
        zorder=5,
    )


# =====================================================================
#  STANDALONE INTERACTIVE HTML EXPORT (Zoom/Pan, Inspector, Dark/Light)
# =====================================================================
def export_interactive_html(
    fig,
    out_path: str,
    title: str = "System Architecture Diagram",
    subtitle: str = "",
    nodes: list[dict] | None = None,
    edges: list[dict] | None = None,
    validation_report: dict | None = None,
    bg: str = "#FAFBFD",
) -> str:
    """
    Export a Matplotlib figure as a zero-dependency standalone interactive HTML viewer
    with inline semantic SVG (`id="node-..."`, `id="edge-..."`), direct on-canvas click
    to highlight upstream/downstream paths, live edge flow animation, PR diff filter,
    search, Semantic Inspector sidebar, light/dark chrome, and SVG/PDF export.
    """
    svg_buf = io.StringIO()
    fig.savefig(svg_buf, format="svg", facecolor=bg, bbox_inches="tight", pad_inches=0.18)
    svg_markup = svg_buf.getvalue()
    if svg_markup.lstrip().startswith("<?xml"):
        svg_markup = svg_markup[svg_markup.find("<svg") :]

    nodes_json = json.dumps(nodes or [], indent=2)
    edges_json = json.dumps(edges or [], indent=2)
    val_badge = ""
    if validation_report:
        ok = validation_report.get("ok", True)
        errs = validation_report.get("error_count", 0)
        warns = validation_report.get("warning_count", 0)
        cls = "badge-ok" if ok else "badge-err"
        val_badge = f'<span class="badge {cls}">Layout Gate: {"PASS" if ok else "FAIL"} ({errs} err / {warns} warn)</span>'

    has_diff = any(n.get("diff_status") for n in (nodes or []))
    diff_btn = '<button id="diff-btn" onclick="toggleDiffOnly()">Changed Only</button>' if has_diff else ""

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(title)}</title>
<style>
  :root {{ --bg: #f8fafc; --panel: #ffffff; --border: #e2e8f0; --text: #0f172a; --muted: #475569; --accent: #2563eb; }}
  body.dark {{ --bg: #0f172a; --panel: #1e293b; --border: #334155; --text: #f8fafc; --muted: #94a3b8; --accent: #60a5fa; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }}
  header {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 10px 18px; background: var(--panel); border-bottom: 1px solid var(--border); }}
  header h1 {{ margin: 0; font-size: 16px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  header p {{ margin: 2px 0 0; font-size: 12px; color: var(--muted); }}
  .toolbar {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  button {{ background: var(--panel); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 6px 10px; font-size: 12px; cursor: pointer; transition: all 0.15s; }}
  button:hover, button.active-btn {{ border-color: var(--accent); color: var(--accent); font-weight: 600; }}
  .badge {{ font-size: 11px; padding: 3px 8px; border-radius: 999px; font-weight: 600; }}
  .badge-ok {{ background: #dcfce7; color: #166534; }}
  .badge-err {{ background: #fee2e2; color: #991b1b; }}
  main {{ flex: 1; display: flex; min-height: 0; }}
  #viewport {{ flex: 1; overflow: hidden; position: relative; cursor: grab; background: var(--bg); }}
  #viewport:active {{ cursor: grabbing; }}
  #stage {{ transform-origin: 0 0; position: absolute; top: 20px; left: 20px; }}
  #stage svg {{ display: block; max-width: none; height: auto; border-radius: 10px; box-shadow: 0 8px 28px rgba(15,23,42,0.10); }}
  #stage svg g[id^="text_"] {{ pointer-events: none; }}
  #stage svg g[id^="node-"] {{ cursor: pointer; transition: opacity 0.2s, filter 0.2s; }}
  #stage svg g[id^="node-"]:hover path {{ filter: drop-shadow(0 0 6px rgba(37,99,235,0.45)); }}
  #stage svg g[id^="edge-"] {{ transition: opacity 0.2s, filter 0.2s; }}
  #stage.has-focus svg g[id^="node-"].dimmed, #stage.has-focus svg g[id^="edge-"].dimmed {{ opacity: 0.18; }}
  #stage.has-focus svg g[id^="node-"].focused path {{ stroke-width: 2.8px !important; filter: drop-shadow(0 0 8px rgba(37,99,235,0.60)); }}
  #stage.has-focus svg g[id^="edge-"].focused path {{ stroke-width: 2.6px !important; filter: drop-shadow(0 0 5px rgba(37,99,235,0.45)); }}
  @keyframes dashflow {{ to {{ stroke-dashoffset: -24; }} }}
  #stage.live-flow svg g[id^="edge-"] path {{ stroke-dasharray: 7 5 !important; animation: dashflow 0.85s linear infinite; }}
  aside {{ width: 340px; background: var(--panel); border-left: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; }}
  .search-wrap {{ padding: 10px 12px; border-bottom: 1px solid var(--border); }}
  .search-wrap input {{ width: 100%; padding: 7px 10px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 13px; }}
  #node-list {{ flex: 1; overflow-y: auto; padding: 8px 12px; }}
  .node-card {{ border: 1px solid var(--border); border-radius: 8px; padding: 9px 11px; margin-bottom: 8px; cursor: pointer; background: var(--bg); transition: border-color 0.15s; }}
  .node-card:hover, .node-card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
  .node-title {{ font-weight: 700; font-size: 13px; display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
  .node-meta {{ font-size: 11px; color: var(--muted); margin-top: 3px; }}
  .node-exp {{ font-size: 12px; margin-top: 6px; line-height: 1.45; }}
  .src-chip {{ display: inline-block; margin-top: 6px; font-family: ui-monospace, monospace; font-size: 11px; background: rgba(37,99,235,0.12); color: var(--accent); padding: 2px 6px; border-radius: 4px; }}
  .diff-pill {{ font-size: 10px; padding: 1px 6px; border-radius: 999px; font-weight: 700; text-transform: uppercase; }}
  .diff-added {{ background: #dcfce7; color: #166534; }}
  .diff-modified {{ background: #fef3c7; color: #92400e; }}
  .diff-deleted {{ background: #fee2e2; color: #991b1b; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>{html.escape(title)} {val_badge}</h1>
    <p>{html.escape(subtitle or "Click any diagram box to trace upstream/downstream paths · Wheel to zoom · Drag to pan")}</p>
  </div>
  <div class="toolbar">
    <button id="flow-btn" onclick="toggleFlow()">Live Flow</button>
    {diff_btn}
    <button onclick="clearFocus()">Clear Focus</button>
    <button onclick="zoomBy(1.2)">Zoom +</button>
    <button onclick="zoomBy(0.83)">Zoom -</button>
    <button onclick="resetView()">Fit</button>
    <button onclick="toggleTheme()">Light / Dark</button>
    <button onclick="downloadSVG()">Download SVG</button>
    <button onclick="window.print()">Print / PDF</button>
  </div>
</header>
<main>
  <div id="viewport"><div id="stage">{svg_markup}</div></div>
  <aside>
    <div class="search-wrap"><input id="search" placeholder="Search components, zones, files..." oninput="renderNodes()" /></div>
    <div id="node-list"></div>
  </aside>
</main>
<script>
const NODES = {nodes_json};
const EDGES = {edges_json};
let scale = 0.72, tx = 20, ty = 20, dragging = false, moved = false, sx = 0, sy = 0;
let focusedNodeId = null, diffOnly = false;
const vp = document.getElementById("viewport");
const stage = document.getElementById("stage");

function applyTransform() {{ stage.style.transform = `translate(${{tx}}px, ${{ty}}px) scale(${{scale}})`; }}
function zoomBy(f) {{ scale = Math.min(3.0, Math.max(0.2, scale * f)); applyTransform(); }}
function resetView() {{
  const svg = stage.querySelector("svg");
  if (svg) {{
    const r = vp.getBoundingClientRect();
    const w = svg.viewBox.baseVal.width || svg.getBoundingClientRect().width || 1200;
    const h = svg.viewBox.baseVal.height || svg.getBoundingClientRect().height || 800;
    scale = Math.min((r.width - 40) / w, (r.height - 40) / h, 1.0);
  }} else {{ scale = 0.72; }}
  tx = 20; ty = 20; applyTransform();
}}
vp.addEventListener("wheel", (e) => {{ e.preventDefault(); zoomBy(e.deltaY < 0 ? 1.12 : 0.89); }}, {{ passive: false }});
vp.addEventListener("mousedown", (e) => {{ dragging = true; moved = false; sx = e.clientX - tx; sy = e.clientY - ty; }});
window.addEventListener("mouseup", () => dragging = false);
window.addEventListener("mousemove", (e) => {{
  if (!dragging) return;
  if (Math.abs(e.clientX - sx - tx) > 3 || Math.abs(e.clientY - sy - ty) > 3) moved = true;
  tx = e.clientX - sx; ty = e.clientY - sy; applyTransform();
}});
vp.addEventListener("click", (e) => {{
  if (moved) return;
  const g = e.target.closest('g[id^="node-"]');
  if (g) {{
    const nid = g.id.slice(5);
    focusNode(focusedNodeId === nid ? null : nid);
  }} else if (!e.target.closest('g[id^="edge-"]')) {{
    clearFocus();
  }}
}});

function focusNode(nid) {{
  focusedNodeId = nid;
  const allNodeEls = stage.querySelectorAll('g[id^="node-"]');
  const allEdgeEls = stage.querySelectorAll('g[id^="edge-"]');
  if (!nid) {{
    stage.classList.remove("has-focus");
    allNodeEls.forEach(el => el.classList.remove("focused", "dimmed"));
    allEdgeEls.forEach(el => el.classList.remove("focused", "dimmed"));
    renderNodes();
    return;
  }}
  stage.classList.add("has-focus");
  const neighborNodes = new Set([nid]);
  const activeEdgeIdx = new Set();
  EDGES.forEach((e, idx) => {{
    if (e.from === nid || e.to === nid) {{
      neighborNodes.add(e.from);
      neighborNodes.add(e.to);
      activeEdgeIdx.add(idx);
    }}
  }});
  allNodeEls.forEach(el => {{
    const id = el.id.slice(5);
    el.classList.toggle("focused", neighborNodes.has(id));
    el.classList.toggle("dimmed", !neighborNodes.has(id));
  }});
  allEdgeEls.forEach(el => {{
    const parts = el.id.split("-");
    const idx = parseInt(parts[1], 10);
    const hit = activeEdgeIdx.has(idx);
    el.classList.toggle("focused", hit);
    el.classList.toggle("dimmed", !hit);
  }});
  renderNodes();
  const card = document.getElementById("card-" + nid);
  if (card) card.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
}}

function clearFocus() {{ focusNode(null); }}
function toggleFlow() {{
  stage.classList.toggle("live-flow");
  document.getElementById("flow-btn").classList.toggle("active-btn");
}}
function toggleDiffOnly() {{
  diffOnly = !diffOnly;
  const btn = document.getElementById("diff-btn");
  if (btn) btn.classList.toggle("active-btn", diffOnly);
  renderNodes();
}}
function toggleTheme() {{ document.body.classList.toggle("dark"); }}
function downloadSVG() {{
  const svg = stage.querySelector("svg").outerHTML;
  const blob = new Blob([svg], {{ type: "image/svg+xml;charset=utf-8" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "{html.escape(title.lower().replace(' ', '_'))}.svg";
  a.click();
}}
function renderNodes() {{
  const q = document.getElementById("search").value.toLowerCase();
  const list = document.getElementById("node-list");
  const filtered = NODES.filter(n => (!diffOnly || n.diff_status) && JSON.stringify(n).toLowerCase().includes(q));
  if (!filtered.length) {{ list.innerHTML = '<p style="color:var(--muted);font-size:12px;">No matching components.</p>'; return; }}
  list.innerHTML = filtered.map((n) => {{
    const active = focusedNodeId === n.id ? "active" : "";
    const dpill = n.diff_status ? `<span class="diff-pill diff-${{n.diff_status}}">${{n.diff_status}}</span>` : "";
    return `
    <div id="card-${{n.id}}" class="node-card ${{active}}" onclick="focusNode('${{n.id}}')">
      <div class="node-title"><span>${{n.step ? '#' + n.step + ' · ' : ''}}${{n.title || n.id}}</span>${{dpill}}</div>
      <div class="node-meta">${{n.zone ? 'Zone: ' + n.zone : ''}} ${{n.subtitle ? '· ' + n.subtitle.replace(/\\n/g, ' ') : ''}}</div>
      ${{n.explanation ? `<div class="node-exp">${{n.explanation}}</div>` : ''}}
      ${{n.source_file ? `<div class="src-chip">${{n.source_file}}</div>` : ''}}
    </div>`;
  }}).join("");
}}
renderNodes();
window.addEventListener("load", resetView);
</script>
</body>
</html>"""

    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return out_path
