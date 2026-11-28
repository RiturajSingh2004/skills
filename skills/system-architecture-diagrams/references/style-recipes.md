# Style Recipes & Anti-Overlap Geometry Reference

This reference provides exact color tokens, layout dimensions, and implementation patterns for all 4 styles in the `system-architecture-diagrams` skill.

---

## Global Typography & Canvas Rules

- **Font family:** `DejaVu Sans` (cross-platform default in Matplotlib; falls back cleanly on Linux, Windows, macOS). For Style 4's poster title only, use `DejaVu Serif` (`fontweight="bold"`).
- **Resolution:** Always `dpi=300`, `bbox_inches="tight"`.
- **Coordinate system:** Match `xlim` and `ylim` to `figsize` in inches (e.g., `figsize=(18, 10.6)` → `xlim(0, 18)`, `ylim(0, 10.6)`). Keeping `1 coordinate unit = 1 inch` prevents oval circles (`Circle` stays perfectly round!) and makes font-size-to-box-height math predictable:
  - `fontsize=9.5` bold title ≈ `0.18` units tall.
  - `fontsize=7.6` subtitle line ≈ `0.15` units tall per line.

---

## Style 1: Zoned Pastel Cards *(CogInfera v2 Style)*

### Palette
- Canvas: `#FAFBFD` | Primary Ink: `#0F172A` | Muted Subtitle: `#475569` | Divider: `#CBD5E1`
- Semantic Card Triplets `(fill, border, title_ink)`:
  - `blue` (API / Serving): `("#EFF6FF", "#2563EB", "#1E3A8A")`
  - `teal` (Ingestion / Storage / Indexes): `("#F0FDFA", "#0D9488", "#115E59")`
  - `purple` (Core Pipeline / Reasoning / Compute): `("#F5F3FF", "#7C3AED", "#4C1D95")`
  - `amber` (LLM / External AI / Gateway): `("#FFFBEB", "#D97706", "#78350F")`
  - `green` (Evaluation / MLOps / Observability): `("#F0FDF4", "#16A34A", "#14532D")`
  - `slate` (Clients / Neutral / Fallback): `("#F8FAFC", "#64748B", "#1E293B")`
  - `gcp` (Cloud / Optional Infra): `("#EFF6FF", "#1A73E8", "#174EA6")`

### Structural Rules
- **Zones:** White interior (`#FFFFFF`) with `1.5pt` dashed colored border (`linestyle="--"`) and a rounded header pill sitting centered on the top border (`y + h - 0.18`, height `0.34`).
- **Cards:** Soft pastel fill, `1.6pt` solid border (`--` if optional), subtle drop shadow (`+0.04, -0.04`, `#E2E8F0`, `alpha=0.55`).
- **Step Badges:** Filled circle (`radius=0.19`) in the top-left corner `(x + 0.02, y + h - 0.02)` with white `1.5pt` ring and bold white step number.
- **Template:** See `examples/01_zoned_cards.py`.

---

## Style 2: Cloud Icon Clusters *(Diagram-as-Code Style)*

### When Graphviz `dot` + `diagrams` are installed
```python
from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import ECS
from diagrams.aws.database import ElastiCache, RDS
from diagrams.aws.network import ELB, Route53

graph_attr = {
    "bgcolor": "#FFFFFF",
    "pad": "0.4",
    "splines": "ortho",
    "nodesep": "0.75",
    "ranksep": "1.05",
    "fontname": "Sans-Serif",
    "fontsize": "14",
    "dpi": "300",
}
cluster_attr = {
    "bgcolor": "#EBF5FF",
    "pencolor": "#93C5FD",
    "style": "rounded",
    "fontname": "Sans-Serif",
    "fontsize": "11",
}

with Diagram(
    "Clustered Web Services",
    filename="system_architecture_diagram",
    outformat="png",
    show=False,
    graph_attr=graph_attr,
):
    dns = Route53("dns")
    lb = ELB("lb")
    with Cluster("Services", graph_attr=cluster_attr):
        svc_group = [ECS("web1"), ECS("web2"), ECS("web3")]
    with Cluster("DB Cluster", graph_attr=cluster_attr):
        db_primary = RDS("userdb")
        db_primary - [RDS("userdb ro")]
    memcached = ElastiCache("memcached")
    dns >> lb >> svc_group
    svc_group >> db_primary
    svc_group >> memcached
```

### Pure-Python Vector Cloud Tiles (Zero Graphviz Dependency — Recommended Default)
When `dot` is unavailable or exact coordinate control is desired, use `diagram_kit.py`:
- **Cluster container:** Pale sky-blue `#EBF5FF` fill, `#BFDBFE` rounded border, subtle top-left label (`fontsize=8.5`, `#334155`).
- **Square rounded icon tiles** (`0.95 x 0.95` units) with crisp white vector glyph inside and dark label underneath:
  - `network` (DNS, Load Balancer, CDN, API Gateway): Purple `#7C3AED` (`#6D28D9` border)
  - `compute` (ECS, Cloud Run, Workers, Pods, GPU Nodes): Orange `#EA580C` (`#C2410C` border)
  - `database` (RDS, Postgres, Redis, Vector DB): Royal Blue `#2563EB` (`#1D4ED8` border)
  - `storage` (S3, GCS, Artifact Registry): Forest Green `#16A34A` (`#15803D` border)
  - `ai` (LLM, Embeddings, Vertex AI): Teal `#0D9488` (`#0F766E` border)
