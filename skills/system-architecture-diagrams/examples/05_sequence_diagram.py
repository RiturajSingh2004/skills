"""
Example 05: Sequence Diagram (OAuth2 + Cache-Aside API Request Lifecycle)
Generates: examples/previews/05_sequence_diagram.png
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import (
    draw_activation_bar,
    draw_lifeline,
    draw_seq_frame,
    draw_seq_message,
    new_canvas,
    save_canvas,
)


def generate(out_png: str) -> None:
    fig, ax = new_canvas(16.5, 9.8, bg="#FAFBFD")

    # Header
    ax.text(8.25, 9.35, "API Request Lifecycle — Cache-Aside & Token Validation", ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(8.25, 8.95, "Style 5: Sequence Diagram with activation bars, alt frame, and numbered steps", ha="center", va="center", fontsize=9.2, color="#475569")

    # Lifelines
    xs = [1.8, 5.0, 8.2, 11.4, 14.6]
    y_top, y_bot = 8.45, 0.55
    draw_lifeline(ax, xs[0], y_top, y_bot, "Web Client", "SPA / Mobile", "slate")
    draw_lifeline(ax, xs[1], y_top, y_bot, "API Gateway", "Auth + Rate Limit", "blue")
    draw_lifeline(ax, xs[2], y_top, y_bot, "Order Service", "FastAPI Worker", "purple")
    draw_lifeline(ax, xs[3], y_top, y_bot, "Redis Cache", "TTL 300s", "amber")
    draw_lifeline(ax, xs[4], y_top, y_bot, "PostgreSQL", "Primary DB", "teal")

    # Activation bars
    draw_activation_bar(ax, xs[1], 7.15, 1.35, "blue")
    draw_activation_bar(ax, xs[2], 6.45, 1.80, "purple")
    draw_activation_bar(ax, xs[3], 5.85, 2.35, "amber")
    draw_activation_bar(ax, xs[4], 4.35, 3.25, "teal")

    # Alt frame for Cache Miss branch
    draw_seq_frame(ax, 7.1, 2.15, 8.6, 2.85, kind="alt", condition="Cache Miss (key expired or absent)")

    # Sequence messages
    draw_seq_message(ax, xs[0], xs[1], 7.10, "GET /v1/orders/42 (Bearer JWT)", step=1, color="#1E3A8A")
    draw_seq_message(ax, xs[1], xs[1], 6.80, "Verify JWKS + Quota", step=2, color="#2563EB")
    draw_seq_message(ax, xs[1], xs[2], 6.25, "Forward Authorized Request", step=3, color="#4C1D95")
    draw_seq_message(ax, xs[2], xs[3], 5.65, "GET order:42", step=4, color="#B45309")
    draw_seq_message(ax, xs[3], xs[2], 5.15, "nil (cache miss)", step=5, is_return=True, color="#B45309")

    # Inside alt frame
    draw_seq_message(ax, xs[2], xs[4], 4.20, "SELECT * FROM orders WHERE id=42", step=6, color="#0F766E")
    draw_seq_message(ax, xs[4], xs[2], 3.45, "OrderRow JSON", step=7, is_return=True, color="#0F766E")
    draw_seq_message(ax, xs[2], xs[3], 2.60, "SETEX order:42 300 payload", step=8, is_async=True, color="#B45309")

    # Return to client
    draw_seq_message(ax, xs[2], xs[1], 1.85, "200 OK (OrderPayload)", step=9, is_return=True, color="#4C1D95")
    draw_seq_message(ax, xs[1], xs[0], 1.35, "200 OK + X-Cache: MISS", step=10, is_return=True, color="#1E3A8A")

    save_canvas(fig, out_png, bg="#FAFBFD")


if __name__ == "__main__":
    out = os.path.join(ROOT, "examples", "previews", "05_sequence_diagram.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    generate(out)
    print(f"Saved: {out}")
