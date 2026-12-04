"""
Automated test suite for the system-architecture-diagrams skill (v2.0).

Tests:
1. doctor.py diagnostics
2. LayoutValidator collision, out-of-bounds, zone-pill intersection, and clean-spec checks
3. Declarative JSON spec rendering to 300-DPI PNG, SVG, and Interactive HTML
4. New diagram examples: Sequence (05), Data-Flow Pipeline (06), ERD Schema (07)
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "examples"))

from doctor import run_doctor
from layout_validator import LayoutValidator
from render_spec import render_spec


class TestSystemArchitectureDiagramsSkill(unittest.TestCase):
    def test_doctor_passes(self):
        report = run_doctor()
        self.assertTrue(report["ok"], f"Doctor failed: {report}")
        self.assertEqual(report["missing_files"], [])
        self.assertTrue(report["capabilities"]["interactive_html"])

    def test_layout_validator_catches_errors(self):
        v = LayoutValidator(canvas_w=10.0, canvas_h=6.0)
        v.add_zone("z1", 0.5, 0.5, 4.0, 4.0, title="Zone One")
        # Overlapping nodes + out-of-bounds node + arrow hitting zone pill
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

    def test_spec_rag_platform_validates_and_renders_all_formats(self):
        spec_path = os.path.join(ROOT, "examples", "spec_rag_platform.json")
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)

        with tempfile.TemporaryDirectory() as tmpdir:
            png_out = os.path.join(tmpdir, "rag.png")
            svg_out = os.path.join(tmpdir, "rag.svg")
            html_out = os.path.join(tmpdir, "rag.html")
            res = render_spec(spec, out_png=png_out, out_svg=svg_out, out_html=html_out)

            self.assertTrue(res["validation"]["ok"], f"Spec validation errors: {res['validation']['errors']}")
            self.assertTrue(os.path.exists(png_out) and os.path.getsize(png_out) > 10_000)
            self.assertTrue(os.path.exists(svg_out) and os.path.getsize(svg_out) > 5_000)
            self.assertTrue(os.path.exists(html_out) and os.path.getsize(html_out) > 10_000)
            with open(html_out, "r", encoding="utf-8") as hf:
                html_txt = hf.read()
            self.assertIn("<svg", html_txt)
            self.assertIn("fin/orchestrator.py:_plan_execution", html_txt)
            self.assertIn("Layout Gate: PASS", html_txt)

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
