#!/usr/bin/env python3
"""
doctor.py — Environment & Skill Integrity Diagnostics for system-architecture-diagrams
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def run_doctor() -> dict:
    required_files = [
        "SKILL.md",
        "README.md",
        "references/style-recipes.md",
        "references/repository-authoring.md",
        "scripts/diagram_kit.py",
        "scripts/auto_layout.py",
        "scripts/layout_validator.py",
        "scripts/render_spec.py",
        "scripts/install_skill.py",
        "examples/01_zoned_cards.py",
        "examples/02_cloud_icons.py",
        "examples/03_bytebytego_flow.py",
        "examples/04_blueprint_poster.py",
        "examples/05_sequence_diagram.py",
        "examples/06_dataflow_pipeline.py",
        "examples/07_erd_schema.py",
        "examples/spec_rag_platform.json",
        "examples/spec_zero_coord_pr_diff.json",
    ]
    missing_files = [f for f in required_files if not os.path.exists(os.path.join(ROOT, f))]

    has_matplotlib = check_module("matplotlib")
    has_numpy = check_module("numpy")
    has_diagrams = check_module("diagrams")
    has_dot = shutil.which("dot") is not None

    ok = has_matplotlib and has_numpy and not missing_files
    return {
        "ok": ok,
        "python": sys.version.split()[0],
        "skill_root": ROOT,
        "dependencies": {
            "matplotlib": has_matplotlib,
            "numpy": has_numpy,
            "diagrams_optional": has_diagrams,
            "graphviz_dot_optional": has_dot,
        },
        "missing_files": missing_files,
        "capabilities": {
            "png_300dpi": has_matplotlib and has_numpy,
            "svg_vector": has_matplotlib and has_numpy,
            "interactive_html": has_matplotlib and has_numpy,
            "clickable_svg_paths": has_matplotlib and has_numpy,
            "auto_layout": True,
            "git_diff_overlay": True,
            "layout_validator": True,
            "native_mingrammer_diagrams": has_diagrams and has_dot,
        },
    }


def main() -> int:
    report = run_doctor()
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
