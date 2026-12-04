#!/usr/bin/env python3
"""
layout_validator.py — Automated Anti-Overlap & Geometry Gate for Architecture Diagrams

Validates a declarative diagram specification (JSON) or programmatically registered
boxes/zones/edges BEFORE rendering to guarantee:
1. All zones and nodes stay within canvas bounds
2. Zero sibling node-to-node overlaps (and warns on cramped spacing < 0.20 in)
3. Nodes fit cleanly inside their assigned zone without colliding with the zone header pill
4. Edges do not slice through zone header pills or unrelated intermediate nodes
5. Node titles and subtitles fit within their box dimensions (text overflow estimator)
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class Rect:
    id: str
    x: float
    y: float
    w: float
    h: float
    kind: str = "node"
    zone: Optional[str] = None
    title: str = ""
    subtitle: str = ""

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def center(self) -> Tuple[float, float]:
        return (self.x + self.w / 2.0, self.y + self.h / 2.0)

    def intersects(self, other: "Rect", margin: float = 0.0) -> bool:
        return not (
            self.x2 + margin <= other.x
            or other.x2 + margin <= self.x
            or self.y2 + margin <= other.y
            or other.y2 + margin <= self.y
        )


def _segment_intersects_rect(
    p1: Tuple[float, float], p2: Tuple[float, float], r: Rect, shrink: float = 0.02
) -> bool:
    """Liang-Barsky line-segment vs axis-aligned rectangle intersection test."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    rx1, ry1 = r.x + shrink, r.y + shrink
    rx2, ry2 = r.x2 - shrink, r.y2 - shrink
    if rx1 >= rx2 or ry1 >= ry2:
        return False

    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - rx1), (dx, rx2 - x1), (-dy, y1 - ry1), (dy, ry2 - y1)):
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                if t > t0:
                    t0 = t
            else:
                if t < t0:
                    return False
                if t < t1:
                    t1 = t
    return t0 <= t1


@dataclass
class ValidationReport:
    ok: bool
    errors: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[Dict[str, Any]] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings,
            "stats": self.stats,
        }


