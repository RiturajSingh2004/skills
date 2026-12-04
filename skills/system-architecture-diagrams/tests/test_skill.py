"""
Automated test suite for the system-architecture-diagrams skill (v2.1).

Tests:
1. doctor.py diagnostics (including auto_layout, clickable_svg_paths, git_diff_overlay)
2. LayoutValidator collision, out-of-bounds, zone-pill intersection, and clean-spec checks
3. Pure-Python Auto-Layout on zero-coordinate specs across all 3 modes (bands, lr, tb)
4. Semantic SVG IDs (`id="node-..."`, `id="edge-..."`) & click-to-highlight JS in Interactive HTML
5. Git PR Diff overlay (`diff_map` + real `git` repo `--highlight-diff`)
6. New diagram examples: Sequence (05), Data-Flow Pipeline (06), ERD Schema (07)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "examples"))

from auto_layout import compute_auto_layout, needs_auto_layout
from doctor import run_doctor
from layout_validator import LayoutValidator
from render_spec import collect_git_diff_map, parse_changed_files_arg, render_spec


class TestSystemArchitectureDiagramsSkill(unittest.TestCase):
    def test_doctor_passes(self):
        report = run_doctor()
        self.assertTrue(report["ok"], f"Doctor failed: {report}")
        self.assertEqual(report["missing_files"], [])
        self.assertTrue(report["capabilities"]["auto_layout"])
        self.assertTrue(report["capabilities"]["clickable_svg_paths"])
        self.assertTrue(report["capabilities"]["git_diff_overlay"])

    def test_layout_validator_catches_errors(self):
        v = LayoutValidator(canvas_w=10.0, canvas_h=6.0)
        v.add_zone("z1", 0.5, 0.5, 4.0, 4.0, title="Zone One")
        v.add_node("n1", 1.0, 1.0, 2.0, 1.5, title="Node 1", zone="z1")
        v.add_node("n2", 2.0, 1.5, 2.0, 1.5, title="Node 2", zone="z1")
        v.add_node("n3", 9.0, 1.0, 2.5, 1.0, title="Overflow Node")
        v.add_edge("n1", "n3", points=[(1.5, 2.5), (1.5, 5.2), (9.5, 5.2)])
        rep = v.validate()
        self.assertFalse(rep.ok)
        codes = {e["code"] for e in rep.errors}
        self.assertIn("NODE_OVERLAP", codes)
        self.assertIn("OUT_OF_BOUNDS", codes)
        self.assertIn("ARROW_HITS_ZONE_PILL", codes)

    def test_zero_coordinate_auto_layout_all_modes(self):
        spec_path = os.path.join(ROOT, "examples", "spec_zero_coord_pr_diff.json")
        with open(spec_path, "r", encoding="utf-8") as fh:
            raw_spec = json.load(fh)

        self.assertTrue(needs_auto_layout(raw_spec))
        for mode in ("bands", "lr", "tb"):
            s = dict(raw_spec, layout=mode)
            laid_out = compute_auto_layout(s)
            self.assertFalse(needs_auto_layout(laid_out))
            rep = LayoutValidator.from_spec(laid_out).validate()
            self.assertTrue(rep.ok, f"Auto-layout mode={mode} failed validation: {rep.errors}")

    def test_clickable_svg_and_pr_diff_overlay(self):
        spec_path = os.path.join(ROOT, "examples", "spec_zero_coord_pr_diff.json")
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)

        diff_map = parse_changed_files_arg(
            "ml/fraud_gnn_scorer.py:added,services/payment_orchestrator.py:modified,compliance/legacy_screener.py:deleted"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            png_out = os.path.join(tmpdir, "pr.png")
            svg_out = os.path.join(tmpdir, "pr.svg")
            html_out = os.path.join(tmpdir, "pr.html")
            res = render_spec(spec, out_png=png_out, out_svg=svg_out, out_html=html_out, diff_map=diff_map)

            self.assertTrue(res["auto_layout_applied"])
            self.assertEqual(res["diff_nodes_highlighted"], 3)
            self.assertTrue(res["validation"]["ok"])

            with open(svg_out, "r", encoding="utf-8") as sf:
                svg_txt = sf.read()
            # Verify Matplotlib set_gid wrote semantic node and edge IDs directly into SVG
            self.assertIn('id="node-pay_orch"', svg_txt)
            self.assertIn('id="node-fraud_ml"', svg_txt)
            self.assertIn('id="edge-0-checkout_ui-auth_gw"', svg_txt)

            with open(html_out, "r", encoding="utf-8") as hf:
                html_txt = hf.read()
            self.assertIn("focusNode(", html_txt)
            self.assertIn("toggleDiffOnly()", html_txt)
            self.assertIn("diff-added", html_txt)
            self.assertIn("diff-modified", html_txt)
            self.assertIn("diff-deleted", html_txt)

    def test_git_diff_collector_on_temp_repo(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "t@t.com"], cwd=tmpdir, check=True)
            subprocess.run(["git", "config", "user.name", "T"], cwd=tmpdir, check=True)
            os.makedirs(os.path.join(tmpdir, "svc"), exist_ok=True)
            a_file = os.path.join(tmpdir, "svc", "a.py")
            b_file = os.path.join(tmpdir, "svc", "b.py")
            with open(a_file, "w", encoding="utf-8") as fh:
                fh.write("x = 1\n")
            with open(b_file, "w", encoding="utf-8") as fh:
                fh.write("y = 1\n")
            subprocess.run(["git", "add", "-A"], cwd=tmpdir, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=tmpdir, check=True, capture_output=True)

            # Modify a.py, delete b.py, add c.py
            with open(a_file, "w", encoding="utf-8") as fh:
                fh.write("x = 2\n")
            os.remove(b_file)
            with open(os.path.join(tmpdir, "svc", "c.py"), "w", encoding="utf-8") as fh:
                fh.write("z = 3\n")

            wt_map = collect_git_diff_map("WORKTREE", repo_dir=tmpdir)
            self.assertEqual(wt_map.get("svc/a.py"), "modified")
            self.assertEqual(wt_map.get("svc/b.py"), "deleted")
            self.assertEqual(wt_map.get("svc/c.py"), "added")

    def test_spec_rag_platform_validates_and_renders_all_formats(self):
        spec_path = os.path.join(ROOT, "examples", "spec_rag_platform.json")
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)

        with tempfile.TemporaryDirectory() as tmpdir:
            png_out = os.path.join(tmpdir, "rag.png")
            svg_out = os.path.join(tmpdir, "rag.svg")
            html_out = os.path.join(tmpdir, "rag.html")
            res = render_spec(spec, out_png=png_out, out_svg=svg_out, out_html=html_out)
            self.assertTrue(res["validation"]["ok"])
            self.assertTrue(os.path.exists(png_out) and os.path.getsize(png_out) > 10_000)

    def test_new_diagram_type_generators(self):
        import importlib

        with tempfile.TemporaryDirectory() as tmpdir:
            for mod_name in ("05_sequence_diagram", "06_dataflow_pipeline", "07_erd_schema"):
                mod = importlib.import_module(mod_name)
                out_png = os.path.join(tmpdir, f"{mod_name}.png")
                mod.generate(out_png)
                self.assertTrue(os.path.exists(out_png) and os.path.getsize(out_png) > 10_000)


if __name__ == "__main__":
    unittest.main()
