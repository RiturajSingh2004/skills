# `geography-mastery` — Universal Agent Skill

An open, cross-agent skill package for generating exhaustive, graduate-level ("above-UPSC") **20-point regional geography dossiers** for any region on Earth—pairing formal spatial theories, process physics, live official data, and visually verified dual-scale cartography with an automated **NCERT-style two-column PDF compiler** (`scripts/md2pdf.py`).

---

## Multi-Agent Compatibility

This folder follows the open **Agent Skills (`SKILL.md`)** specification with strict YAML frontmatter (`name` + `description`) and tool-agnostic instructions, so the exact same package works across:

| Agent / Harness | Workspace Skill Path | Global Skill Path |
| :--- | :--- | :--- |
| **Antigravity (AGY)** | `<repo>/.agents/skills/geography-mastery/` | `~/.gemini/config/skills/geography-mastery/` |
| **Claude Code** | `<repo>/.claude/skills/geography-mastery/` | `~/.claude/skills/geography-mastery/` |
| **OpenAI Codex CLI** | `<repo>/.agents/skills/geography-mastery/` | `~/.codex/skills/geography-mastery/` |
| **OpenCode** | `<repo>/.opencode/skills/geography-mastery/` *(or `.agents/skills/`)* | `~/.config/opencode/skills/geography-mastery/` |
| **VS Code / GitHub Copilot** | `<repo>/.github/skills/geography-mastery/` | `~/.copilot/skills/geography-mastery/` |
| **Cursor** | `<repo>/.cursor/skills/geography-mastery/` | `~/.cursor/skills/geography-mastery/` |
| **DeepSeek / Aider / Cline / Custom Harnesses** | Reference `SKILL.md` in `<repo>/AGENTS.md` (handled automatically below) | Pass `SKILL.md` in system prompt or global rules |

---

## One-Command Installation (`scripts/install_skill.py`)

By default, `install_skill.py` skips the bulky `examples/` PDFs (~103 MB) so every coding harness receives a clean, lightweight skill bundle (`SKILL.md`, `README.md`, `scripts/md2pdf.py`, `scripts/install_skill.py`). Pass `--include-examples` if you also want the sample dossiers copied.

```bash
# List detected harnesses and target paths:
python scripts/install_skill.py --list

# Install globally for Antigravity, Claude Code, Codex, and OpenCode:
python scripts/install_skill.py --scope global --targets antigravity,claude,codex,opencode

# Install into a project workspace (also links AGENTS.md for DeepSeek/Aider/Cline):
python scripts/install_skill.py --scope workspace --workspace /path/to/your/repo --targets all
```

---

## Included Files

```text
geography-mastery/
├── SKILL.md                                             # Main cross-agent skill file (strict YAML frontmatter)
├── README.md                                            # Human overview, PDF compiler guide & multi-harness installer
├── scripts/
│   ├── md2pdf.py                                        # Dual-column NCERT HTML-to-PDF compiler (via Edge/Chromium)
│   └── install_skill.py                                 # Cross-platform installer for AGY, Claude, Codex, OpenCode, etc.
└── examples/
    ├── indo_gangetic_brahmaputra_plains_geography.md    # India Case 1 macro plain dossier (137 KB)
    ├── indo_gangetic_brahmaputra_plains_geography.pdf   # 47-page NCERT two-column PDF with full-page map plates
    ├── sichuan_basin_geography.md                       # China Case 1 tectonic basin dossier (93 KB)
    ├── sichuan_basin_geography.pdf                      # 31-page NCERT two-column PDF with full-page map plates
    ├── us_west_geography.md                             # USA Case 2 mega-region dossier across 7 sub-zones (107 KB)
    └── us_west_geography.pdf                            # 35-page NCERT two-column PDF with 14 verified map plates
```

*(Note: Source `maps/` image folders used during local compilation are excluded from version control; all PDF examples embed the full-resolution plates directly.)*

---

## Rendering Dossiers to PDF (`scripts/md2pdf.py`)

Requires Python 3.9+ and Microsoft Edge (or Chromium) installed locally:

```bash
python scripts/md2pdf.py examples/us_west_geography.md us_west_geography.pdf \
  --title "The West Region of the United States — Unabridged Graduate Regional Geography Dossier" \
  --header "WEST REGION OF THE UNITED STATES"
```
