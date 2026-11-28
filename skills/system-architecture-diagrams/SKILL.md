---
name: system-architecture-diagrams
description: Generates clean, publication-grade system architecture diagrams as 300-DPI PNG or SVG using programmatic Python code (never blurry AI image generation). Supports four distinct visual styles—(1) Zoned Pastel Cards (clean engineering docs), (2) Cloud Provider Diagram-as-Code Icon Clusters (mingrammer/diagrams or built-in vector cloud tiles), (3) ByteByteGo Illustrated Icon Flow (duotone icons, circled step numbers, lime-highlighted connectors), and (4) System Design Blueprint Reference Poster (macro sections, 3D database cylinders, hashtag-tagged nodes, and Metrics/Options/Security callout boxes). Use whenever the user asks to create, draw, redesign, or export a system architecture, backend design, RAG/ML pipeline, cloud infrastructure, or system design diagram.
---

# System Architecture Diagrams Skill

Generate crisp, zero-overlap, publication-grade `system_architecture_diagram.png` (or `.svg`) files **100% programmatically in Python**.

## Core Rules (Read First)

1. **NEVER use diffusion / AI image generation models** to draw architecture diagrams. They introduce garbled text, duplicate boxes, and uneditable pixels. Always generate diagrams from a reproducible Python script (e.g., `generate_architecture_diagram.py`) saved in the project so the diagram is version-controlled and editable.
2. **Pick one of the 4 canonical styles** below based on the user's request or target context (if unspecified, default to **Style 1** for repo READMEs, **Style 2** for AWS/GCP/K8s infra, **Style 3** for blog/explainer flows, and **Style 4** for comprehensive system design posters).
3. **Always visually inspect the rendered PNG** after running the script (using your file/image viewer capability if available) and fix any overlapping arrows, clipped pills, or cramped text before finishing.

---

## The 4 Supported Visual Styles

| ID | Style Name | Best For | Key Visual Signature | Reference & Template |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zoned Pastel Cards** *(CogInfera v2 style)* | GitHub READMEs, ML/RAG pipelines, microservices docs | Off-white `#FAFBFD` canvas, dashed zone containers with header pills, soft pastel cards + subtle shadows, numbered step badges `1..N`, orthogonal provider buses | [examples/01_zoned_cards.py](./examples/01_zoned_cards.py) |
| **2** | **Cloud Icon Clusters** *(Diagram-as-Code style)* | AWS, GCP, Azure, Kubernetes deployment topologies | Pure white canvas, vibrant square rounded cloud service tiles (purple network, orange compute, blue DB/cache) inside pale-blue `#EBF5FF` cluster boxes, orthogonal gray routing | [examples/02_cloud_icons.py](./examples/02_cloud_icons.py) |
| **3** | **ByteByteGo Icon Flow** *(Newsletter explainer style)* | Request lifecycles, API gateway flows, interview walkthroughs | Pure white canvas, flat duotone outlined icons (`2px` charcoal stroke + pastel fill), circled step badges `①..⑨` beside labels, dotted group boxes, slate arrows with **lime-green `#84CC16` flow highlights** | [examples/03_bytebytego_flow.py](./examples/03_bytebytego_flow.py) |
| **4** | **System Design Blueprint Poster** *(Ultimate Guide style)* | Comprehensive system design cheat sheets, deep-dive posters | Editorial bold header + **3-color legend** (`Metrics` teal, `Options / Algo` blue, `Security` rose), light-gray `#F4F6F8` macro sections, 3D DB/Cache cylinders, `#Hashtag` node subtitles, segmented queue bars, inline schema tables | [examples/04_blueprint_poster.py](./examples/04_blueprint_poster.py) |

Detailed color palettes, typography scales, and anti-overlap geometry rules are in [references/style-recipes.md](./references/style-recipes.md).

---

## Standard Workflow

### Step 1: Map the Architecture Before Coding
Extract from the codebase or prompt:
- **Zones / Layers** (3 to 6 macro groups—never dump >15 ungrouped boxes).
- **Nodes** (concise title ≤ 28 chars; subtitle ≤ 3 short lines).
- **Numbered Flow** (trace the primary request or data lifecycle as steps `1 → 2 → ... → N`).
- **Optional vs. Core Components** (use dashed borders `linestyle="--"` for optional/fallback modules).

### Step 2: Check Python Environment
Ensure `matplotlib` is installed in the active Python environment (`python -c "import matplotlib"`).
- For **Style 2 (`Cloud Icon Clusters`)**:
  - If the user wants native `mingrammer/diagrams` AND Graphviz `dot` is on `PATH` (`dot -V`), use the `diagrams` library (see [references/style-recipes.md](./references/style-recipes.md#style-2-cloud-icon-clusters)).
  - If `dot` or `diagrams` is **not** installed, use the pure-Python vector tile primitives in [scripts/diagram_kit.py](./scripts/diagram_kit.py) (`draw_cloud_cluster`, `draw_cloud_tile`, `draw_ortho_arrow`)—it requires **only `matplotlib`** and produces crisp 300-DPI output everywhere (Windows, macOS, Linux, CI).

### Step 3: Write a Self-Contained Generator Script
You can either:
- Import helpers directly from [scripts/diagram_kit.py](./scripts/diagram_kit.py) when running from this skill, **or**
- Copy the relevant helper functions from the matching file in `examples/` into a standalone `generate_architecture_diagram.py` inside the user's repository (preferred when committing the generator script to the user's repo so it has zero external path dependencies).

### Step 4: Enforce Anti-Overlap Geometry Rules
Before rendering, verify your coordinates obey these layout invariants:
1. **Never pass a vertical/horizontal arrow through a zone header pill.** Offset the zone's `pill_x_offset` or route the arrow around it.
2. **Never curve fan-out arrows across intermediate boxes.** Use an orthogonal bus line (`ax.plot([x0, bus_x, bus_x], ...)`) in a dedicated gutter (`0.35` units wide) and branch short horizontal arrows into each target box.
3. **Leave minimum margins:** at least `0.35` units between sibling cards horizontally, `0.40` units vertically, and `0.25` units inside zone borders.
4. **Keep pill labels off box borders:** place arrow labels at the midpoint of clear segments or offset them cleanly via `label_offset=(dx, dy)`.
5. **Never draw empty colored circles as placeholders for brand logos** (especially in Style 3 ByteByteGo flows): use `draw_brand_logo()` in [scripts/diagram_kit.py](./scripts/diagram_kit.py) (Prometheus flame, Grafana gear, Redis 3D stack, Logstash/Elasticsearch/Kibana tri-color marks, isometric cubes, clipboard, pie chart) or embed official PNG brand icons via `draw_png_icon()`.
6. **Render at `dpi=300`** with `bbox_inches="tight"` so text is razor-sharp on high-DPI displays and GitHub READMEs.

### Step 5: Render & Visually Verify (Mandatory)
1. Execute the generator script to produce `system_architecture_diagram.png`.
2. Open/read the generated `.png` image to visually inspect it.
3. Check every zone header, arrow label, step badge, and multi-line card for collisions or clipping. If anything touches or overlaps, adjust coordinates and re-render before presenting to the user.
