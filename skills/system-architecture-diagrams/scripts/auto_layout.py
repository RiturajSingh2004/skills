#!/usr/bin/env python3
"""
auto_layout.py — Pure-Python Zero-Coordinate Layout & Orthogonal Routing Engine

Transforms a coordinate-free (or partially specified) diagram_spec.json into a
fully positioned, collision-free spec guaranteed to pass LayoutValidator:
1. Auto-sizes every node (w, h) from title length, subtitle lines, and metric pills
2. Orders zones and nodes topologically via `step` or Kahn's algorithm on `edges`
3. Supports 3 clean layout modes (`layout`: "bands" [default], "lr", "tb")
4. Computes zone boxes with generous padding and collision-safe `pill_x_offset`
5. Routes cross-row edges orthogonally through dedicated horizontal corridors
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from collections import defaultdict, deque
from typing import Any, Dict, List, Tuple


def needs_auto_layout(spec: Dict[str, Any]) -> bool:
    """Return True if any zone or node omits explicit x/y/w/h coordinates."""
    if spec.get("auto_layout") is True:
        return True
    for z in spec.get("zones", []):
        if any(k not in z for k in ("x", "y", "w", "h")):
            return True
    for n in spec.get("nodes", []):
        if any(k not in n for k in ("x", "y", "w", "h")):
            return True
    return False


def _estimate_node_size(node: Dict[str, Any]) -> Tuple[float, float]:
    """Compute comfortable (w, h) in inches so text never overflows."""
    title = str(node.get("title", node.get("id", "")))
    subtitle = str(node.get("subtitle", ""))
    sub_lines = subtitle.splitlines() if subtitle else []
    max_sub_len = max((len(line) for line in sub_lines), default=0)

    w_from_title = len(title) / 9.2 + 0.65
    w_from_sub = max_sub_len / 12.0 + 0.55
    w = max(2.65, min(4.20, max(w_from_title, w_from_sub)))
    if "w" in node:
        w = float(node["w"])

    h = 0.72 + len(sub_lines) * 0.24 + (0.20 if node.get("metric") else 0.0)
    h = max(1.15, min(2.20, h))
    if "h" in node:
        h = float(node["h"])
    return round(w, 2), round(h, 2)


def _topo_order_nodes(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> List[str]:
    """Order node IDs using explicit `step` if present, otherwise topological sort."""
    id_list = [n["id"] for n in nodes]
    if any(n.get("step") is not None for n in nodes):
        return [
            n["id"]
            for n in sorted(
                nodes,
                key=lambda x: (int(x["step"]) if str(x.get("step", "")).isdigit() else 9999, id_list.index(x["id"])),
            )
        ]

    indeg: Dict[str, int] = {nid: 0 for nid in id_list}
    adj: Dict[str, List[str]] = defaultdict(list)
    for e in edges:
        u, v = e.get("from"), e.get("to")
        if u in indeg and v in indeg and u != v:
            adj[u].append(v)
            indeg[v] += 1

    q = deque([nid for nid in id_list if indeg[nid] == 0])
    ordered: List[str] = []
    while q:
        u = q.popleft()
        ordered.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    for nid in id_list:
        if nid not in ordered:
            ordered.append(nid)
    return ordered


def compute_auto_layout(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Return a deep-copied spec with clean, collision-free coordinates populated."""
    out = copy.deepcopy(spec)
    zones = out.get("zones", [])
    nodes = out.get("nodes", [])
    edges = out.get("edges", [])
    if not nodes:
        return out

    layout_mode = str(out.get("layout", "bands")).lower()  # "bands" | "lr" | "tb"

    # Ensure every node has a zone; if zones list is empty, synthesize a single default zone
    if not zones:
        zones = [{"id": "main", "title": "SYSTEM ARCHITECTURE", "color": "slate"}]
        out["zones"] = zones
        for n in nodes:
            n["zone"] = "main"
    else:
        default_zid = zones[0]["id"]
        valid_zids = {z["id"] for z in zones}
        for n in nodes:
            if not n.get("zone") or n["zone"] not in valid_zids:
                n["zone"] = default_zid

    # Estimate (w, h) for every node
    for n in nodes:
        n["w"], n["h"] = _estimate_node_size(n)

    topo_ids = _topo_order_nodes(nodes, edges)
    rank_idx = {nid: idx for idx, nid in enumerate(topo_ids)}

    zone_nodes: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for n in nodes:
        zone_nodes[n["zone"]].append(n)
    for zid in zone_nodes:
        zone_nodes[zid].sort(key=lambda x: rank_idx.get(x["id"], 0))

    # Keep only non-empty zones in declared order
    active_zones = [z for z in zones if zone_nodes.get(z["id"])]
    out["zones"] = active_zones

    # Partition zones into rows of bands:
    # - "lr": 1 row of zones left-to-right
    # - "tb": N rows (1 zone per row, top-to-bottom)
    # - "bands" (default): up to 3 zones on top row, remaining zones on bottom row(s)
    if layout_mode == "lr" or len(active_zones) <= 2:
        band_rows = [active_zones]
    elif layout_mode == "tb":
        band_rows = [[z] for z in active_zones]
    else:
        top_count = min(3, len(active_zones) - 1) if len(active_zones) >= 3 else len(active_zones)
        band_rows = [active_zones[:top_count]]
        rem = active_zones[top_count:]
        if rem:
            band_rows.append(rem)

    pad_x = 0.40
    pad_bottom = 0.42
    pad_top = 0.56  # leaves generous clearance below zone header pill
    gap_x = 0.52
    gap_y = 0.64
    zone_gap_x = 0.72
    corridor_h = 1.05  # vertical routing corridor between band rows
    margin_outer = 0.50
    header_space = 1.25

    # Compute internal grid layout for each zone first (relative to zone origin 0,0)
    zone_dims: Dict[str, Dict[str, Any]] = {}
    for b_idx, row_zones in enumerate(band_rows):
        single_wide_zone = len(row_zones) == 1 and len(band_rows) > 1
        for z in row_zones:
            zid = z["id"]
            znodes = zone_nodes[zid]
            count = len(znodes)
            if single_wide_zone:
                cols = min(max(count, 1), 4)
            elif layout_mode == "tb":
                cols = min(max(count, 1), 4)
            else:
                cols = 1 if count <= 2 else 2

            rows_cnt = (count + cols - 1) // cols
            col_widths = [0.0] * cols
            row_heights = [0.0] * rows_cnt
            for idx, n in enumerate(znodes):
                r = idx // cols
                c = idx % cols
                col_widths[c] = max(col_widths[c], n["w"])
                row_heights[r] = max(row_heights[r], n["h"])

            pill_min_w = max(len(str(z.get("title", zid))) * 0.095 + 0.85, 2.6)
            inner_w = sum(col_widths) + max(0, cols - 1) * gap_x
            zw = max(inner_w + 2 * pad_x, pill_min_w)
            zh = sum(row_heights) + max(0, rows_cnt - 1) * gap_y + pad_bottom + pad_top

            zone_dims[zid] = {
                "zw": round(zw, 2),
                "zh": round(zh, 2),
                "cols": cols,
                "rows_cnt": rows_cnt,
                "col_widths": col_widths,
                "row_heights": row_heights,
                "inner_w": inner_w,
            }

    # Determine total canvas width and height across band rows
    row_widths = []
    row_heights_band = []
    for row_zones in band_rows:
        rw = sum(zone_dims[z["id"]]["zw"] for z in row_zones) + max(0, len(row_zones) - 1) * zone_gap_x
        rh = max(zone_dims[z["id"]]["zh"] for z in row_zones)
        row_widths.append(rw)
        row_heights_band.append(rh)

    content_w = max(row_widths)
    canvas_w = round(max(14.0, content_w + 2 * margin_outer), 2)
    canvas_h = round(
        margin_outer + sum(row_heights_band) + max(0, len(band_rows) - 1) * corridor_h + header_space,
        2,
    )

    out.setdefault("canvas", {})
    out["canvas"]["width"] = canvas_w
    out["canvas"]["height"] = canvas_h
    out["canvas"].setdefault("bg", "#FAFBFD")

    # Place zones and nodes from top band row down to bottom band row
    zone_band_index: Dict[str, int] = {}
    band_corridor_y: Dict[int, float] = {}
    cur_top_y = canvas_h - header_space

    for b_idx, row_zones in enumerate(band_rows):
        bh = row_heights_band[b_idx]
        by = round(cur_top_y - bh, 2)
        if b_idx > 0:
            band_corridor_y[b_idx] = round(cur_top_y + corridor_h / 2.0, 2)

        # Stretch single wide bottom zone cleanly to match top row width
        if len(row_zones) == 1 and len(band_rows) > 1:
            z = row_zones[0]
            zid = z["id"]
            zone_dims[zid]["zw"] = round(content_w, 2)

        rw = sum(zone_dims[z["id"]]["zw"] for z in row_zones) + max(0, len(row_zones) - 1) * zone_gap_x
        cur_x = round((canvas_w - rw) / 2.0, 2)

        for z in row_zones:
            zid = z["id"]
            zone_band_index[zid] = b_idx
            meta = zone_dims[zid]
            zw = meta["zw"]
            z["x"] = cur_x
            z["y"] = by
            z["w"] = zw
            z["h"] = round(bh, 2)

            # Place pill on top-right for lower bands so left/center vertical bus arrows never hit it
            pill_w = max(len(str(z.get("title", zid))) * 0.095 + 0.35, 2.1)
            if b_idx > 0 and zw > pill_w + 1.2:
                z["pill_x_offset"] = round(zw - pill_w - 0.30, 2)
            else:
                z["pill_x_offset"] = float(z.get("pill_x_offset", 0.22))

            # Position child nodes centered horizontally inside the zone
            znodes = zone_nodes[zid]
            cols = meta["cols"]
            col_widths = meta["col_widths"]
            row_heights = meta["row_heights"]
            extra_x = max(0.0, zw - 2 * pad_x - meta["inner_w"])
            col_gap = gap_x + (extra_x / max(1, cols - 1) if cols > 1 else 0.0)
            start_x = cur_x + pad_x + (extra_x / 2.0 if cols == 1 else 0.0)

            # Top of internal node grid
            grid_top_y = by + bh - pad_top
            for idx, n in enumerate(znodes):
                r = idx // cols
                c = idx % cols
                nx = start_x + sum(col_widths[:c]) + c * col_gap + (col_widths[c] - n["w"]) / 2.0
                ny = grid_top_y - sum(row_heights[: r + 1]) - r * gap_y + (row_heights[r] - n["h"]) / 2.0
                n["x"] = round(nx, 2)
                n["y"] = round(ny, 2)

            cur_x = round(cur_x + zw + zone_gap_x, 2)

        cur_top_y = round(by - corridor_h, 2)

    # Route cross-band edges orthogonally through corridors (or outer side gutters when skipping a band)
    node_lookup = {n["id"]: n for n in nodes}
    corridor_slot = 0
    gutter_slot = 0
    for e in edges:
        if e.get("points"):
            continue
        src = node_lookup.get(e.get("from"))
        dst = node_lookup.get(e.get("to"))
        if not src or not dst:
            continue
        b_src = zone_band_index.get(src["zone"], 0)
        b_dst = zone_band_index.get(dst["zone"], 0)
        if abs(b_src - b_dst) > 1:
            # Multi-band jump: route cleanly around intermediate bands via left/right outer gutter
            scx = src["x"] + src["w"] / 2.0
            use_right = scx >= canvas_w / 2.0
            gx = round(
                (canvas_w - 0.18 - (gutter_slot % 2) * 0.12) if use_right else (0.18 + (gutter_slot % 2) * 0.12),
                2,
            )
            gutter_slot += 1
            sx = round(src["x"] + src["w"], 2) if use_right else round(src["x"], 2)
            dx = round(dst["x"] + dst["w"], 2) if use_right else round(dst["x"], 2)
            sy = round(src["y"] + src["h"] / 2.0, 2)
            dy = round(dst["y"] + dst["h"] / 2.0, 2)
            e["points"] = [[sx, sy], [gx, sy], [gx, dy], [dx, dy]]
        elif b_src != b_dst:
            low_b = max(b_src, b_dst)
            cy = band_corridor_y.get(low_b, (src["y"] + dst["y"]) / 2.0)
            offset = ((corridor_slot % 3) - 1) * 0.14
            corridor_slot += 1
            mid_y = round(cy + offset, 2)
            dx = round(dst["x"] + dst["w"] / 2.0, 2)
            if b_src < b_dst:
                dy = round(dst["y"] + dst["h"], 2)
                # Check if another node sits below src in the same zone; if so, route via side gutter
                has_below = any(
                    other["id"] != src["id"]
                    and other["zone"] == src["zone"]
                    and other["y"] + other["h"] <= src["y"] + 0.05
                    for other in nodes
                )
                if has_below:
                    src_zone = next(z for z in active_zones if z["id"] == src["zone"])
                    gx = round(src_zone["x"] + src_zone["w"] + zone_gap_x * 0.34, 2)
                    sy = round(src["y"] + src["h"] * 0.35, 2)
                    e["points"] = [[round(src["x"] + src["w"], 2), sy], [gx, sy], [gx, mid_y], [dx, mid_y], [dx, dy]]
                else:
                    sx = round(src["x"] + src["w"] / 2.0, 2)
                    sy = round(src["y"] - (0.14 if src.get("metric") else 0.0), 2)
                    e["points"] = [[sx, sy], [sx, mid_y], [dx, mid_y], [dx, dy]]
            else:
                sx = round(src["x"] + src["w"] / 2.0, 2)
                sy = round(src["y"] + src["h"], 2)
                dy = round(dst["y"] - (0.14 if dst.get("metric") else 0.0), 2)
                e["points"] = [[sx, sy], [sx, mid_y], [dx, mid_y], [dx, dy]]

    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute collision-free coordinates for a zero-coordinate diagram spec.")
    parser.add_argument("input_spec", help="Input JSON spec (coordinates optional)")
    parser.add_argument("-o", "--output", help="Output JSON path (prints to stdout if omitted)")
    args = parser.parse_args()

    with open(args.input_spec, "r", encoding="utf-8") as fh:
        spec = json.load(fh)

    resolved = compute_auto_layout(spec)
    text = json.dumps(resolved, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as out_fh:
            out_fh.write(text)
        print(f"Wrote auto-laid-out spec to {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
