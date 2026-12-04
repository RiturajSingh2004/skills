"""
Example 07: Entity-Relationship Diagram (SaaS Billing & Workspace Schema)
Generates: examples/previews/07_erd_schema.png
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import draw_erd_relation, draw_erd_table, new_canvas, save_canvas


def generate(out_png: str) -> None:
    fig, ax = new_canvas(16.5, 9.4, bg="#FAFBFD")

    ax.text(8.25, 8.95, "Multi-Tenant SaaS Billing — Entity-Relationship Diagram", ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(8.25, 8.55, "Style 7: ERD Schema with PK/FK/UK badges and orthogonal cardinality connectors", ha="center", va="center", fontsize=9.2, color="#475569")

    # Left column: organizations & users
    org = draw_erd_table(
        ax, 0.7, 5.55, 3.6, "organizations",
        [
            ("PK", "id", "UUID"),
            ("UK", "slug", "VARCHAR(64)"),
            ("", "name", "TEXT"),
            ("", "plan_tier", "ENUM"),
            ("", "created_at", "TIMESTAMPTZ"),
        ],
        header_color="#1E3A8A",
    )

    users = draw_erd_table(
        ax, 0.7, 1.35, 3.6, "users",
        [
            ("PK", "id", "UUID"),
            ("FK", "org_id", "UUID"),
            ("UK", "email", "VARCHAR(255)"),
            ("", "role", "VARCHAR(32)"),
            ("", "mfa_enabled", "BOOLEAN"),
        ],
        header_color="#0F766E",
    )

    # Middle column: subscriptions & api_keys
    subs = draw_erd_table(
        ax, 6.45, 5.25, 3.7, "subscriptions",
        [
            ("PK", "id", "UUID"),
            ("FK", "org_id", "UUID"),
            ("", "stripe_sub_id", "VARCHAR(64)"),
            ("", "status", "ENUM"),
            ("", "seat_limit", "INT"),
            ("", "renews_at", "TIMESTAMPTZ"),
        ],
        header_color="#6B21A8",
    )

    api_keys = draw_erd_table(
        ax, 6.45, 1.55, 3.7, "api_keys",
        [
            ("PK", "id", "UUID"),
            ("FK", "user_id", "UUID"),
            ("UK", "key_hash", "CHAR(64)"),
            ("", "scopes", "TEXT[]"),
            ("", "last_used_at", "TIMESTAMPTZ"),
        ],
        header_color="#334155",
    )

    # Right column: invoices & usage_events
    invoices = draw_erd_table(
        ax, 12.15, 5.45, 3.65, "invoices",
        [
            ("PK", "id", "UUID"),
            ("FK", "subscription_id", "UUID"),
            ("", "amount_cents", "BIGINT"),
            ("", "currency", "CHAR(3)"),
            ("", "paid_at", "TIMESTAMPTZ"),
        ],
        header_color="#B45309",
    )

    usage = draw_erd_table(
        ax, 12.15, 1.55, 3.65, "usage_events",
        [
            ("PK", "id", "BIGSERIAL"),
            ("FK", "org_id", "UUID"),
            ("FK", "api_key_id", "UUID"),
            ("", "tokens_used", "INT"),
            ("", "recorded_at", "TIMESTAMPTZ"),
        ],
        header_color="#047857",
    )

    # Relationships
    draw_erd_relation(ax, org["id"]["right"], subs["org_id"]["left"], "1:N", "owns", color="#6B21A8", mid_x=5.35)
    draw_erd_relation(ax, subs["id"]["right"], invoices["subscription_id"]["left"], "1:N", "bills", color="#B45309", mid_x=11.15)
    draw_erd_relation(ax, users["id"]["right"], api_keys["user_id"]["left"], "1:N", "issues", color="#334155", mid_x=5.35)
    draw_erd_relation(ax, api_keys["id"]["right"], usage["api_key_id"]["left"], "1:N", "emits", color="#047857", mid_x=11.15)

    # Org -> Users vertical relation on left gutter
    p_org = (org["id"]["left"][0], org["id"]["left"][1])
    p_usr = (users["org_id"]["left"][0], users["org_id"]["left"][1])
    draw_erd_relation(ax, p_org, p_usr, "1:N", "has", color="#0F766E", mid_x=0.32)

    save_canvas(fig, out_png, bg="#FAFBFD")


if __name__ == "__main__":
    out = os.path.join(ROOT, "examples", "previews", "07_erd_schema.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    generate(out)
    print(f"Saved: {out}")
