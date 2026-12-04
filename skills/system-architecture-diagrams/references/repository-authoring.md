# Repository Authoring & Source-Backed Grounding Contract

When generating a diagram for an **existing codebase** (rather than a conceptual design), follow this contract so every box and arrow reflects verified code rather than hallucinated services.

## 1. Trace Real Entrypoints Before Drawing
1. **Locate entrypoints** (`main.py`, `app.py`, `server.ts`, `cmd/`, `Dockerfile`, `docker-compose.yml`).
2. **Trace the primary request or data path** from ingress to storage/egress across actual imports and function calls.
3. **Distinguish core vs. optional/fallback components:**
   - Core active components → solid border (`dashed: false`).
   - Optional integrations, feature-flagged modules, or offline fallbacks → dashed border (`dashed: true`).

## 2. Attach `source_file` & `explanation` Metadata
When using declarative JSON specs (`scripts/render_spec.py`) or `export_interactive_html()`, attach two optional fields to every node:
- `source_file`: Exact relative path and symbol (e.g., `"fin/orchestrator.py:_plan_execution"`).
- `explanation`: 1–2 concise sentences explaining what the component actually does at runtime, including key conditions or error paths.

These fields remain cleanly outside the static 300-DPI PNG/SVG canvas (preserving visual clarity) while powering the **Semantic Inspector Sidebar** in the exported standalone Interactive HTML viewer.

## 3. Anti-Hallucination Checklist
- Never invent a message queue, Redis cache, or microservice that does not exist in `pyproject.toml`, `package.json`, `docker-compose.yml`, or source imports.
- Name conditional branches explicitly on arrows or `alt` frames (e.g., `"Cache Miss"`, `"LLM key unset -> fallback"`).
- Always run `python scripts/layout_validator.py <spec.json>` before rendering, and visually inspect the final `.png` before delivering to the user.
