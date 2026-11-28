"""
Style 4 Reference — Dense "System Design Blueprint" Poster (Ultimate Guide Style)

Editorial serif title, 3-color callout legend (Metrics / Options / Security),
#F4F6F8 macro sections, 3D DB/Cache cylinders, #Hashtag-tagged blocks, segmented
message queue bars, and inline metadata schema tables.
"""

import os
import sys
from matplotlib.patches import Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import (  # noqa: E402
    draw_arrow,
    draw_blueprint_block,
    draw_blueprint_callout,
    draw_blueprint_header,
    draw_blueprint_section,
    draw_cylinder,
    draw_mini_table,
    draw_queue_bar,
    new_canvas,
    save_canvas,
)

OUT_DIR = os.path.join(os.path.dirname(__file__), "previews")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "04_blueprint_poster.png")


def build():
    fig, ax = new_canvas(20.0, 14.2, bg="#FFFFFF")

    # Outer subtle poster frame
    ax.add_patch(Rectangle((0.25, 0.25), 19.50, 13.70, facecolor="none", edgecolor="#CBD5E1", linewidth=1.5, zorder=0))

    # Top-Right Editorial Poster Title + 3-Color Legend
    draw_blueprint_header(ax, 15.65, 13.05, "System Design Blueprint:\nThe Ultimate Guide")

    # ================================================================
    # 1. DNS SECTION (Top-Left) + App/User
    # ================================================================
    draw_blueprint_section(ax, 0.55, 11.15, 6.65, 2.50, "DNS")
    draw_blueprint_block(ax, 0.80, 12.60, 2.25, 0.62, "(3) Authoritative NS", "#ANS", role="storage")
    draw_blueprint_block(ax, 0.80, 11.88, 2.25, 0.56, "(2) TLD Nameserver", ".com / .ai", role="backend")
    draw_blueprint_block(ax, 0.80, 11.25, 2.25, 0.52, "(1) Root Nameserver", "#RN", role="storage")
    draw_blueprint_block(ax, 3.55, 11.85, 2.15, 0.90, "DNS Resolver :53", "#GeoDNS #LocalCache", role="storage")
    draw_blueprint_block(ax, 6.05, 12.05, 0.95, 0.50, "ISP", "", role="edge")

    draw_arrow(ax, (3.50, 12.40), (3.08, 12.85), color="#D97706")
    draw_arrow(ax, (3.50, 12.15), (3.08, 12.15), color="#64748B")
    draw_arrow(ax, (3.50, 11.95), (3.08, 11.55), color="#D97706")
    draw_arrow(ax, (5.72, 12.30), (6.02, 12.30), color="#475569")

    # App / User Center Top
    draw_blueprint_block(ax, 7.85, 12.05, 1.75, 0.65, "App / User", "#HTTPS #SSE", role="edge")
    draw_arrow(ax, (7.04, 12.30), (7.81, 12.30), color="#334155", both=True)
    draw_blueprint_callout(
        ax, 9.85, 11.92, 2.55, 0.82,
        ["Response Time (p50/p99)", "Failed Status Codes (4xx/5xx)", "Idempotency & Request ID"],
        kind="metrics",
    )

    # ================================================================
    # 2. LOAD BALANCING & EDGE (Upper-Middle)
    # ================================================================
    draw_blueprint_section(ax, 2.85, 8.20, 14.80, 2.55, "LOAD BALANCING & EDGE")
    draw_blueprint_callout(
        ax, 3.10, 8.38, 2.55, 1.85,
        ["Input Validation", "OAuth 2.0 / JWT Auth", "Rate Limiting / Throttling", "TLS Termination", "Request Deduplication"],
        kind="security",
    )
    draw_blueprint_block(ax, 5.95, 9.68, 2.05, 0.72, "API Gateway", "#Auth #Routing", role="edge")
    draw_blueprint_callout(
        ax, 5.95, 8.40, 2.05, 1.08,
        ["Access Logs", "Active Connections", "Request Rate"],
        kind="metrics",
    )

    draw_blueprint_block(ax, 8.35, 9.68, 2.25, 0.72, "Load Balancer", "#MultiPrimary", role="edge")
    draw_blueprint_callout(
        ax, 8.35, 8.40, 2.25, 1.08,
        ["Round Robin / Weighted", "Least Connections", "Consistent Hash"],
        kind="options",
    )

    draw_blueprint_block(ax, 10.95, 9.68, 2.45, 0.72, "Frontend / SSE Tier", "#InMemoryConnections", role="edge")
    draw_blueprint_callout(
        ax, 10.95, 8.40, 2.45, 1.08,
        ["WebSocket / SSE", "HTTP/2 Multiplexing", "Webhook / Long Poll"],
        kind="options",
    )

    draw_blueprint_block(ax, 13.75, 9.68, 2.20, 0.72, "CDN / Edge", "#Global #Static", role="edge")
    draw_blueprint_callout(
        ax, 16.10, 9.45, 1.35, 0.98,
        ["Cache Miss", "Edge TTL", "Push / Pull"],
        kind="metrics",
    )

    # Request fan-out from App/User to Edge
    draw_arrow(ax, (8.72, 12.01), (6.95, 10.44), color="#D97706")
    draw_arrow(ax, (8.72, 12.01), (9.48, 10.44), color="#D97706")
    draw_arrow(ax, (8.72, 12.01), (12.15, 10.44), color="#D97706")
    draw_arrow(ax, (8.72, 12.01), (14.85, 10.44), color="#D97706")

    # ================================================================
    # 3. SERVICES TO SCALE SYSTEM (Middle-Left) + CORE BACKEND
    # ================================================================
    draw_blueprint_section(ax, 2.85, 5.15, 4.75, 2.75, "SERVICES TO SCALE SYSTEM")
    draw_blueprint_callout(
        ax, 3.08, 6.55, 2.05, 0.96,
        ["UUID / ULID", "Twitter Snowflake", " Sonyflake"],
        kind="options",
    )
    draw_blueprint_block(ax, 5.32, 6.62, 2.05, 0.82, "Distributed ID\nGenerator", "#Snowflake", role="worker")

    draw_blueprint_callout(
        ax, 3.08, 5.35, 2.05, 0.96,
        ["Redlock (Redis)", "etcd / Raft Lease", "ZooKeeper"],
        kind="options",
    )
    draw_blueprint_block(ax, 5.32, 5.42, 2.05, 0.82, "Distributed\nResource Lock", "#FencingToken", role="worker")

    # Core Backend Cluster (Center)
    draw_blueprint_block(ax, 8.35, 5.85, 2.55, 1.15, "Backend Servers", "#ClusterOfServers #MicroService", role="backend")
    draw_blueprint_callout(
        ax, 8.35, 7.12, 2.55, 0.82,
        ["CPU / Memory / Disk I/O", "Horizontal Pod Autoscale"],
        kind="metrics",
    )
    draw_blueprint_callout(
        ax, 8.35, 4.78, 2.55, 0.92,
        ["Leader + Followers", "Gossip / Leaderless", "Optimistic vs Pessimistic"],
        kind="options",
    )

    draw_arrow(ax, (9.48, 8.36), (9.48, 7.98), color="#475569")
    draw_arrow(ax, (8.30, 6.75), (7.42, 7.02), color="#64748B")
    draw_arrow(ax, (8.30, 6.15), (7.42, 5.82), color="#64748B")

    # ================================================================
    # 4. ASYNC INGESTION / MEDIA PIPELINE (Middle-Right)
    # ================================================================
    draw_blueprint_section(ax, 11.45, 4.75, 8.00, 3.15, "ASYNC INGESTION & OBJECT PIPELINE", title_right=True)
    draw_blueprint_block(ax, 11.75, 6.62, 2.15, 0.78, "Object Storage", "#GCS #S3 #RawChunks", role="storage")
    draw_queue_bar(ax, 14.30, 6.72, 3.05, 0.42, ["Obj[0]", "Obj[1]", "Obj[2]", "Obj[3]", "..."], label="Ingestion Queue")
    draw_blueprint_block(ax, 12.15, 5.15, 2.45, 0.78, "Processing Workers", "#Embed #Chunk #OCR", role="worker")
    draw_blueprint_block(ax, 16.35, 5.05, 2.85, 0.95, "Indexed Artifacts", "#FAISS #BM25 #Compressed", role="storage")
    draw_blueprint_callout(
        ax, 17.55, 6.32, 1.70, 0.92,
        ["Queue Depth", "Dead-Letter Rate", "Worker Utilization"],
        kind="metrics",
    )

    draw_arrow(ax, (10.94, 6.55), (11.71, 7.01), color="#475569", label="Signed URL", label_offset=(0.0, 0.22))
    draw_arrow(ax, (13.94, 7.01), (14.26, 6.93), color="#6366F1")
    draw_arrow(ax, (15.40, 6.32), (13.60, 5.96), color="#7E22CE")
    draw_arrow(ax, (14.64, 5.54), (16.31, 5.54), color="#64748B", label="Write Index", label_offset=(0.0, 0.20))

    # ================================================================
    # 5. CACHE SECTION (Bottom-Left)
    # ================================================================
    draw_blueprint_section(ax, 0.55, 0.65, 5.65, 4.15, "CACHE")
    draw_cylinder(ax, 4.95, 3.85, 1.65, 1.05, "In-Memory\nCache #Fast", color="#D97706")
    draw_cylinder(ax, 4.95, 1.85, 1.75, 1.15, "Distributed Cache\n#Redis #LRU", color="#047857")
    draw_blueprint_callout(
        ax, 0.80, 3.35, 2.95, 1.05,
        ["Cache Hit / Miss Ratio", "Write-Through vs Write-Back", "Single-Flight Stampede Lock"],
        kind="metrics",
    )
    draw_blueprint_callout(
        ax, 0.80, 1.35, 2.95, 1.65,
        ["LRU (Least Recently Used)", "LFU (Least Frequently Used)", "Jittered TTL Expiration", "Consistent Hash Ring"],
        kind="options",
    )
    draw_arrow(ax, (8.32, 6.05), (4.95, 4.42), color="#475569")
    draw_arrow(ax, (4.95, 3.28), (4.95, 2.48), color="#047857", both=True, label="Sync", label_offset=(0.45, 0.0))

    # ================================================================
    # 6. DATABASE SECTION + MINI SCHEMA TABLE (Bottom-Center)
    # ================================================================
    draw_blueprint_section(ax, 6.55, 0.65, 5.85, 3.85, "DATABASE", title_right=True)
    draw_cylinder(ax, 7.75, 2.92, 1.75, 1.02, "Primary DB\n#ACID #WAL", color="#D97706")
    draw_cylinder(ax, 10.15, 2.85, 1.55, 0.92, "Cold Archive\n#Parquet", color="#B45309")
    draw_cylinder(ax, 7.65, 1.32, 1.55, 0.90, "Shards\n#HashKey", color="#C2410C")
    draw_cylinder(ax, 9.85, 1.32, 1.55, 0.90, "Read Replicas\n#CrossAZ", color="#EA580C")

    draw_blueprint_callout(
        ax, 10.78, 0.88, 1.45, 1.48,
        ["RBAC & TLS", "Encryption", "Audit Log", "Quorum R/W"],
        kind="security",
    )
    draw_mini_table(
        ax,
        6.75,
        3.62,
        3.85,
        headers=["ChunkID", "DocHash", "PageSpan"],
        rows=[["chk_001", "8f3c...9a", "pp. 1-7"]],
        title="INDEX METADATA SCHEMA",
    )

    draw_arrow(ax, (9.10, 4.75), (7.95, 3.62), color="#475569")
    draw_arrow(ax, (8.68, 3.05), (9.32, 3.00), color="#64748B")
    draw_arrow(ax, (7.70, 2.48), (7.68, 1.85), color="#64748B")
    draw_arrow(ax, (8.46, 1.35), (9.04, 1.35), color="#64748B")

    # ================================================================
    # 7. COMMON FAN-OUT SERVICES (Bottom-Right)
    # ================================================================
    draw_blueprint_section(ax, 12.75, 0.65, 6.70, 3.85, "COMMON FAN-OUT SERVICES")
    draw_queue_bar(ax, 13.15, 3.72, 3.00, 0.38, ["Evt[0]", "Evt[1]", "Evt[2]", "..."], label="Pub/Sub Event Bus")

    draw_blueprint_block(ax, 13.05, 2.15, 1.75, 0.72, "Notification\nService", "#Push #Email", role="worker")
    draw_blueprint_block(ax, 15.05, 2.15, 1.75, 0.72, "Eval & Drift\nTracker", "#MLflow", role="worker")
    draw_blueprint_block(ax, 17.15, 3.35, 2.05, 0.65, "Search Service", "#HybridIndex", role="worker")
    draw_blueprint_block(ax, 17.15, 2.45, 2.05, 0.65, "Analytics Sink", "#BigQuery", role="worker")
    draw_blueprint_block(ax, 17.15, 1.55, 2.05, 0.65, "Billing Ledger", "#IdempotentKey", role="worker")
    draw_blueprint_callout(
        ax, 13.05, 0.92, 3.75, 0.98,
        ["Dead-letter retries with idempotency keys", "Rate limit downstream 3rd-party webhooks"],
        kind="security",
    )

    draw_arrow(ax, (10.94, 5.95), (13.10, 3.92), color="#64748B", dashed=True, label="Fan Out", label_offset=(-0.35, -0.15))
    draw_arrow(ax, (14.20, 3.35), (13.92, 2.91), color="#7E22CE")
    draw_arrow(ax, (15.00, 3.35), (15.85, 2.91), color="#7E22CE")
    draw_arrow(ax, (16.19, 3.91), (17.11, 3.68), color="#7E22CE")
    draw_arrow(ax, (16.19, 3.85), (17.11, 2.78), color="#7E22CE")
    draw_arrow(ax, (16.19, 3.78), (17.11, 1.88), color="#7E22CE")

    save_canvas(fig, OUT_PATH, bg="#FFFFFF")
    print(f"[Style 4] Saved -> {OUT_PATH}")


if __name__ == "__main__":
    build()
