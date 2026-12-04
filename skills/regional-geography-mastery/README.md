# `regional-geography-mastery` — Unabridged Graduate Regional Geography Skill

An open, cross-agent skill package for generating exhaustive, graduate-level ("above-UPSC") **20-point regional geography dossiers** for any region on Earth—pairing formal spatial theories, process physics, live official data, and visually verified dual-scale cartography with an automated **NCERT-style two-column PDF compiler** (`scripts/md2pdf.py`).

## Included Files

```text
regional-geography-mastery/
├── SKILL.md                                             # Standard agent skill manifest & 20-point specification
├── geography_skill.md                                   # Identical standalone skill specification copy
├── README.md                                            # Skill overview & NCERT PDF usage
├── scripts/
│   └── md2pdf.py                                        # Dual-column NCERT HTML-to-PDF compiler (via Edge/Chromium)
└── examples/
    ├── indo_gangetic_brahmaputra_plains_geography.md    # India Case 1 macro plain dossier (137 KB)
    ├── indo_gangetic_brahmaputra_plains_geography.pdf   # 47-page NCERT two-column PDF with full-page map plates
    ├── sichuan_basin_geography.md                       # China Case 1 tectonic basin dossier (93 KB)
    ├── sichuan_basin_geography.pdf                      # 31-page NCERT two-column PDF with full-page map plates
    ├── us_west_geography.md                             # USA Case 2 mega-region dossier across 7 sub-zones (107 KB)
    └── us_west_geography.pdf                            # 35-page NCERT two-column PDF with 14 verified map plates
```

*(Note: Source `maps/` image folders used during local compilation are excluded from version control; all PDF examples embed the full-resolution plates directly.)*

## Rendering Dossiers to PDF (`scripts/md2pdf.py`)

Requires Python 3.9+ and Microsoft Edge (or Chromium) installed locally:

```bash
python scripts/md2pdf.py examples/us_west_geography.md us_west_geography.pdf \
  --title "The West Region of the United States — Unabridged Graduate Regional Geography Dossier" \
  --header "WEST REGION OF THE UNITED STATES"
```

## Installation

```bash
# Universal skills CLI
npx skills add RiturajSingh2004/skills --skill regional-geography-mastery

# Or clone directly into Google Antigravity global skills
git clone https://github.com/RiturajSingh2004/skills.git ~/.gemini/config/plugins/rituraj-skills
```
