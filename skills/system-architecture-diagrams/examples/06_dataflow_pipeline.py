"""
Example 06: Data-Flow & Real-Time ML Feature Pipeline
Generates: examples/previews/06_dataflow_pipeline.png
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import (
    draw_arrow,
    draw_pipeline_stage,
    draw_stream_bus,
    draw_zone,
    new_canvas,
    save_canvas,
)


def generate(out_png: str) -> None:
    fig, ax = new_canvas(17.6, 9.6, bg="#FAFBFD")

    ax.text(8.8, 9.15, "Real-Time Streaming & ML Feature Data-Flow Pipeline", ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(8.8, 8.75, "Style 6: Data-Flow Pipeline with throughput/latency telemetry pills and event stream bus", ha="center", va="center", fontsize=9.2, color="#475569")

    # Zones
    draw_zone(ax, 0.45, 5.15, 3.3, 3.1, "1. DATA SOURCES", "slate")
    draw_zone(ax, 4.35, 5.15, 8.8, 3.1, "2. STREAM PROCESSING & FEATURE COMPUTE", "teal")
    draw_zone(ax, 13.75, 5.15, 3.4, 3.1, "3. ONLINE SERVING", "blue")
    draw_zone(ax, 0.45, 0.55, 16.7, 3.1, "4. LAKEHOUSE STORAGE, TRAINING & MONITORING", "purple", pill_x_offset=5.6)

    # Sources
    draw_pipeline_stage(ax, 0.75, 6.75, 2.7, 1.05, "Clickstream Events", "Web + Mobile SDK", "45k evt/s", "slate", step=1)
    draw_pipeline_stage(ax, 0.75, 5.40, 2.7, 1.05, "CDC Transactions", "Debezium -> Postgres", "8k tx/s", "slate", step=2)

    # Stream processing stages
    draw_pipeline_stage(ax, 4.70, 6.10, 2.45, 1.35, "Schema Validator", "Avro Registry\nDead-Letter Queue", "p99: 4ms", "teal", step=3)
    draw_pipeline_stage(ax, 7.60, 6.10, 2.45, 1.35, "Flink Aggregator", "5m / 1h Sliding\nWindow Features", "p99: 22ms", "teal", step=4)
    draw_pipeline_stage(ax, 10.45, 6.10, 2.40, 1.35, "Feature Router", "Dual-Write Sync\nOnline + Offline", "99.98% SLA", "amber", step=5)

    # Online serving
    draw_pipeline_stage(ax, 14.05, 6.75, 2.8, 1.05, "Redis Feature Store", "Low-Latency Vectors", "p99: 1.8ms", "blue", step=6)
    draw_pipeline_stage(ax, 14.05, 5.40, 2.8, 1.05, "Fraud Scoring API", "XGBoost + ONNX", "p99: 14ms", "green", step=7)

    # Central Kafka Event Bus between top and bottom zones
    draw_stream_bus(ax, 0.85, 16.75, 4.40, "Apache Kafka Event Bus  |  topics: raw.events, features.v2, predictions.audit", color="#6366F1")

    # Bottom Lakehouse / Training / Monitoring
    draw_pipeline_stage(ax, 0.85, 1.25, 3.4, 1.50, "Iceberg Lakehouse", "Partitioned Parquet\nTime-Travel Snapshots", "12 TB / mo", "purple", step=8)
    draw_pipeline_stage(ax, 5.10, 1.25, 3.4, 1.50, "Point-in-Time Join", "Leakage-Free Training\nDataset Builder", "Spark 3.5", "purple", step=9)
    draw_pipeline_stage(ax, 9.35, 1.25, 3.4, 1.50, "Model Trainer", "Hyperopt + MLflow\nModel Registry", "AUC 0.942", "amber", step=10)
    draw_pipeline_stage(ax, 13.60, 1.25, 3.2, 1.50, "Drift Monitor", "PSI + KS Tests\nPagerDuty Alerts", "5m checks", "green", step=11)

    # Arrows top flow
    draw_arrow(ax, (3.45, 7.25), (4.70, 6.95), color="#475569")
    draw_arrow(ax, (3.45, 5.90), (4.70, 6.55), color="#475569")
    draw_arrow(ax, (7.15, 6.78), (7.60, 6.78), color="#0D9488")
    draw_arrow(ax, (10.05, 6.78), (10.45, 6.78), color="#0D9488")
    draw_arrow(ax, (12.85, 7.05), (14.05, 7.25), color="#2563EB")
    draw_arrow(ax, (15.45, 6.60), (15.45, 6.45), color="#16A34A")

    # Bus connections (starting cleanly below telemetry pills)
    draw_arrow(ax, (11.65, 5.95), (11.65, 4.62), color="#6366F1")
    draw_arrow(ax, (2.55, 4.20), (2.55, 2.75), color="#6366F1")
    draw_arrow(ax, (15.45, 5.25), (15.45, 4.62), color="#16A34A", dashed=True)
    draw_arrow(ax, (15.45, 4.20), (15.45, 2.75), color="#16A34A", dashed=True)

    # Bottom training loop
    draw_arrow(ax, (4.25, 2.00), (5.10, 2.00), color="#7C3AED")
    draw_arrow(ax, (8.50, 2.00), (9.35, 2.00), color="#7C3AED")
    draw_arrow(ax, (12.75, 2.00), (13.60, 2.00), color="#D97706")

    save_canvas(fig, out_png, bg="#FAFBFD")


if __name__ == "__main__":
    out = os.path.join(ROOT, "examples", "previews", "06_dataflow_pipeline.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    generate(out)
    print(f"Saved: {out}")
