# `system-architecture-diagrams` — Universal Agent Skill

A cross-agent skill package for generating **clean, 100% programmatic, 300-DPI system architecture diagrams** (zero blurry AI-generated image slop) in **4 distinct visual styles**:

1. **Style 1 — Zoned Pastel Cards (`01_zoned_cards.py`)**: Clean engineering docs aesthetic (used in CogInfera v2)—dashed zone containers with header pills, soft pastel cards, circular step badges, and orthogonal routing buses.
2. **Style 2 — Cloud Icon Clusters (`02_cloud_icons.py`)**: `mingrammer/diagrams`-style cloud topology—vibrant square rounded compute/network/DB/storage/AI icon tiles inside pale-blue cluster containers with crisp orthogonal connectors (works with zero Graphviz binary required, or via `diagrams` if installed).
3. **Style 3 — ByteByteGo Illustrated Icon Flow (`03_bytebytego_flow.py`)**: Newsletter explainer style—flat duotone charcoal-outlined vector icons, circled step badges (`①`–`⑨`), dotted group containers, and ByteByteGo's signature slate-with-lime-highlight directional arrows.
4. **Style 4 — System Design Blueprint Poster (`04_blueprint_poster.py`)**: High-density reference poster—editorial serif title, 3-color callout system (`Metrics` teal, `Options / Algo` blue, `Security` rose), `#F4F6F8` macro sections, 3D database/cache cylinders, `#Hashtag`-tagged service blocks, segmented message queues, and inline schema tables.

---

## Multi-Agent Compatibility

This folder follows the open **Agent Skills (`SKILL.md`)** specification with minimal, strict YAML frontmatter (`name` + `description` only) and tool-agnostic instructions, so the exact same folder works across:

| Agent / Harness | Workspace Skill Path | Global Skill Path |
| :--- | :--- | :--- |
| **Antigravity (AGY)** | `<repo>/.agents/skills/system-architecture-diagrams/` | `~/.gemini/config/skills/system-architecture-diagrams/` |
| **Claude Code** | `<repo>/.claude/skills/system-architecture-diagrams/` | `~/.claude/skills/system-architecture-diagrams/` |
| **OpenAI Codex CLI** | `<repo>/.agents/skills/system-architecture-diagrams/` | `~/.codex/skills/system-architecture-diagrams/` |
| **OpenCode** | `<repo>/.opencode/skills/system-architecture-diagrams/` *(or `.agents/skills/`)* | `~/.config/opencode/skills/system-architecture-diagrams/` |
| **VS Code / GitHub Copilot** | `<repo>/.github/skills/system-architecture-diagrams/` | `~/.copilot/skills/system-architecture-diagrams/` |
| **Cursor** | `<repo>/.cursor/skills/system-architecture-diagrams/` | `~/.cursor/skills/system-architecture-diagrams/` |
| **DeepSeek / Aider / Cline / Custom Harnesses** | Reference `SKILL.md` in `<repo>/AGENTS.md` (supported automatically by the installer below) | Pass `SKILL.md` in system prompt or global rules |

---

## One-Command Installation (`scripts/install_skill.py`)

```bash
# List detected harnesses and target paths:
python scripts/install_skill.py --list

# Install globally for Antigravity, Claude Code, Codex, and OpenCode:
python scripts/install_skill.py --scope global --targets antigravity,claude,codex,opencode

# Install into a specific project workspace (including an AGENTS.md pointer for DeepSeek/Aider/Cline):
python scripts/install_skill.py --scope workspace --workspace /path/to/your/repo --targets all
```

---

## Folder Structure

```text
system-architecture-diagrams/
├── SKILL.md                        # Main cross-agent skill file (strict YAML frontmatter)
├── README.md                       # Human overview & multi-harness installation guide
├── references/
│   └── style-recipes.md            # Exact palettes, layout math, and anti-overlap rules
├── scripts/
│   ├── diagram_kit.py              # Reusable pure-Python Matplotlib primitives for all 4 styles
│   └── install_skill.py            # Cross-platform installer for AGY, Claude, Codex, OpenCode, etc.
└── examples/
    ├── 01_zoned_cards.py           # Style 1 reference script
    ├── 02_cloud_icons.py           # Style 2 reference script
    ├── 03_bytebytego_flow.py       # Style 3 reference script
    ├── 04_blueprint_poster.py      # Style 4 reference script
    └── previews/                   # Rendered 300-DPI PNG previews of all 4 styles
```
