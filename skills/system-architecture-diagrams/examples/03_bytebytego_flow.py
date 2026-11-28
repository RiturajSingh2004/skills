"""
Style 3 Reference — ByteByteGo Illustrated Icon Flow

Uses real vector brand marks (Prometheus flame, Grafana spiral gear, Redis 3D
stacked layers, Logstash / Elasticsearch / Kibana official tri-color marks) and
duotone charcoal-outlined ByteByteGo illustrations—never empty colored circles.
"""

import os
import sys
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import (  # noqa: E402
    draw_bbg_arrow,
    draw_bbg_cylinder,
    draw_bbg_group,
    draw_bbg_node,
    draw_bbg_step_label,
    draw_brand_logo,
    new_canvas,
    save_canvas,
)

OUT_DIR = os.path.join(os.path.dirname(__file__), "previews")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "03_bytebytego_flow.png")


def build():
    fig, ax = new_canvas(12.2, 11.4, bg="#FFFFFF")

    # Top Client Icons (Web Browser, Server Stack, Mobile Device)
    draw_bbg_node(ax, 2.45, 10.15, 0.82, 0.62, fill="#FEF08A", icon="browser", label_below="Web App")
    # Stacked 2-tier server client
    draw_bbg_node(ax, 4.45, 10.10, 0.72, 0.72, fill="#FDE047", icon="browser", label_below="Desktop")
    ax.plot([4.45, 5.17], [10.38, 10.38], color="#1E293B", linewidth=1.5, zorder=4)
    draw_bbg_node(ax, 6.35, 10.08, 0.62, 0.76, fill="#FDE047", icon="mobile", label_below="Mobile")

    # ① API Gateway (Center Top)
    draw_bbg_node(ax, 3.90, 7.80, 1.85, 1.50, fill="#F3E8FF", icon="code")
    draw_bbg_step_label(ax, 6.05, 9.05, 1, "API Gateway", badge_fill="#EDE9FE")

    draw_bbg_arrow(ax, (3.25, 9.95), (4.30, 9.35), rad=-0.22)
    draw_bbg_arrow(ax, (4.81, 9.85), (4.81, 9.35))
    draw_bbg_arrow(ax, (6.35, 9.95), (5.35, 9.35), rad=0.22)

    # ② Service Registry (3D Isometric Lime Cubes)
    draw_brand_logo(ax, 2.15, 8.55, "iso_cubes", scale=1.05)
    draw_bbg_step_label(ax, 1.35, 7.90, 2, "Service Registry", badge_fill="#ECFCCB")
    draw_bbg_arrow(ax, (3.85, 8.55), (2.72, 8.55))

    # Admin Access Avatar + ④ Authorization Server with Keycard Badge
    draw_brand_logo(ax, 10.55, 8.65, "user_avatar", scale=1.05)
    ax.text(10.55, 8.05, "Admin Access", ha="center", va="top", fontsize=9.2, color="#1E293B")

    draw_bbg_node(ax, 9.20, 5.75, 2.65, 1.25, fill="#FFEDD5")
    ax.text(10.35, 6.45, "Authorization\nServer", ha="center", va="center", fontsize=9.8, color="#1E293B")
    draw_bbg_step_label(ax, 9.52, 6.72, 4, "", badge_fill="#FED7AA")
    draw_brand_logo(ax, 11.42, 6.02, "auth_badge", scale=0.95)
    draw_bbg_arrow(ax, (10.55, 7.75), (10.55, 7.05))

    # ③ Service Layer (Dotted Group + Microchip Service Pills)
    draw_bbg_group(ax, 1.20, 5.65, 7.25, 1.50, fill="#FFFFFF", dotted=True)
    draw_bbg_step_label(ax, 6.55, 7.42, 3, "Service Layer", badge_fill="#DBEAFE")

    draw_bbg_node(ax, 1.50, 6.02, 2.05, 0.74, title="Service A", fill="#DBEAFE", icon="chip")
    draw_bbg_node(ax, 3.80, 6.02, 2.05, 0.74, title="Service B", fill="#DBEAFE", icon="chip")
    draw_bbg_node(ax, 6.10, 6.02, 2.05, 0.74, title="Service C", fill="#DBEAFE", icon="chip")

    draw_bbg_arrow(ax, (4.20, 7.76), (3.10, 6.82), rad=0.18)
    draw_bbg_arrow(ax, (4.82, 7.76), (4.82, 6.82))
    draw_bbg_arrow(ax, (5.45, 7.76), (6.55, 6.82), rad=-0.18)
    draw_bbg_arrow(ax, (9.16, 6.38), (8.50, 6.38))

    # Distributed Messaging + Branching Tree Icon + Queue Management Grid
    draw_bbg_group(ax, 1.75, 3.65, 2.55, 1.05, fill="#F7FEE7", dotted=True)
    ax.text(2.58, 4.18, "Distributed\nMessaging", ha="center", va="center", fontsize=9.2, color="#1E293B")
    draw_brand_logo(ax, 3.75, 4.18, "branch_tree", scale=1.0)

    draw_bbg_arrow(ax, (2.15, 5.98), (2.15, 4.74), dashed=True, highlight=False, envelope=True)
    draw_bbg_arrow(ax, (4.25, 5.98), (3.05, 4.74), rad=0.14, dashed=True, highlight=False, envelope=True)
    draw_bbg_arrow(ax, (6.45, 5.98), (3.85, 4.74), rad=0.16, dashed=True, highlight=False, envelope=True)

    draw_brand_logo(ax, 3.03, 2.75, "queue_plus", scale=1.25)
    ax.text(3.03, 2.30, "Queue\nManagement Interface", ha="center", va="top", fontsize=8.6, color="#1E293B")
    draw_bbg_arrow(ax, (3.03, 3.05), (3.03, 3.60))

    # Internal Load Balancer + ⑥ Real Redis Logo + ⑤ Database Layer
    draw_bbg_node(ax, 5.25, 3.72, 0.72, 0.94, fill="#FFFFFF", icon="lb", label_below="Load\nBalancer")
    draw_bbg_arrow(ax, (3.15, 5.98), (5.35, 4.70), rad=-0.12)
    draw_bbg_arrow(ax, (4.95, 5.98), (5.58, 4.70))
    draw_bbg_arrow(ax, (6.80, 5.98), (5.85, 4.70))

    # ⑥ Distributed Cache (Official Redis 3D Red Stack)
    draw_brand_logo(ax, 7.52, 4.35, "redis", scale=1.05)
    draw_bbg_step_label(ax, 7.62, 3.62, 6, "Distributed\nCache", badge_fill="#FFE4E6")
    draw_bbg_arrow(ax, (6.02, 4.25), (7.05, 4.25))

    # ⑤ Database Layer (3 Replicated Cylinders)
    draw_bbg_group(ax, 5.00, 0.68, 3.60, 2.05, fill="#FFFBEB", dotted=True)
    ax.text(5.25, 2.42, "Database Layer", ha="left", va="center", fontsize=9.6, color="#1E293B")
    draw_bbg_step_label(ax, 8.28, 2.42, 5, "", badge_fill="#FCE7F3")
    draw_bbg_cylinder(ax, 6.80, 1.92)
    draw_bbg_cylinder(ax, 5.75, 1.15)
    draw_bbg_cylinder(ax, 7.85, 1.15)
    ax.plot([6.52, 6.02], [1.72, 1.32], color="#1E293B", linewidth=1.6, zorder=2)
    ax.plot([7.08, 7.58], [1.72, 1.32], color="#1E293B", linewidth=1.6, zorder=2)
    ax.plot([6.08, 7.52], [1.10, 1.10], color="#1E293B", linewidth=1.6, zorder=2)
    ax.text(6.80, 1.34, "Replication", ha="center", va="center", fontsize=8.2, color="#334155")
    draw_bbg_arrow(ax, (6.02, 3.92), (6.80, 2.78), rad=-0.22)

    # ⑧ Observability Stack (Real Prometheus Flame + Real Grafana Gear + Pie Chart)
    # Small 'Metrics' monitor icon beside the arrow
    ax.add_patch(FancyBboxPatch((0.35, 5.12), 0.28, 0.20, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="#D9F99D", edgecolor="#1E293B", linewidth=1.3, zorder=5))
    ax.text(0.49, 4.96, "Metrics", ha="center", va="top", fontsize=7.6, color="#1E293B")

    draw_brand_logo(ax, 0.92, 3.60, "prometheus", scale=1.0)
    ax.text(0.92, 3.18, "Prometheus", ha="center", va="top", fontsize=8.6, color="#1E293B")
    draw_bbg_step_label(ax, 1.44, 2.75, 8, "", badge_fill="#FCE7F3")

    draw_brand_logo(ax, 0.92, 2.15, "grafana", scale=1.0)
    ax.text(0.92, 1.74, "Grafana", ha="center", va="top", fontsize=8.6, color="#1E293B")

    draw_brand_logo(ax, 0.92, 0.72, "pie_chart", scale=1.0)
    ax.text(1.30, 0.72, "Metrics\nVisualization", ha="left", va="center", fontsize=8.6, color="#1E293B")

    draw_bbg_arrow(ax, (1.35, 5.62), (0.92, 3.96), rad=0.12)
    draw_bbg_arrow(ax, (0.92, 2.94), (0.92, 2.50))
    draw_bbg_arrow(ax, (0.92, 1.06), (0.92, 1.48))

    # ⑨ Logging Stack (Official Elastic Logstash, Elasticsearch, Kibana Marks!)
    ax.add_patch(FancyBboxPatch((8.12, 5.18), 0.20, 0.24, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="#E2E8F0", edgecolor="#1E293B", linewidth=1.3, zorder=5))
    ax.text(8.56, 5.30, "logs", ha="center", va="center", fontsize=8.2, color="#1E293B")

    draw_bbg_group(ax, 9.25, 1.55, 2.55, 3.85, fill="#FAF5FF", dotted=True)
    draw_bbg_step_label(ax, 9.58, 5.08, 9, "", badge_fill="#EDE9FE")

    draw_brand_logo(ax, 10.52, 4.72, "logstash", scale=1.0)
    ax.text(10.52, 4.30, "Logstash", ha="center", va="top", fontsize=8.8, color="#1E293B")

    draw_brand_logo(ax, 10.52, 3.55, "elasticsearch", scale=1.0)
    ax.text(10.52, 3.16, "Elasticsearch", ha="center", va="top", fontsize=8.8, color="#1E293B")

    draw_brand_logo(ax, 10.52, 2.38, "kibana", scale=0.95)
    ax.text(10.52, 1.96, "Kibana", ha="center", va="top", fontsize=8.8, color="#1E293B")

    draw_bbg_arrow(ax, (10.52, 4.06), (10.52, 3.86))
    draw_bbg_arrow(ax, (10.52, 2.90), (10.52, 2.70))
    draw_bbg_arrow(ax, (8.30, 5.72), (9.22, 5.05))
    draw_bbg_arrow(ax, (10.52, 5.70), (10.52, 5.05))

    # Bottom Clipboard Log Visualization Icon
    draw_brand_logo(ax, 10.52, 0.80, "clipboard_log", scale=1.0)
    ax.text(10.52, 0.35, "Logs Visualization", ha="center", va="top", fontsize=8.6, color="#1E293B")
    draw_bbg_arrow(ax, (10.52, 1.15), (10.52, 1.72))

    save_canvas(fig, OUT_PATH, bg="#FFFFFF")
    print(f"[Style 3] Saved -> {OUT_PATH}")


if __name__ == "__main__":
    build()