class LayoutValidator:
    """Deterministic geometry & readability checker for 1-unit-per-inch diagrams."""

    def __init__(self, canvas_w: float = 18.0, canvas_h: float = 10.6, min_gap: float = 0.18):
        self.canvas_w = float(canvas_w)
        self.canvas_h = float(canvas_h)
        self.min_gap = float(min_gap)
        self.zones: Dict[str, Rect] = {}
        self.zone_pills: Dict[str, Rect] = {}
        self.nodes: Dict[str, Rect] = {}
        self.edges: List[Dict[str, Any]] = []

    def add_zone(
        self,
        zone_id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        pill_x_offset: float = 0.22,
    ) -> None:
        self.zones[zone_id] = Rect(id=zone_id, x=x, y=y, w=w, h=h, kind="zone", title=title)
        pill_w = max(len(title) * 0.095 + 0.35, 2.1)
        self.zone_pills[zone_id] = Rect(
            id=f"{zone_id}__pill",
            x=x + pill_x_offset,
            y=y + h - 0.17,
            w=pill_w,
            h=0.34,
            kind="zone_pill",
            title=title,
        )

    def add_node(
        self,
        node_id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        subtitle: str = "",
        zone: Optional[str] = None,
    ) -> None:
        self.nodes[node_id] = Rect(
            id=node_id, x=x, y=y, w=w, h=h, kind="node", zone=zone, title=title, subtitle=subtitle
        )

    def add_edge(
        self,
        src_id: str,
        dst_id: str,
        points: Optional[List[Tuple[float, float]]] = None,
        label: str = "",
    ) -> None:
        self.edges.append({"src": src_id, "dst": dst_id, "points": points, "label": label})

    @classmethod
    def from_spec(cls, spec: Dict[str, Any]) -> "LayoutValidator":
        canvas = spec.get("canvas", {})
        v = cls(
            canvas_w=float(canvas.get("width", 18.0)),
            canvas_h=float(canvas.get("height", 10.6)),
        )
        for z in spec.get("zones", []):
            v.add_zone(
                zone_id=str(z["id"]),
                x=float(z["x"]),
                y=float(z["y"]),
                w=float(z["w"]),
                h=float(z["h"]),
                title=str(z.get("title", "")),
                pill_x_offset=float(z.get("pill_x_offset", 0.22)),
            )
        for n in spec.get("nodes", []):
            v.add_node(
                node_id=str(n["id"]),
                x=float(n["x"]),
                y=float(n["y"]),
                w=float(n["w"]),
                h=float(n["h"]),
                title=str(n.get("title", "")),
                subtitle=str(n.get("subtitle", "")),
                zone=n.get("zone"),
            )
        for e in spec.get("edges", []):
            pts = [tuple(p) for p in e["points"]] if e.get("points") else None
            v.add_edge(
                src_id=str(e["from"]),
                dst_id=str(e["to"]),
                points=pts,
                label=str(e.get("label", "")),
            )
        return v

    def validate(self) -> ValidationReport:
        errors: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []

        # 1. Canvas bounds check
        for item in list(self.zones.values()) + list(self.nodes.values()):
            if item.x < 0 or item.y < 0 or item.x2 > self.canvas_w or item.y2 > self.canvas_h:
                errors.append(
                    {
                        "code": "OUT_OF_BOUNDS",
                        "element": item.id,
                        "message": (
                            f"{item.kind} '{item.id}' ({item.x:.2f},{item.y:.2f}..{item.x2:.2f},{item.y2:.2f}) "
                            f"exceeds canvas ({self.canvas_w}x{self.canvas_h})."
                        ),
                    }
                )

        # 2. Sibling node overlap & cramped margin check
        node_list = list(self.nodes.values())
        for i in range(len(node_list)):
            for j in range(i + 1, len(node_list)):
                a, b = node_list[i], node_list[j]
                if a.intersects(b, margin=-0.01):
                    errors.append(
                        {
                            "code": "NODE_OVERLAP",
                            "elements": [a.id, b.id],
                            "message": f"Nodes '{a.id}' and '{b.id}' overlap.",
                        }
                    )
                elif a.intersects(b, margin=self.min_gap):
                    warnings.append(
                        {
                            "code": "CRAMPED_SPACING",
                            "elements": [a.id, b.id],
                            "message": f"Nodes '{a.id}' and '{b.id}' have less than {self.min_gap:.2f} in clearance.",
                        }
                    )

        # 3. Zone containment & zone pill clearance
        for n in node_list:
            if n.zone and n.zone in self.zones:
                z = self.zones[n.zone]
                if n.x < z.x + 0.05 or n.y < z.y + 0.05 or n.x2 > z.x2 - 0.05 or n.y2 > z.y2 - 0.12:
                    errors.append(
                        {
                            "code": "ZONE_OVERFLOW",
                            "element": n.id,
                            "zone": z.id,
                            "message": f"Node '{n.id}' overflows its parent zone '{z.id}'.",
                        }
                    )
            for zid, pill in self.zone_pills.items():
                if n.intersects(pill, margin=0.0):
                    errors.append(
                        {
                            "code": "NODE_HITS_ZONE_PILL",
                            "element": n.id,
                            "zone": zid,
                            "message": f"Node '{n.id}' collides with header pill of zone '{zid}'.",
                        }
                    )

        # 4. Text overflow estimation
        for n in node_list:
            max_title_chars = max(8, int(n.w * 11.2))
            if len(n.title) > max_title_chars:
                warnings.append(
                    {
                        "code": "TITLE_OVERFLOW_RISK",
                        "element": n.id,
                        "message": f"Node '{n.id}' title ({len(n.title)} chars) may overflow width {n.w:.2f} in (budget ~{max_title_chars}).",
                    }
                )
            if n.subtitle:
                lines = n.subtitle.splitlines()
                needed_h = 0.34 + len(lines) * 0.19
                if needed_h > n.h:
                    warnings.append(
                        {
                            "code": "SUBTITLE_HEIGHT_RISK",
                            "element": n.id,
                            "message": f"Node '{n.id}' has {len(lines)} subtitle lines needing ~{needed_h:.2f} in height (box h={n.h:.2f}).",
                        }
                    )

        # 5. Edge routing vs zone pills & unrelated nodes
        for idx, edge in enumerate(self.edges):
            src, dst = edge["src"], edge["dst"]
            if src not in self.nodes or dst not in self.nodes:
                errors.append(
                    {
                        "code": "DANGLING_EDGE",
                        "edge_index": idx,
                        "message": f"Edge {src} -> {dst} references an unknown node ID.",
                    }
                )
                continue
            pts = edge.get("points") or [self.nodes[src].center, self.nodes[dst].center]
            for s_idx in range(len(pts) - 1):
                p1, p2 = pts[s_idx], pts[s_idx + 1]
                for zid, pill in self.zone_pills.items():
                    if _segment_intersects_rect(p1, p2, pill):
                        errors.append(
                            {
                                "code": "ARROW_HITS_ZONE_PILL",
                                "edge": f"{src}->{dst}",
                                "zone": zid,
                                "message": f"Edge '{src} -> {dst}' passes through zone '{zid}' header pill.",
                            }
                        )
                for nid, nrect in self.nodes.items():
                    if nid in (src, dst):
                        continue
                    if _segment_intersects_rect(p1, p2, nrect, shrink=0.05):
                        warnings.append(
                            {
                                "code": "ARROW_CROSSES_NODE",
                                "edge": f"{src}->{dst}",
                                "crossed_node": nid,
                                "message": f"Edge '{src} -> {dst}' crosses unrelated node '{nid}'.",
                            }
                        )

        return ValidationReport(
            ok=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            stats={
                "canvas": [self.canvas_w, self.canvas_h],
                "zones": len(self.zones),
                "nodes": len(self.nodes),
                "edges": len(self.edges),
            },
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a declarative diagram JSON specification.")
    parser.add_argument("spec_path", help="Path to diagram_spec.json")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors")
    args = parser.parse_args()

    with open(args.spec_path, "r", encoding="utf-8") as fh:
        spec = json.load(fh)

    report = LayoutValidator.from_spec(spec).validate()
    print(json.dumps(report.to_dict(), indent=2))
    if not report.ok or (args.strict and report.warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
