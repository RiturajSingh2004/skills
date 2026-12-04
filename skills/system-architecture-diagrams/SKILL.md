---
name: system-architecture-diagrams
description: Generates clean, publication-grade system architecture, sequence, data-flow/ML pipeline, and ERD diagrams as 300-DPI PNG, vector SVG, and standalone interactive HTML (zoom/pan, search, node inspector, light/dark theme) using programmatic Python code (never blurry AI image generation). Includes an automated geometry/overlap validator, declarative JSON spec renderer, source-backed repository authoring contract, and 7 visual styles/diagram types. Use whenever the user asks to create, draw, redesign, or export a system architecture, sequence flow, ML/data pipeline, database ERD, cloud infrastructure, or system design diagram.
---

# System Architecture Diagrams Skill (v2.1)

Generate crisp, **layout-validated**, publication-grade diagrams as **300-DPI PNG**, **vector SVG**, and **standalone Interactive HTML** — **100% programmatically in Python** (requiring only `matplotlib` + `numpy`).

## Core Rules (Read First)

1. **NEVER use diffusion / AI image generation models** to draw architecture diagrams. Always generate from a reproducible Python script or declarative JSON spec so the diagram is version-controlled and editable.
2. **Use the Type & Style Router below** to pick the right diagram type and visual style.
3. **Validate layout before rendering** using [scripts/layout_validator.py](./scripts/layout_validator.py) (automatic when using `scripts/render_spec.py`) to catch box overlaps, out-of-bounds elements, text overflow, and arrows crossing zone header pills.
4. **Trace real source files for existing repos** following [references/repository-authoring.md](./references/repository-authoring.md) and attach `source_file` + `explanation` metadata for the Interactive HTML inspector.
5. **Always visually inspect the rendered PNG** before delivering to the user.

---

## Type & Style Router (7 Canonical Styles / Diagram Types)

| ID | Type / Style | Best For | Key Visual Signature | Template |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zoned Pastel Cards** *(Architecture)* | GitHub READMEs, RAG/agentic systems, microservices docs | Off-white `#FAFBFD` canvas, dashed zones with header pills, soft pastel cards + shadows, numbered step badges `1..N` | [01_zoned_cards.py](./examples/01_zoned_cards.py) / [spec_rag_platform.json](./examples/spec_rag_platform.json) |
| **2** | **Cloud Icon Clusters** *(Infra Topology)* | AWS, GCP, Azure, Kubernetes deployments | Square rounded cloud tiles (network/compute/DB/storage/AI) inside pale-blue `#EBF5FF` clusters, orthogonal routing | [02_cloud_icons.py](./examples/02_cloud_icons.py) |
| **3** | **ByteByteGo Icon Flow** *(Explainer Flow)* | Request lifecycles, API gateways, blog/interview walkthroughs | Flat duotone `2px` charcoal-outlined vector icons, circled step badges `①..⑨`, slate arrows with **lime `#84CC16` highlights** | [03_bytebytego_flow.py](./examples/03_bytebytego_flow.py) |
| **4** | **System Design Blueprint Poster** *(Deep-Dive)* | System design cheat sheets, high-density posters | Editorial serif title + **3-color legend** (`Metrics` teal, `Options` blue, `Security` rose), 3D DB cylinders, `#Hashtag` nodes, queue bars, inline tables | [04_blueprint_poster.py](./examples/04_blueprint_poster.py) |
| **5** | **Sequence Diagram** *(Interaction Trace)* | OAuth/JWT flows, cache-aside lifecycles, RPC/webhook traces | Participant headers + dashed lifelines, activation bars, self-calls, UML `alt`/`opt`/`loop` frames, numbered messages | [05_sequence_diagram.py](./examples/05_sequence_diagram.py) |
| **6** | **Data-Flow / ML Pipeline** *(Streaming & ETL)* | Kafka/Flink pipelines, lakehouses, ML training/serving loops | Pipeline stage cards with inline **latency/throughput telemetry pills** (`p99: 14ms`, `45k evt/s`) + horizontal event stream bus | [06_dataflow_pipeline.py](./examples/06_dataflow_pipeline.py) |
| **7** | **ERD / Database Schema** *(Data Model)* | Postgres/MySQL schemas, multi-tenant SaaS data models | Entity tables with gold `PK` / blue `FK` / green `UK` badges, SQL types, and orthogonal `1:N` / `1:1` cardinality connectors | [07_erd_schema.py](./examples/07_erd_schema.py) |

Detailed color palettes, typography scales, and anti-overlap rules are in [references/style-recipes.md](./references/style-recipes.md).

---

## Standard Workflow

### Step 1: Check Environment (`doctor.py`)
```bash
python scripts/doctor.py
```
Verifies Python, `matplotlib`, `numpy`, skill files, and optional Graphviz/`diagrams`.

### Step 2: Choose Authoring Mode
- **Mode A — Zero-Coordinate Declarative JSON Spec (Recommended for Architecture, Data-Flow, PR Diffs & Interactive HTML):**
  1. Author a `diagram_spec.json` with `zones`, `nodes` (including `source_file` and `explanation` — **omit `x, y, w, h`** and `auto_layout.py` computes a collision-free layout automatically!), and `edges` (see [examples/spec_zero_coord_pr_diff.json](./examples/spec_zero_coord_pr_diff.json)).
  2. Validate and render PNG + SVG + clickable Interactive HTML (with optional Git PR diff overlay) in one command:
     ```bash
     python scripts/render_spec.py diagram_spec.json \
       --highlight-diff HEAD~1 \
       --out-png system_architecture_diagram.png \
       --out-svg system_architecture_diagram.svg \
       --out-html system_architecture_diagram.html
     ```
- **Mode B — Direct Python Script (Best for Custom Posters, Sequence, Cloud Icons, ByteByteGo, ERD):**
  1. Use primitives from [scripts/diagram_kit.py](./scripts/diagram_kit.py) (or copy needed helpers into a standalone `generate_architecture_diagram.py`).
  2. Optionally call `export_interactive_html(fig, "diagram.html", title=..., nodes=...)` before `save_canvas()` to generate an interactive HTML companion alongside the 300-DPI PNG.

### Step 3: Enforce Anti-Overlap Geometry Rules
1. Never pass arrows through zone header pills (`ARROW_HITS_ZONE_PILL` caught by `layout_validator.py`).
2. Never overlap sibling nodes (`NODE_OVERLAP` caught by `layout_validator.py`); keep ≥ `0.25` units clearance.
3. Keep `1 coordinate unit = 1 inch` (`xlim(0, w)`, `ylim(0, h)`) so circles and icons never stretch.
4. Always render at `dpi=300` with `bbox_inches="tight"`.

### Step 4: Render & Visually Verify (Mandatory)
1. Run `layout_validator.py` / `render_spec.py` (confirm `"ok": true` and `0` errors).
2. Open and visually inspect the rendered `.png` image to confirm zero text clipping or arrow collisions.
