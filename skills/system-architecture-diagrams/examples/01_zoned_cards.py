"""
Style 1 Reference — Zoned Pastel Cards (CogInfera v2 Style)

Clean engineering documentation style with dashed zone containers, header pills,
soft pastel cards, numbered step badges, and orthogonal routing buses.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import draw_arrow, draw_card, draw_zone, new_canvas, save_canvas  # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(__file__), "previews")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "01_zoned_cards.png")


def build():
    fig, ax = new_canvas(17.5, 9.8, bg="#FAFBFD")

    # Header
    ax.text(0.55, 9.38, "Style 1 — Zoned Pastel Architecture Cards", fontsize=18, fontweight="bold", color="#0F172A")
    ax.text(
        0.55,
        9.00,
        "Clean Engineering Docs Aesthetic  •  Numbered Flow Badges  •  Orthogonal Multi-Provider Bus",
        fontsize=10.0,
        color="#475569",
    )
    ax.plot([0.55, 16.95], [8.75, 8.75], color="#CBD5E1", linewidth=1.1)

    # Zone 1: Clients & Gateway
    draw_zone(ax, 0.55, 3.25, 3.35, 5.20, "1. CLIENTS & SERVING", "blue")
    draw_card(ax, 0.80, 7.18, 2.85, 0.85, "Web & CLI Clients", "HTTP REST  •  SSE Stream", "slate")
    draw_card(
        ax, 0.80, 4.75, 2.85, 1.85,
        "FastAPI Gateway",
        "POST /ingest  •  POST /query\nGET /health  •  GET /ready\nGET /metrics (Prometheus)",
        "blue",
        step=1,
    )
    draw_card(ax, 0.80, 3.50, 2.85, 0.80, "Stream Adapter", "Lazy init • Keepalive pings", "blue")
    draw_arrow(ax, (2.22, 7.18), (2.22, 6.64), color="#2563EB", label="HTTPS", label_offset=(0.55, 0.0))
    draw_arrow(ax, (2.22, 4.75), (2.22, 4.34), color="#2563EB")

    # Zone 2: Indexing
    draw_zone(ax, 4.25, 6.55, 8.80, 1.90, "2. INGESTION & HYBRID INDEX", "teal")
    draw_card(ax, 4.50, 6.82, 2.40, 1.12, "Chunker & Parser", "512 tok • 64 overlap", "teal", step=2)
    draw_card(ax, 7.30, 6.82, 2.40, 1.12, "Dense Embedder", "bge-small-en (384d)", "teal")
    draw_card(ax, 10.10, 7.45, 2.70, 0.65, "FAISS Index", "Cosine top-k", "teal", title_size=8.6, sub_size=7.2)
    draw_card(ax, 10.10, 6.70, 2.70, 0.65, "BM25 Index", "Lexical Okapi", "teal", title_size=8.6, sub_size=7.2)
    draw_arrow(ax, (3.69, 6.00), (4.46, 7.38), color="#0D9488", label="/ingest", label_offset=(-0.08, 0.24), rad=-0.12)
    draw_arrow(ax, (6.94, 7.38), (7.26, 7.38), color="#0D9488")
    draw_arrow(ax, (9.74, 7.55), (10.06, 7.77), color="#0D9488")
    draw_arrow(ax, (9.74, 7.20), (10.06, 7.02), color="#0D9488")

    # Zone 3: Retrieval & Reasoning
    draw_zone(ax, 4.25, 3.25, 8.80, 2.95, "3. RETRIEVAL & REASONING PIPELINE", "purple")
    draw_card(ax, 4.50, 4.90, 2.45, 0.96, "Query Planner", "Sub-query decomposition", "purple", step=3)
    draw_card(ax, 7.40, 4.90, 2.55, 0.96, "Hybrid Retriever", "Dense + BM25 → RRF", "purple", step=4)
    draw_card(ax, 10.40, 4.90, 2.40, 0.96, "Cross-Encoder", "Top-20 → Top-10 rerank", "purple", step=5)
    draw_card(ax, 10.40, 3.50, 2.40, 0.96, "Context Compressor", "Noise filtering", "purple", step=6)
    draw_card(ax, 7.40, 3.50, 2.55, 0.96, "Multi-Pass Reasoner", "Graph + synthesis", "purple", step=7)
    draw_card(ax, 4.50, 3.50, 2.45, 0.96, "Self-RAG Validator", "Faithfulness retry", "purple", step=8)

    draw_arrow(ax, (3.69, 5.38), (4.46, 5.38), color="#7C3AED", label="/query")
    draw_arrow(ax, (6.99, 5.38), (7.36, 5.38), color="#7C3AED")
    draw_arrow(ax, (9.99, 5.38), (10.36, 5.38), color="#7C3AED")
    draw_arrow(ax, (11.60, 4.86), (11.60, 4.50), color="#7C3AED")
    draw_arrow(ax, (10.36, 3.98), (9.99, 3.98), color="#7C3AED")
    draw_arrow(ax, (7.36, 3.98), (6.99, 3.98), color="#7C3AED")
    draw_arrow(ax, (4.46, 3.98), (3.69, 3.90), color="#2563EB", label="SSE", label_offset=(0.0, -0.22))
    draw_arrow(ax, (10.90, 6.66), (9.00, 5.90), color="#0D9488", label="top-k", label_offset=(0.15, 0.08))

    # Zone 4: LLM Layer with clean orthogonal bus
    draw_zone(ax, 13.40, 3.25, 3.55, 5.20, "4. LLM PROVIDERS", "amber")
    draw_card(ax, 13.90, 7.12, 2.80, 0.92, "Unified LLMClient", "Native JSON + fallback", "amber")
    draw_card(ax, 13.90, 5.70, 2.80, 0.98, "Gemini API (Primary)", "gemini-4-hydrogen", "amber")
    draw_card(ax, 13.90, 4.52, 2.80, 0.82, "Vertex AI (Optional)", "Managed GCP endpoint", "gcp", dashed=True, title_size=8.6)
    draw_card(ax, 13.90, 3.48, 2.80, 0.78, "OpenRouter (Fallback)", "Multi-model gateway", "slate", dashed=True, title_size=8.6)

    bus_x = 13.62
    ax.plot([13.86, bus_x, bus_x], [7.58, 7.58, 3.87], color="#94A3B8", linewidth=1.4, linestyle="--", zorder=4)
    draw_arrow(ax, (15.30, 7.08), (15.30, 6.72), color="#D97706")
    draw_arrow(ax, (bus_x, 4.93), (13.86, 4.93), color="#1A73E8", dashed=True)
    draw_arrow(ax, (bus_x, 3.87), (13.86, 3.87), color="#64748B", dashed=True)
    draw_arrow(ax, (13.07, 5.45), (13.58, 7.58), color="#D97706", dashed=True, both=True, rad=-0.08)

    # Zone 5: Evaluation & MLOps (offset pill so vertical arrow at x=2.22 stays clear)
    draw_zone(ax, 0.55, 0.45, 16.40, 2.40, "5. EVALUATION, MLOPS & OPTIONAL CLOUD DEPLOYMENT", "green", pill_x_offset=3.70)
    draw_card(
        ax, 0.85, 0.75, 4.95, 1.68,
        "BEIR Retrieval Ablation",
        "BM25 vs Dense vs Hybrid vs Rerank\nRecall@10, nDCG@10, Paired t-test & Wilcoxon",
        "green",
    )
    draw_card(
        ax, 6.25, 0.75, 4.85, 1.68,
        "MLflow & GitHub Actions CI",
        "Experiment versioning + weekly cron job\nAutomated Recall@10 regression gate",
        "green",
    )
    draw_card(
        ax, 11.55, 0.75, 5.10, 1.68,
        "Optional Cloud Run + GCS",
        "Stateless container deploy + Secret Manager\nGCS sync for indexes & eval reports",
        "gcp",
        dashed=True,
    )
    draw_arrow(ax, (5.84, 1.59), (6.21, 1.59), color="#16A34A")
    draw_arrow(ax, (11.14, 1.59), (11.51, 1.59), color="#1A73E8", dashed=True, label="sync")
    draw_arrow(ax, (2.22, 3.20), (2.22, 2.47), color="#16A34A", dashed=True, both=True, label="/metrics", label_offset=(0.62, 0.0))

    save_canvas(fig, OUT_PATH, bg="#FAFBFD")
    print(f"[Style 1] Saved -> {OUT_PATH}")


if __name__ == "__main__":
    build()
