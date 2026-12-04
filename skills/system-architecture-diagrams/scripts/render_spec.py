#!/usr/bin/env python3
"""
render_spec.py — Declarative JSON Spec Validator & Multi-Format Renderer

Reads a declarative diagram_spec.json, runs the automated LayoutValidator
overlap/bounds/pill-collision gate, and exports 300-DPI PNG, vector SVG,
and a zero-dependency standalone Interactive HTML viewer in one command.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import matplotlib.pyplot as plt
from diagram_kit import (
    draw_arrow,
    draw_card,
    draw_pipeline_stage,
    draw_zone,
    export_interactive_html,
    new_canvas,
)
from layout_validator import LayoutValidator


def _anchor_pair(src: Dict[str, Any], dst: Dict[str, Any]) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Choose clean box-edge anchors between two rectangular nodes."""
    sx, sy, sw, sh = src["x"], src["y"], src["w"], src["h"]
    dx, dy, dw, dh = dst["x"], dst["y"], dst["w"], dst["h"]
    scx, scy = sx + sw / 2.0, sy + sh / 2.0
    dcx, dcy = dx + dw / 2.0, dy + dh / 2.0

    if abs(dcx - scx) >= abs(dcy - scy):
        if dcx >= scx:
            return (sx + sw, scy), (dx, dcy)
        return (sx, scy), (dx + dw, dcy)
    if dcy >= scy:
        return (scx, sy + sh), (dcx, dy)
    return (scx, sy), (dcx, dy + dh)


def render_spec(
    spec: Dict[str, Any],
    out_png: str | None = None,
    out_svg: str | None = None,
    out_html: str | None = None,
    allow_errors: bool = False,
) -> Dict[str, Any]:
    """Validate and render a declarative diagram spec to PNG, SVG, and/or interactive HTML."""
    report = LayoutValidator.from_spec(spec).validate()
    if not report.ok and not allow_errors:
        raise ValueError(f"Layout validation failed with {len(report.errors)} error(s): {report.errors}")

    canvas = spec.get("canvas", {})
    w = float(canvas.get("width", 18.0))
    h = float(canvas.get("height", 10.6))
    bg = str(canvas.get("bg", "#FAFBFD"))
    style = str(spec.get("style", "zoned_cards"))

    fig, ax = new_canvas(w, h, bg=bg)

    # Title block
    title = str(spec.get("title", "System Architecture"))
    subtitle = str(spec.get("subtitle", ""))
    ax.text(w / 2.0, h - 0.38, title, ha="center", va="center", fontsize=15.0, fontweight="bold", color="#0F172A")
    if subtitle:
        ax.text(w / 2.0, h - 0.76, subtitle, ha="center", va="center", fontsize=9.2, color="#475569")

    # Zones
    for z in spec.get("zones", []):
        draw_zone(
            ax,
            float(z["x"]),
            float(z["y"]),
            float(z["w"]),
            float(z["h"]),
            str(z.get("title", z["id"])),
            color_key=str(z.get("color", "slate")),
            dashed=bool(z.get("dashed", True)),
            pill_x_offset=float(z.get("pill_x_offset", 0.22)),
        )

    # Nodes
    node_map: Dict[str, Dict[str, Any]] = {}
    for n in spec.get("nodes", []):
        node_map[n["id"]] = n
        if style == "dataflow" or n.get("metric"):
            draw_pipeline_stage(
                ax,
                float(n["x"]),
                float(n["y"]),
                float(n["w"]),
                float(n["h"]),
                str(n.get("title", n["id"])),
                str(n.get("subtitle", "")),
                metric=str(n.get("metric", "")),
                color_key=str(n.get("color", "blue")),
                step=n.get("step"),
            )
        else:
            draw_card(
                ax,
                float(n["x"]),
                float(n["y"]),
                float(n["w"]),
                float(n["h"]),
                str(n.get("title", n["id"])),
                str(n.get("subtitle", "")),
                color_key=str(n.get("color", "blue")),
                step=n.get("step"),
                dashed=bool(n.get("dashed", False)),
            )

    # Edges
    for e in spec.get("edges", []):
        src = node_map.get(e["from"])
        dst = node_map.get(e["to"])
        if not src or not dst:
            continue
        p1, p2 = _anchor_pair(src, dst)
        if e.get("points") and len(e["points"]) >= 2:
            pts = [tuple(p) for p in e["points"]]
            for i in range(len(pts) - 2):
                ax.plot(
                    [pts[i][0], pts[i + 1][0]],
                    [pts[i][1], pts[i + 1][1]],
                    color=str(e.get("color", "#475569")),
                    linewidth=1.55,
                    linestyle="--" if e.get("dashed") else "-",
                    zorder=4,
                )
            draw_arrow(
                ax,
                pts[-2],
                pts[-1],
                color=str(e.get("color", "#475569")),
                label=str(e.get("label", "")),
                dashed=bool(e.get("dashed", False)),
            )
        else:
            draw_arrow(
                ax,
                p1,
                p2,
                color=str(e.get("color", "#475569")),
                label=str(e.get("label", "")),
                dashed=bool(e.get("dashed", False)),
                rad=float(e.get("rad", 0.0)),
            )

    outputs: Dict[str, str] = {}
    if out_png:
        os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
        fig.savefig(out_png, dpi=300, facecolor=bg, bbox_inches="tight", pad_inches=0.18)
        outputs["png"] = os.path.abspath(out_png)
    if out_svg:
        os.makedirs(os.path.dirname(os.path.abspath(out_svg)), exist_ok=True)
        fig.savefig(out_svg, format="svg", facecolor=bg, bbox_inches="tight", pad_inches=0.18)
        outputs["svg"] = os.path.abspath(out_svg)
    if out_html:
        os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
        export_interactive_html(
            fig,
            out_html,
            title=title,
            subtitle=subtitle,
            nodes=spec.get("nodes", []),
            validation_report=report.to_dict(),
            bg=bg,
        )
        outputs["html"] = os.path.abspath(out_html)

    plt.close(fig)
    return {"validation": report.to_dict(), "outputs": outputs}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate & render a declarative diagram JSON spec.")
    parser.add_argument("spec_path", help="Path to diagram_spec.json")
    parser.add_argument("--out-png", help="Output 300-DPI PNG path")
    parser.add_argument("--out-svg", help="Output SVG path")
    parser.add_argument("--out-html", help="Output standalone Interactive HTML path")
    parser.add_argument("--allow-errors", action="store_true", help="Render even if validation reports errors")
    args = parser.parse_args()

    with open(args.spec_path, "r", encoding="utf-8") as fh:
        spec = json.load(fh)

    result = render_spec(
        spec,
        out_png=args.out_png,
        out_svg=args.out_svg,
        out_html=args.out_html,
        allow_errors=args.allow_errors,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["validation"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