- **Connectors:** Crisp right-angle orthogonal gray lines (`#94A3B8`, `1.4pt`) with small solid arrowheads.
- **Template:** See `examples/02_cloud_icons.py`.

---

## Style 3: ByteByteGo Illustrated Icon Flow

### Visual DNA
- **Canvas:** Pure `#FFFFFF`.
- **Outlines:** Every icon, pill, and card uses dark charcoal `#1E293B` (`1.8pt`–`2.0pt` stroke) — no drop shadows, flat crisp vector illustration feel.
- **Pastel Duotone Fills:**
  - Clients / Browsers / DB Cylinders: Warm Yellow `#FEF08A` / `#FDE047`
  - Gateway / Logging Container: Soft Lavender `#F3E8FF`
  - Service Pills (with microchip icon): Ice Blue `#DBEAFE`
  - Auth / Security Card: Soft Peach `#FFEDD5`
  - Messaging / Queue Box: Pale Lime/Mint `#ECFDF5` / `#D9F99D`
  - Cache / Alert Accent: Coral Red `#FCA5A5` / `#EF4444`
- **Circled Step Numbers (`①..⑨`):** Small tinted circle (`radius=0.20`, `#EDE9FE` or `#FCE7F3` fill, `#1E293B` `1.6pt` stroke, bold `#1E293B` numeral) placed *adjacent* to the section/component title.
- **Dotted Group Containers:** `linestyle=":"`, `linewidth=1.6`, `edgecolor="#334155"`, soft tinted or `#FFFFFF` fill.
- **Signature Two-Tone ByteByteGo Arrows:**
  - Base path: `#475569` (`1.6pt`, curved or straight, dashed for async events).
  - Highlight segment: Draw a shorter `3.0pt` `#84CC16` (vivid lime green) segment along the middle `35%–65%` of the arrow path so the reader's eye immediately tracks flow direction!
  - Optional mini envelope icon badge (`#D9F99D` fill, `#1E293B` stroke) centered on dashed async message lines.
- **Template:** See `examples/03_bytebytego_flow.py`.

---

## Style 4: System Design Blueprint Poster *(Ultimate Guide Style)*

### Visual DNA
- **Canvas:** `#FFFFFF` with thin `#CBD5E1` outer frame, `figsize=(20, 14)` (high-information-density reference poster).
- **Editorial Title Block (Top-Right or Top-Left):**
  - Large bold serif title (`DejaVu Serif`, `24pt`, `#1E293B`).
  - **3-Color Callout Legend** directly beneath the title—and matching callout note boxes attached to components throughout the poster:
    1. **Metrics** (`#CCFBF1` fill, `#0D9488` border): Bullet list of KPIs (`p99 Latency`, `Throughput`, `Cache Hit Ratio`, `Queue Depth`).
    2. **Options / Algo** (`#DBEAFE` fill, `#2563EB` border): Bullet list of design choices (`Consistent Hashing`, `Round Robin`, `LRU / LFU`, `RRF + Cross-Encoder`).
    3. **Security / Failure Modes** (`#FFE4E6` fill, `#E11D48` border): Bullet list of risks & controls (`TLS Termination`, `Rate Limiting`, `RBAC`, `Idempotency Key`).
- **Macro Section Containers:** Light cool-gray `#F4F6F8` fill, `#CBD5E1` `1.2pt` solid border, bold uppercase corner title (`12pt`, `#0F172A`, e.g., `LOAD BALANCING`, `CACHE`, `DATABASE`, `FAN-OUT SERVICES`).
- **Semantic Node Shapes:**
  - **Edge / Gateway / Load Balancer:** Warm Amber `#F59E0B` fill, dark text, `#Hashtag` tags (`Load Balancer\n#MultiPrimary`).
  - **Core Backend Cluster:** Slate `#475569` fill, white text (`Backend Servers\n#ClusterOfServers #MicroService`).
  - **Async Workers / Microservices:** Vivid Purple `#7E22CE` fill, white text (`Search Service\n#Index`).
  - **Databases / Caches / Shards:** 3D Cylinder primitive (`draw_cylinder`) in Burnt Orange `#D97706` (DB/Shards) or Deep Emerald `#047857` (Distributed Cache).
  - **Message / Pub-Sub Queues:** Horizontal segmented array bar `Obj[0] | Obj[1] | Obj[2] | ...` in `#6366F1` indigo.
  - **Inline Mini Schema Tables:** Compact 3-column table (`#FDBA74` orange header row + white/cream data rows) placed beside storage/stream paths.
- **Template:** See `examples/04_blueprint_poster.py`.
