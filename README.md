# Agent Skills

[![Agent Skills Spec](https://img.shields.io/badge/Standard-Agent%20Skills%20(SKILL.md)-0F172A)](https://agentskills.io)
[![Antigravity](https://img.shields.io/badge/Google-Antigravity-4285F4)](./plugin.json)
[![Claude Code](https://img.shields.io/badge/Anthropic-Claude%20Code-D97757)](./.claude-plugin/marketplace.json)
[![Codex & OpenCode](https://img.shields.io/badge/Compatible-Codex%20%7C%20OpenCode%20%7C%20Cursor%20%7C%20AGENTS.md-16A34A)](#installation--usage)

A curated repository of modular, self-contained **Agent Skills** built on the open `SKILL.md` standard. Each skill packages domain instructions, reference guides, and deterministic helper scripts that AI coding agents load dynamically via **progressive disclosure**—keeping your context window lean until a task actually needs the skill.

**Quick Navigation:** [What Are Skills?](#what-are-skills) • [Skills Catalog](#skills-catalog) • [Interactive Previews](#interactive-style-previews) • [Installation & Usage](#installation--usage) • [Repository Structure](#repository-structure) • [Creating a New Skill](#creating-a-new-skill)

---

## What Are Skills?

Skills are folders containing a [`SKILL.md`](./template/SKILL.md) file (YAML frontmatter `name` + `description` followed by step-by-step instructions) alongside optional `references/`, `scripts/`, and `examples/` directories:

1. **Discovery:** Agents read *only* each skill's short `name` and `description` at startup.
2. **Activation:** When your prompt matches a skill's description, the agent loads its `SKILL.md` instructions on demand.
3. **Execution:** The agent reads reference docs or runs bundled scripts only as needed.

Because every skill in this repository uses strict, minimal YAML frontmatter and tool-agnostic instructions, the **exact same folder** works across **Google Antigravity**, **Claude Code**, **OpenAI Codex CLI**, **OpenCode**, **GitHub Copilot / VS Code**, **Cursor**, and **DeepSeek / Aider / Cline (`AGENTS.md`)**.

---

## Skills Catalog

| Skill | Description | Core Files (Click to Open) |
| :--- | :--- | :--- |
| **[`system-architecture-diagrams`](./skills/system-architecture-diagrams/)** | Generates crisp, **layout-validated**, 300-DPI PNG, vector SVG, and **standalone Interactive HTML** diagrams **100% programmatically in Python** across **7 canonical styles & diagram types**: Zoned Pastel Cards, Cloud Icon Clusters, ByteByteGo Icon Flow, System Design Blueprint Posters, Sequence Diagrams, Data-Flow / ML Pipelines, and ERD Schemas — with an automated overlap/bounds validator, declarative JSON spec renderer, and source-backed repository authoring contract. | • [`SKILL.md`](./skills/system-architecture-diagrams/SKILL.md) *(Agent instructions & Type Router)*<br>• [`README.md`](./skills/system-architecture-diagrams/README.md) *(Skill overview)*<br>• [`references/style-recipes.md`](./skills/system-architecture-diagrams/references/style-recipes.md) & [`repository-authoring.md`](./skills/system-architecture-diagrams/references/repository-authoring.md)<br>• [`scripts/diagram_kit.py`](./skills/system-architecture-diagrams/scripts/diagram_kit.py) *(7-style primitives + Interactive HTML)*<br>• [`scripts/layout_validator.py`](./skills/system-architecture-diagrams/scripts/layout_validator.py) & [`render_spec.py`](./skills/system-architecture-diagrams/scripts/render_spec.py)<br>• [`scripts/doctor.py`](./skills/system-architecture-diagrams/scripts/doctor.py) & [`install_skill.py`](./skills/system-architecture-diagrams/scripts/install_skill.py) |
| **[`geography-mastery`](./skills/geography-mastery/)** | Teaches exhaustive, graduate-level regional geography with zero compression for any region on Earth—combining formal geographic theories, live official statistics, boundary-verified dual-scale maps, and an automated **NCERT-style two-column PDF compiler** with full-page map plates. | • [`SKILL.md`](./skills/geography-mastery/SKILL.md) *(Agent instructions)*<br>• [`README.md`](./skills/geography-mastery/README.md) *(Skill overview)*<br>• [`scripts/md2pdf.py`](./skills/geography-mastery/scripts/md2pdf.py) *(NCERT PDF compiler)*<br>• [`scripts/install_skill.py`](./skills/geography-mastery/scripts/install_skill.py) *(Multi-agent installer)*<br>• [`examples/`](./skills/geography-mastery/examples/) *(3 full `.md` + `.pdf` dossiers)* |

---

## Interactive Style Previews

Click any section below to expand the rendered 300-DPI preview and jump directly to its runnable generator script:

<details open>
<summary><b>1. Zoned Pastel Cards</b> — Clean Engineering & README Docs Aesthetic (Click to collapse/expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/01_zoned_cards.py`](./skills/system-architecture-diagrams/examples/01_zoned_cards.py)
- **Best for:** GitHub `README.md` architecture overviews, ML/RAG pipelines, microservices documentation.

[![Style 1 — Zoned Pastel Cards](./skills/system-architecture-diagrams/examples/previews/01_zoned_cards.png)](./skills/system-architecture-diagrams/examples/01_zoned_cards.py)

</details>

<details>
<summary><b>2. Cloud Icon Clusters</b> — "Diagram as Code" Cloud Topology Style (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/02_cloud_icons.py`](./skills/system-architecture-diagrams/examples/02_cloud_icons.py)
- **Best for:** AWS, GCP, Azure, and Kubernetes deployment topologies (works with zero external Graphviz binary required, or via `mingrammer/diagrams`).

[![Style 2 — Cloud Icon Clusters](./skills/system-architecture-diagrams/examples/previews/02_cloud_icons.png)](./skills/system-architecture-diagrams/examples/02_cloud_icons.py)

</details>

<details>
<summary><b>3. ByteByteGo Illustrated Icon Flow</b> — Duotone Icons, Real Brand Marks & Lime-Highlighted Connectors (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/03_bytebytego_flow.py`](./skills/system-architecture-diagrams/examples/03_bytebytego_flow.py)
- **Best for:** Request lifecycles, API gateway walkthroughs, technical blog explainers (includes built-in vector brand logos for Prometheus, Grafana, Redis, Logstash, Elasticsearch, Kibana, and custom PNG embedding).

[![Style 3 — ByteByteGo Icon Flow](./skills/system-architecture-diagrams/examples/previews/03_bytebytego_flow.png)](./skills/system-architecture-diagrams/examples/03_bytebytego_flow.py)

</details>

<details>
<summary><b>4. System Design Blueprint Poster</b> — High-Density Reference & Interview Cheat-Sheet Style (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/04_blueprint_poster.py`](./skills/system-architecture-diagrams/examples/04_blueprint_poster.py)
- **Best for:** End-to-end system design posters with editorial headers, 3-color callouts (`Metrics` / `Options & Algo` / `Security`), 3D database cylinders, `#Hashtag` service blocks, segmented queues, and inline schema tables.

[![Style 4 — System Design Blueprint Poster](./skills/system-architecture-diagrams/examples/previews/04_blueprint_poster.png)](./skills/system-architecture-diagrams/examples/04_blueprint_poster.py)

</details>

<details>
<summary><b>5. Sequence Diagram</b> — Lifelines, Activation Bars, Self-Calls & UML <code>alt</code> Frames (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/05_sequence_diagram.py`](./skills/system-architecture-diagrams/examples/05_sequence_diagram.py)
- **Best for:** OAuth/JWT flows, cache-aside API lifecycles, webhook/RPC interaction traces.

[![Style 5 — Sequence Diagram](./skills/system-architecture-diagrams/examples/previews/05_sequence_diagram.png)](./skills/system-architecture-diagrams/examples/05_sequence_diagram.py)

</details>

<details>
<summary><b>6. Data-Flow / ML Pipeline</b> — Telemetry Pills & Streaming Event Bus (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/06_dataflow_pipeline.py`](./skills/system-architecture-diagrams/examples/06_dataflow_pipeline.py)
- **Best for:** Kafka/Flink streaming topologies, lakehouse ETL, ML feature stores, and training/serving loops.

[![Style 6 — Data-Flow Pipeline](./skills/system-architecture-diagrams/examples/previews/06_dataflow_pipeline.png)](./skills/system-architecture-diagrams/examples/06_dataflow_pipeline.py)

</details>

<details>
<summary><b>7. ERD / Database Schema</b> — PK/FK/UK Badges & Orthogonal Cardinality Connectors (Click to expand)</summary>
<br>

- **Source template:** [`skills/system-architecture-diagrams/examples/07_erd_schema.py`](./skills/system-architecture-diagrams/examples/07_erd_schema.py)
- **Best for:** PostgreSQL/MySQL relational schemas and multi-tenant SaaS data models.

[![Style 7 — ERD Schema](./skills/system-architecture-diagrams/examples/previews/07_erd_schema.png)](./skills/system-architecture-diagrams/examples/07_erd_schema.py)

</details>

<details>
<summary><b>8. Declarative JSON Spec → Layout Gate → PNG + SVG + Standalone Interactive HTML</b> (Click to expand)</summary>
<br>

- **Source spec:** [`skills/system-architecture-diagrams/examples/spec_rag_platform.json`](./skills/system-architecture-diagrams/examples/spec_rag_platform.json)
- **Outputs:** 300-DPI PNG + vector SVG + [Interactive HTML viewer](./skills/system-architecture-diagrams/examples/previews/08_spec_rag_platform.html) (zoom/pan, search, Semantic Node Inspector with `source_file` citations, light/dark toggle).

[![Declarative JSON Spec Render](./skills/system-architecture-diagrams/examples/previews/08_spec_rag_platform.png)](./skills/system-architecture-diagrams/examples/spec_rag_platform.json)

</details>

<details>
<summary><b>9. Zero-Coordinate Auto-Layout & Git PR Diff Overlay</b> — Auto-Positioned + <code>+ NEW</code> / <code>~ MOD</code> / <code>- DEL</code> Badges + Clickable SVG (Click to expand)</summary>
<br>

- **Source spec (zero coordinates!):** [`skills/system-architecture-diagrams/examples/spec_zero_coord_pr_diff.json`](./skills/system-architecture-diagrams/examples/spec_zero_coord_pr_diff.json)
- **Outputs:** 300-DPI PNG + vector SVG + [Clickable Interactive HTML](./skills/system-architecture-diagrams/examples/previews/09_zero_coord_pr_diff.html) (click any box on the diagram to highlight upstream/downstream paths, toggle **Live Flow**, or filter **Changed Only**).

[![Zero-Coordinate Auto-Layout & PR Diff](./skills/system-architecture-diagrams/examples/previews/09_zero_coord_pr_diff.png)](./skills/system-architecture-diagrams/examples/spec_zero_coord_pr_diff.json)

</details>

---

## Installation & Usage

Choose your preferred CLI or coding agent below:

<details open>
<summary><b>Option A: Universal <code>npx skills</code> CLI (Claude Code, Cursor, Copilot, Codex, OpenCode)</b></summary>
<br>

```bash
# Install a specific skill from this repository:
npx skills add RiturajSingh2004/skills --skill system-architecture-diagrams

# Or list all available skills in this repo:
npx skills add RiturajSingh2004/skills --list
```

</details>

<details>
<summary><b>Option B: Bundled Python Multi-Agent Installer (Antigravity, Claude Code, Codex, OpenCode, DeepSeek / AGENTS.md)</b></summary>
<br>

Clone this repo and run the bundled `scripts/install_skill.py` inside whichever skill you want to install (`system-architecture-diagrams` or `geography-mastery`):

```bash
git clone https://github.com/RiturajSingh2004/skills.git
cd skills

# Install globally across Antigravity, Claude Code, Codex, and OpenCode:
python skills/system-architecture-diagrams/scripts/install_skill.py \
  --scope global \
  --targets antigravity,claude,codex,opencode

python skills/geography-mastery/scripts/install_skill.py \
  --scope global \
  --targets antigravity,claude,codex,opencode

# Or install into a project workspace (also links AGENTS.md for DeepSeek / Aider / Cline):
python skills/<skill-name>/scripts/install_skill.py \
  --scope workspace \
  --workspace /path/to/your/project \
  --targets all
```

</details>

<details>
<summary><b>Option C: Native Plugin Manifests (Google Antigravity & Anthropic Claude Code)</b></summary>
<br>

- **Claude Code Marketplace** (configured via [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json)):
  ```text
  /plugin marketplace add RiturajSingh2004/skills
  /plugin install system-architecture-diagrams@rituraj-skills
  ```
- **Google Antigravity Plugin** (configured via [`plugin.json`](./plugin.json)):
  Clone directly into `~/.gemini/config/plugins/rituraj-skills/` so every skill under [`skills/`](./skills/) is discovered automatically:
  ```bash
  git clone https://github.com/RiturajSingh2004/skills.git ~/.gemini/config/plugins/rituraj-skills
  ```

</details>

---

## Repository Structure

```text
skills/
├── README.md                                 # Interactive catalog & installation guide
├── LICENSE                                   # Repository license
├── plugin.json                               # Google Antigravity plugin manifest
├── .claude-plugin/
│   └── marketplace.json                      # Anthropic Claude Code marketplace manifest
├── template/
│   └── SKILL.md                              # Starter boilerplate for authoring new skills
└── skills/                                   # Individual kebab-case skill packages
    └── system-architecture-diagrams/
        ├── SKILL.md                          # Core skill specification & 7-style Type Router
        ├── README.md                         # Skill-level documentation
        ├── references/
        │   ├── style-recipes.md              # Palettes, typography & anti-overlap geometry
        │   └── repository-authoring.md       # Source-backed codebase grounding contract
        ├── scripts/
        │   ├── diagram_kit.py                # 7-style primitives + clickable SVG HTML export
        │   ├── auto_layout.py                # Pure-Python zero-coordinate auto-layout solver
        │   ├── layout_validator.py           # Automated overlap, bounds & pill-collision gate
        │   ├── render_spec.py                # Declarative JSON spec + --highlight-diff -> PNG/SVG/HTML
        │   ├── doctor.py                     # Environment & skill integrity diagnostics
        │   └── install_skill.py              # Cross-harness installer CLI
        ├── examples/
        │   ├── 01_zoned_cards.py             # Style 1: Zoned Pastel Cards
        │   ├── 02_cloud_icons.py             # Style 2: Cloud Icon Clusters
        │   ├── 03_bytebytego_flow.py         # Style 3: ByteByteGo Icon Flow
        │   ├── 04_blueprint_poster.py        # Style 4: System Design Blueprint Poster
        │   ├── 05_sequence_diagram.py        # Style 5: Sequence Diagram
        │   ├── 06_dataflow_pipeline.py       # Style 6: Data-Flow / ML Pipeline
        │   ├── 07_erd_schema.py              # Style 7: ERD / Database Schema
        │   ├── spec_rag_platform.json        # Declarative JSON spec example
        │   └── previews/                     # Rendered 300-DPI PNG, SVG & Interactive HTML
        └── tests/
            └── test_skill.py                 # Automated validator, renderer & generator tests
    └── geography-mastery/
        ├── SKILL.md                          # Core skill specification (agent manifest)
        ├── README.md                         # Skill-level documentation
        ├── scripts/
        │   ├── md2pdf.py                     # NCERT two-column PDF compiler
        │   └── install_skill.py              # Cross-harness installer CLI
        └── examples/                         # Full 20-point .md and .pdf sample dossiers
            ├── indo_gangetic_brahmaputra_plains_geography.md
            ├── indo_gangetic_brahmaputra_plains_geography.pdf
            ├── sichuan_basin_geography.md
            ├── sichuan_basin_geography.pdf
            ├── us_west_geography.md
            └── us_west_geography.pdf
```

---

## Creating a New Skill

To add another skill to this repository:

1. Copy [`template/SKILL.md`](./template/SKILL.md) into `skills/<your-skill-name>/SKILL.md` (the folder name **must** match the `name:` field in lowercase `kebab-case`).
2. Put bulky docs in `skills/<your-skill-name>/references/` and deterministic CLI helpers in `skills/<your-skill-name>/scripts/`.
3. Add a row to the [Skills Catalog](#skills-catalog) table above and register the path in [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json).

---

## License

See [`LICENSE`](./LICENSE) for details.
