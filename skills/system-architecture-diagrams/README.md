# `system-architecture-diagrams` — Universal Agent Skill (v2.1)

A cross-agent skill package for generating **clean, layout-validated, 100% programmatic diagrams** as **300-DPI PNG**, **vector SVG**, and **standalone Interactive HTML** — requiring **only Python + `matplotlib` + `numpy`** (zero Node.js, zero Graphviz binary, zero blurry AI image slop).

## 7 Supported Diagram Types & Visual Styles

1. **Style 1 — Zoned Pastel Cards (`01_zoned_cards.py`)**: Clean engineering docs aesthetic—dashed zone containers with header pills, soft pastel cards, circular step badges, and orthogonal buses.
2. **Style 2 — Cloud Icon Clusters (`02_cloud_icons.py`)**: `mingrammer/diagrams`-style cloud topology—vibrant rounded compute/network/DB/storage/AI tiles inside pale-blue cluster containers.
3. **Style 3 — ByteByteGo Illustrated Icon Flow (`03_bytebytego_flow.py`)**: Newsletter explainer style—flat duotone charcoal-outlined icons, circled step badges (`①`–`⑨`), dotted group containers, and lime-highlighted connectors.
4. **Style 4 — System Design Blueprint Poster (`04_blueprint_poster.py`)**: High-density reference poster—editorial serif title, 3-color callout system (`Metrics`, `Options`, `Security`), 3D database cylinders, `#Hashtag` blocks, segmented queues, and inline schema tables.
5. **Style 5 — Sequence Diagram (`05_sequence_diagram.py`)**: Lifelines, activation bars, self-calls, UML `alt`/`opt`/`loop` frames, and numbered request/response arrows.
6. **Style 6 — Data-Flow / ML Pipeline (`06_dataflow_pipeline.py`)**: Stage cards with inline throughput/latency telemetry pills (`45k evt/s`, `p99: 14ms`) and a central streaming event bus.
7. **Style 7 — ERD / Database Schema (`07_erd_schema.py`)**: Database tables with gold `PK`, blue `FK`, and green `UK` badges, SQL types, and orthogonal `1:N` cardinality connectors.

---

## Key v2.1 Capabilities

- **Pure-Python Zero-Coordinate Auto-Layout (`scripts/auto_layout.py`)**: Omit `x, y, w, h` in `diagram_spec.json`; Python auto-sizes nodes from text, orders zones/nodes topologically (`bands`, `lr`, or `tb`), and routes cross-zone edges through dedicated corridors and gutters.
- **Automated Geometry & Overlap Validator (`scripts/layout_validator.py`)**: Catches out-of-bounds nodes, sibling collisions, cramped spacing, text overflow risk, and arrows intersecting zone header pills before rendering.
- **On-Canvas Clickable Interactive HTML (`export_interactive_html`)**: Semantic SVG IDs (`id="node-..."`, `id="edge-..."`) unlock direct on-canvas clicking to highlight upstream/downstream paths, **Live Flow** edge animation, search, Semantic Node Inspector (`explanation` + `source_file`), light/dark toggle, and SVG/PDF export.
- **Git / PR Diff Overlay (`--highlight-diff` / `--changed-files`)**: Matches `node.source_file` against `git diff` to highlight `+ NEW`, `~ MOD`, and `- DEL` components on PNG, SVG, and Interactive HTML (with a **Changed Only** filter).
- **Repository Authoring Contract (`references/repository-authoring.md`) & `doctor.py`**: Trace real entrypoints and run one-command diagnostics.

---

## Quick Usage

```bash
# 1. Check environment & skill integrity
python scripts/doctor.py

# 2. Validate & render declarative JSON spec to PNG + SVG + Interactive HTML
python scripts/render_spec.py examples/spec_rag_platform.json \
  --out-png examples/previews/08_spec_rag_platform.png \
  --out-svg examples/previews/08_spec_rag_platform.svg \
  --out-html examples/previews/08_spec_rag_platform.html

# 3. Run automated test suite
python -m unittest discover -s tests -v
```

---

## Multi-Agent Compatibility & Installation

```bash
python scripts/install_skill.py --list
python scripts/install_skill.py --scope global --targets antigravity,claude,codex,opencode
python scripts/install_skill.py --scope workspace --workspace /path/to/your/repo --targets all
```

Works across **Antigravity (AGY)**, **Claude Code**, **OpenAI Codex CLI**, **OpenCode**, **VS Code / GitHub Copilot**, **Cursor**, and **AGENTS.md**-compatible harnesses.

---

## Folder Structure

```text
system-architecture-diagrams/
├── SKILL.md                        # Cross-agent skill definition & 7-style Type Router
├── README.md                       # Overview & CLI guide
├── references/
│   ├── style-recipes.md            # Exact palettes, layout math, and anti-overlap rules
│   └── repository-authoring.md     # Source-backed codebase grounding contract
├── scripts/
│   ├── diagram_kit.py              # Pure-Python primitives for all 7 styles + clickable SVG HTML export
│   ├── auto_layout.py              # Pure-Python zero-coordinate auto-layout solver
│   ├── layout_validator.py         # Automated overlap, bounds, pill-collision & text overflow gate
│   ├── render_spec.py              # Declarative JSON spec + --highlight-diff -> PNG + SVG + HTML
│   ├── doctor.py                   # Environment & skill integrity diagnostics
│   └── install_skill.py            # Cross-harness skill installer
├── examples/
│   ├── 01_zoned_cards.py           # Style 1: Zoned Pastel Cards
│   ├── 02_cloud_icons.py           # Style 2: Cloud Icon Clusters
│   ├── 03_bytebytego_flow.py       # Style 3: ByteByteGo Illustrated Flow
│   ├── 04_blueprint_poster.py      # Style 4: System Design Blueprint Poster
│   ├── 05_sequence_diagram.py      # Style 5: Sequence Diagram
│   ├── 06_dataflow_pipeline.py     # Style 6: Data-Flow / ML Pipeline
│   ├── 07_erd_schema.py            # Style 7: ERD / Database Schema
│   ├── spec_rag_platform.json      # Declarative JSON spec example
│   ├── spec_zero_coord_pr_diff.json # Zero-coordinate auto-layout + PR diff spec example
│   └── previews/                   # Rendered 300-DPI PNG, SVG & Interactive HTML previews
└── tests/
    └── test_skill.py               # Automated tests for validator, renderer, HTML export & all examples
```
