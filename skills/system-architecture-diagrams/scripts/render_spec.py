#!/usr/bin/env python3
"""
render_spec.py — Declarative JSON Spec Auto-Layout, PR Diff Overlay & Multi-Format Renderer

Features:
1. Auto-Layout: Automatically computes coordinates via `auto_layout.py` when `x, y, w, h` are omitted.
2. PR / Git Diff Overlay (`--highlight-diff [REF]` or `--changed-files`): Matches `node.source_file`
   against changed files in git to highlight `+ NEW`, `~ MOD`, and `- DEL` components.
3. Layout Gate: Runs `LayoutValidator` before saving.
4. Multi-Format Output: Exports 300-DPI PNG, vector SVG, and standalone Interactive HTML
   with semantic SVG IDs (`node-<id>`, `edge-<idx>`), click-to-highlight paths, and Live Flow.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
from typing import Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import matplotlib.pyplot as plt
from auto_layout import compute_auto_layout, needs_auto_layout
from diagram_kit import (
    DIFF_BADGE_STYLES,
    draw_arrow,
    draw_card,
    draw_pipeline_stage,
    draw_zone,
    export_interactive_html,
    new_canvas,
)
from layout_validator import LayoutValidator
from matplotlib.patches import FancyBboxPatch


def _anchor_pair(src: dict[str, Any], dst: dict[str, Any]) -> tuple[tuple[float, float], tuple[float, float]]:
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
        return (scx, sy + sh), (dcx, dy - (0.14 if dst.get("metric") else 0.0))
    return (scx, sy - (0.14 if src.get("metric") else 0.0)), (dcx, dy + dh)


def collect_git_diff_map(diff_ref: str, repo_dir: str | None = None) -> dict[str, str]:
    """
    Return a mapping {normalized_rel_path: 'added' | 'modified' | 'deleted'} from git.
    Use diff_ref='WORKTREE' to inspect uncommitted working-tree changes, or a git ref
    like 'HEAD~1' or 'main...HEAD'.
    """
    cwd = repo_dir or os.getcwd()
    diff_map: dict[str, str] = {}
    try:
        if diff_ref.upper() == "WORKTREE":
            proc = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False,
            )
            for line in proc.stdout.splitlines():
                if len(line) < 4:
                    continue
                code = line[:2].strip()
                path = line[3:].strip().split(" -> ")[-1].replace("\\", "/")
                if code in ("A", "??"):
                    diff_map[path] = "added"
                elif code == "D":
                    diff_map[path] = "deleted"
                else:
                    diff_map[path] = "modified"
        else:
            proc = subprocess.run(
                ["git", "diff", "--name-status", diff_ref],
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False,
            )
            for line in proc.stdout.splitlines():
                parts = line.strip().split("\t")
                if len(parts) < 2:
                    continue
                status_char = parts[0][0].upper()
                path = parts[-1].replace("\\", "/")
                if status_char == "A":
                    diff_map[path] = "added"
                elif status_char == "D":
                    diff_map[path] = "deleted"
                else:
                    diff_map[path] = "modified"
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Warning: could not collect git diff: {exc}", file=sys.stderr)
    return diff_map


def parse_changed_files_arg(changed_files: str) -> dict[str, str]:
    """Parse comma-separated 'path[:status]' entries (default status='modified')."""
    out: dict[str, str] = {}
    for item in changed_files.split(","):
        item = item.strip()
        if not item:
            continue
        if ":" in item:
            p, st = item.rsplit(":", 1)
            st_norm = st.strip().lower()
            if st_norm in ("added", "modified", "deleted"):
                out[p.strip().replace("\\", "/")] = st_norm
                continue
        out[item.replace("\\", "/")] = "modified"
    return out


def apply_diff_overlay(spec: dict[str, Any], diff_map: dict[str, str]) -> int:
    """Match node `source_file` paths against `diff_map` and tag `node['diff_status']`."""
    if not diff_map:
        return 0
    matched = 0
    for n in spec.get("nodes", []):
        if n.get("diff_status") in ("added", "modified", "deleted"):
            matched += 1
            continue
        src = str(n.get("source_file", "")).split(":")[0].strip().replace("\\", "/")
        if not src:
            continue
        for changed_path, status in diff_map.items():
            if src == changed_path or changed_path.endswith("/" + src) or src.endswith("/" + changed_path):
                n["diff_status"] = status
                matched += 1
                break
    return matched


def _draw_diff_legend(ax, w: float, h: float) -> None:
    """Render a compact PR Diff Legend pill row in the top-right corner."""
    items = [("added", "+ NEW"), ("modified", "~ MOD"), ("deleted", "- DEL")]
    x_cursor = w - 0.55 - len(items) * 0.82
    y = h - 0.44
    ax.text(x_cursor - 0.12, y + 0.11, "PR Diff:", ha="right", va="center", fontsize=7.5, fontweight="bold", color="#334155")
    for idx, (kind, label) in enumerate(items):
        _, dfill, dborder, dink = DIFF_BADGE_STYLES[kind]
        bx = x_cursor + idx * 0.82
        pill = FancyBboxPatch(
            (bx, y),
            0.72,
            0.22,
            boxstyle="round,pad=0.02,rounding_size=0.07",
            facecolor=dfill,
            edgecolor=dborder,
            linewidth=1.1,
            zorder=6,
        )
        ax.add_patch(pill)
        ax.text(bx + 0.36, y + 0.11, label, ha="center", va="center", fontsize=6.4, fontweight="bold", color=dink, zorder=7)


def render_spec(
    spec: dict[str, Any],
    out_png: str | None = None,
    out_svg: str | None = None,
    out_html: str | None = None,
    allow_errors: bool = False,
    force_auto_layout: bool = False,
    diff_map: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Auto-layout (if needed), apply PR diff overlay, validate, and render PNG/SVG/HTML."""
    working = copy.deepcopy(spec)
    used_auto_layout = False
    if force_auto_layout or needs_auto_layout(working):
        working = compute_auto_layout(working)
        used_auto_layout = True

    diff_matched = apply_diff_overlay(working, diff_map or {})
    any_diff = any(n.get("diff_status") in DIFF_BADGE_STYLES for n in working.get("nodes", []))

    report = LayoutValidator.from_spec(working).validate()
    if not report.ok and not allow_errors:
        raise ValueError(f"Layout validation failed with {len(report.errors)} error(s): {report.errors}")

    canvas = working.get("canvas", {})
    w = float(canvas.get("width", 18.0))
    h = float(canvas.get("height", 10.6))
    bg = str(canvas.get("bg", "#FAFBFD"))
    style = str(working.get("style", "zoned_cards"))

    fig, ax = new_canvas(w, h, bg=bg)

    title = str(working.get("title", "System Architecture"))
    subtitle = str(working.get("subtitle", ""))
    title_x = w / 2.0 if not any_diff else max(4.5, (w - 3.0) / 2.0)
    ax.text(title_x, h - 0.38, title, ha="center", va="center", fontsize=15.0, fontweight="bold", color="#0F172A")
    if subtitle:
        ax.text(title_x, h - 0.76, subtitle, ha="center", va="center", fontsize=9.2, color="#475569")
    if any_diff:
        _draw_diff_legend(ax, w, h)

    for z in working.get("zones", []):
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

    node_map: dict[str, dict[str, Any]] = {}
    for n in working.get("nodes", []):
        nid = str(n["id"])
        node_map[nid] = n
        if style == "dataflow" or n.get("metric"):
            draw_pipeline_stage(
                ax,
                float(n["x"]),
                float(n["y"]),
                float(n["w"]),
                float(n["h"]),
                str(n.get("title", nid)),
                str(n.get("subtitle", "")),
                metric=str(n.get("metric", "")),
                color_key=str(n.get("color", "blue")),
                step=n.get("step"),
                gid=nid,
                diff_status=n.get("diff_status"),
            )
        else:
            draw_card(
                ax,
                float(n["x"]),
                float(n["y"]),
                float(n["w"]),
                float(n["h"]),
                str(n.get("title", nid)),
                str(n.get("subtitle", "")),
                color_key=str(n.get("color", "blue")),
                step=n.get("step"),
                dashed=bool(n.get("dashed", False)),
                gid=nid,
                diff_status=n.get("diff_status"),
            )

    for idx, e in enumerate(working.get("edges", [])):
        src = node_map.get(e["from"])
        dst = node_map.get(e["to"])
        if not src or not dst:
            continue
        edge_gid = f"edge-{idx}-{e['from']}-{e['to']}"
        p1, p2 = _anchor_pair(src, dst)
        if e.get("points") and len(e["points"]) >= 2:
            pts = [tuple(p) for p in e["points"]]
            for i in range(len(pts) - 2):
                (seg_line,) = ax.plot(
                    [pts[i][0], pts[i + 1][0]],
                    [pts[i][1], pts[i + 1][1]],
                    color=str(e.get("color", "#475569")),
                    linewidth=1.55,
                    linestyle="--" if e.get("dashed") else "-",
                    zorder=4,
                )
                seg_line.set_gid(f"{edge_gid}-seg{i}")
            draw_arrow(
                ax,
                pts[-2],
                pts[-1],
                color=str(e.get("color", "#475569")),
                label=str(e.get("label", "")),
                dashed=bool(e.get("dashed", False)),
                gid=edge_gid,
            )
        else:
            draw_arrow(
                ax,
                p1,
                p2,
                color=str(e.get("color", "#475569")),
                label=str(e.get("label", "")),
                label_offset=(0.0, 0.0) if abs(p1[0] - p2[0]) < 0.05 else (0.0, 0.16),
                dashed=bool(e.get("dashed", False)),
                rad=float(e.get("rad", 0.0)),
                gid=edge_gid,
            )

    outputs: dict[str, str] = {}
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
            nodes=working.get("nodes", []),
            edges=working.get("edges", []),
            validation_report=report.to_dict(),
            bg=bg,
        )
        outputs["html"] = os.path.abspath(out_html)

    plt.close(fig)
    return {
        "auto_layout_applied": used_auto_layout,
        "diff_nodes_highlighted": diff_matched,
        "validation": report.to_dict(),
        "outputs": outputs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-layout, validate & render a declarative diagram JSON spec.")
    parser.add_argument("spec_path", help="Path to diagram_spec.json")
    parser.add_argument("--out-png", help="Output 300-DPI PNG path")
    parser.add_argument("--out-svg", help="Output SVG path")
    parser.add_argument("--out-html", help="Output standalone Interactive HTML path")
    parser.add_argument("--auto-layout", action="store_true", help="Force pure-Python auto-layout even if coordinates exist")
    parser.add_argument(
        "--highlight-diff",
        type=str,
        help="Git ref (e.g. HEAD~1, main...HEAD, or WORKTREE) to highlight changed components via source_file",
    )
    parser.add_argument(
        "--changed-files",
        type=str,
        help="Comma-separated path[:added|modified|deleted] overrides for PR diff highlighting",
    )
    parser.add_argument("--repo-dir", type=str, help="Repository root for git diff lookup")
    parser.add_argument("--allow-errors", action="store_true", help="Render even if validation reports errors")
    args = parser.parse_args()

    with open(args.spec_path, "r", encoding="utf-8") as fh:
        spec = json.load(fh)

    diff_map: dict[str, str] = {}
    if args.highlight_diff:
        diff_map.update(collect_git_diff_map(args.highlight_diff, repo_dir=args.repo_dir))
    if args.changed_files:
        diff_map.update(parse_changed_files_arg(args.changed_files))

    result = render_spec(
        spec,
        out_png=args.out_png,
        out_svg=args.out_svg,
        out_html=args.out_html,
        allow_errors=args.allow_errors,
        force_auto_layout=args.auto_layout,
        diff_map=diff_map,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["validation"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
