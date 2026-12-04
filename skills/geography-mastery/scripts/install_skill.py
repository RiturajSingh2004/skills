"""
install_skill.py — Cross-Agent Installer for `geography-mastery`

Installs this skill folder into global or workspace skill directories for:
  - Antigravity (AGY)      (.agents/skills/ or ~/.gemini/config/skills/)
  - Claude Code            (.claude/skills/ or ~/.claude/skills/)
  - OpenAI Codex CLI       (.agents/skills/ or ~/.codex/skills/)
  - OpenCode               (.opencode/skills/ or ~/.config/opencode/skills/)
  - GitHub Copilot / Code  (.github/skills/ or ~/.copilot/skills/)
  - Cursor                 (.cursor/skills/ or ~/.cursor/skills/)
  - DeepSeek / Generic     (appends skill pointer block to <workspace>/AGENTS.md)
"""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

SKILL_NAME = "geography-mastery"
SKILL_ROOT = Path(__file__).resolve().parent.parent

HARNESS_PATHS = {
    "antigravity": {
        "workspace": f".agents/skills/{SKILL_NAME}",
        "global": f"~/.gemini/config/skills/{SKILL_NAME}",
    },
    "claude": {
        "workspace": f".claude/skills/{SKILL_NAME}",
        "global": f"~/.claude/skills/{SKILL_NAME}",
    },
    "codex": {
        "workspace": f".agents/skills/{SKILL_NAME}",
        "global": f"~/.codex/skills/{SKILL_NAME}",
    },
    "opencode": {
        "workspace": f".opencode/skills/{SKILL_NAME}",
        "global": f"~/.config/opencode/skills/{SKILL_NAME}",
    },
    "copilot": {
        "workspace": f".github/skills/{SKILL_NAME}",
        "global": f"~/.copilot/skills/{SKILL_NAME}",
    },
    "cursor": {
        "workspace": f".cursor/skills/{SKILL_NAME}",
        "global": f"~/.cursor/skills/{SKILL_NAME}",
    },
}


def copy_skill_tree(dest: Path, include_examples: bool = False) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    patterns = ["__pycache__", "*.pyc", ".pytest_cache"]
    if not include_examples:
        patterns.append("examples")
    shutil.copytree(
        SKILL_ROOT,
        dest,
        ignore=shutil.ignore_patterns(*patterns),
    )


def update_agents_md(workspace: Path, skill_rel_path: str) -> bool:
    agents_md = workspace / "AGENTS.md"
    marker = f"<!-- skill:{SKILL_NAME} -->"
    block = (
        f"\n{marker}\n"
        f"## Skill: Geography Mastery\n"
        f"When asked to teach, research, or compile an exhaustive regional geography dossier "
        f"or overview for any country, state, province, river basin, plateau, or physiographic region, "
        f"read and follow `{skill_rel_path}/SKILL.md` (and use `{skill_rel_path}/scripts/md2pdf.py` "
        f"to render the sanitized NCERT-style two-column PDF with full-page map plates).\n"
        f"<!-- /skill:{SKILL_NAME} -->\n"
    )
    if agents_md.exists():
        existing = agents_md.read_text(encoding="utf-8")
        if marker in existing:
            return False
        agents_md.write_text(existing.rstrip() + "\n" + block, encoding="utf-8")
    else:
        agents_md.write_text("# Agent Instructions\n" + block, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Install geography-mastery across coding agents.")
    parser.add_argument("--list", action="store_true", help="List supported agent targets and paths")
    parser.add_argument("--scope", choices=["workspace", "global"], default="workspace")
    parser.add_argument(
        "--targets",
        default="all",
        help="Comma-separated list: all, antigravity, claude, codex, opencode, copilot, cursor, agents-md",
    )
    parser.add_argument("--workspace", default=os.getcwd(), help="Target workspace root when --scope=workspace")
    parser.add_argument(
        "--include-examples",
        action="store_true",
        help="Also copy bulky example PDFs and markdown dossiers (excluded by default)",
    )
    args = parser.parse_args()

    if args.list:
        print(f"Skill source: {SKILL_ROOT}\n")
        for name, cfg in HARNESS_PATHS.items():
            g_path = Path(cfg["global"]).expanduser()
            print(f"  {name:<13} | workspace: {cfg['workspace']:<46} | global: {g_path}")
        print("  agents-md     | appends pointer block to <workspace>/AGENTS.md (for DeepSeek/Aider/Cline)")
        return 0

    raw_targets = [t.strip().lower() for t in args.targets.split(",") if t.strip()]
    if "all" in raw_targets:
        selected = list(HARNESS_PATHS.keys()) + (["agents-md"] if args.scope == "workspace" else [])
    else:
        selected = raw_targets

    workspace_root = Path(args.workspace).resolve()
    installed_paths: set[Path] = set()

    for target in selected:
        if target == "agents-md":
            if args.scope != "workspace":
                print("[skip] agents-md only applies to --scope workspace")
                continue
            rel = f".agents/skills/{SKILL_NAME}"
            dest = workspace_root / rel
            if dest not in installed_paths:
                copy_skill_tree(dest, include_examples=args.include_examples)
                installed_paths.add(dest)
            changed = update_agents_md(workspace_root, rel)
            status = "updated" if changed else "already linked"
            print(f"[ok] agents-md ({status}) -> {workspace_root / 'AGENTS.md'}")
            continue

        if target not in HARNESS_PATHS:
            print(f"[warn] Unknown target '{target}' — skipping")
            continue

        if args.scope == "global":
            dest = Path(HARNESS_PATHS[target]["global"]).expanduser().resolve()
        else:
            dest = (workspace_root / HARNESS_PATHS[target]["workspace"]).resolve()

        if dest not in installed_paths:
            copy_skill_tree(dest, include_examples=args.include_examples)
            installed_paths.add(dest)
        print(f"[ok] {target:<12} ({args.scope}) -> {dest}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
