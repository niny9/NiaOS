# Design Adapter

## Purpose

Routes to appropriate design engines based on topic, series, complexity. Preserves editorial content decisions.

## Installed Design Skills (External)

These require separate installation. Adapter provides discovery and routing, not installation.

### Primary Engines

1. **huashu-design**
   - Repository: https://github.com/alchaincyf/huashu-design
   - Use for: Complex depth topics, multiple design philosophy exploration
   - Strengths: Art direction, design philosophy choice, high-quality HTML, information graphics

2. **frontend-slides**
   - Repository: https://github.com/zarazhangrui/frontend-slides
   - Use for: High-quality web presentations, single-file HTML, dynamic layout
   - Strengths: Presentation rhythm control, clean web aesthetics

3. **guizang-ppt-skill**
   - Repository: https://github.com/op7418/guizang-ppt-skill
   - Use for: Editorial magazine style, Monocle-style editorial layout
   - Strengths: Swiss grid, opinion and research visual narrative

### Quality Control

4. **Taste Skill**
   - Repository: https://github.com/Leonxlnx/taste-skill
   - Classics: https://github.com/Leonxlnx/taste-skill-classics
   - Use for: Independent aesthetic review, eliminating AI template design
   - Focus: high-end-visual-design, minimalist-ui, design-taste-frontend

### Lightweight

5. **answer-me-with-html**
   - Repository: https://github.com/QingYunA/answer-me-with-html
   - Use for: Lightweight technical concept visualization, data charts, brief mechanism explanation

6. **Anthropic frontend-design**
   - Repository: https://github.com/anthropics/skills (frontend-design)
   - Use for: Independent art direction per topic, avoiding AI default templates

### Reference Library

7. **Awesome DESIGN.md**
   - Repository: https://github.com/VoltAgent/awesome-design-md
   - Use for: Mature brand visual reference (WIRED, Notion, Linear, Vercel, Mistral AI)
   - Do not directly copy entire brand systems

## Discovery Logic

```python
import os
from pathlib import Path
from typing import Optional, Dict

def discover_design_skill(skill_name: str) -> Optional[Dict[str, str]]:
    """
    Discover installed design skill by searching common locations.

    Returns dict with 'path' and 'skill_md' if found, None otherwise.
    """

    search_paths = [
        Path.home() / "NiaOS" / "os" / "content" / "skills" / skill_name,
        Path.home() / ".nia" / "skills" / skill_name,
        Path.cwd() / "external" / skill_name,
        Path(os.environ.get("NIA_SKILLS_DIR", "")) / skill_name if os.environ.get("NIA_SKILLS_DIR") else None,
    ]

    for path in search_paths:
        if path and path.exists():
            skill_md = path / "SKILL.md"
            if skill_md.exists():
                return {
                    "path": str(path.resolve()),
                    "skill_md": str(skill_md.resolve())
                }

    return None

def route_design_engine(topic: str, series: str, complexity: str, available_engines: list, explicit_html: bool = False) -> str:
    """
    Route to appropriate design engine.

    topic: Research topic/domain
    series: "速报" | "拆AI" | "Build"
    complexity: "simple" | "medium" | "complex"
    available_engines: List of discovered engine names

    Returns recommended engine name.
    """

    # 速报: Usually no HTML
    if series == "速报" and not explicit_html:
        return None

    # Build: Usually show real product, not explanatory HTML
    if series == "Build" and not explicit_html:
        return None

    # 拆AI: Choose based on complexity and available engines
    if complexity == "simple" and "answer-me-with-html" in available_engines:
        return "answer-me-with-html"

    if complexity == "medium":
        if "frontend-slides" in available_engines:
            return "frontend-slides"
        elif "nia-xhs-interactive-html" in available_engines:
            return "nia-xhs-interactive-html"

    if complexity == "complex":
        # Prefer huashu for deep technical topics
        if "huashu-design" in available_engines:
            return "huashu-design"
        # Guizang for editorial/opinion pieces
        elif "guizang-ppt-skill" in available_engines and "opinion" in topic.lower():
            return "guizang-ppt-skill"
        elif "frontend-slides" in available_engines:
            return "frontend-slides"

    # Fallback to installed baseline
    if "nia-xhs-interactive-html" in available_engines:
        return "nia-xhs-interactive-html"

    return None
```

## Multi-Engine Comparison

For important pieces, actually generate 2-3 candidates:

1. Generate with engine A
2. Generate with engine B
3. Render both to images
4. Compare: visual focus, composition, type, image integration, narrative pacing, brand recognition, recording effect
5. Select best fit for this piece
6. Run Taste aesthetic review on selection

**Do not**:
- Describe three options in text without generating
- Skip render and comparison step
- Use design reference images as proof of HTML output

## Handoff Format

### From Editorial to Design

```json
{
  "content_contract": {
    "audience": "AI product managers evaluating frontier models",
    "problem": "When to change model vs. prompt vs. harness?",
    "promise": "Decision framework with cost/reliability trade-offs",
    "boundaries": "Applies to agentic tasks, not simple completions"
  },
  "complete_script": "[Full narration text with page breaks marked]",
  "page_breaks": [
    {"page": 1, "purpose": "Opening question", "narration": "...", "evidence": []},
    {"page": 2, "purpose": "Context", "narration": "...", "evidence": ["hfe_paper_fig1"]}
  ],
  "evidence_assets": [
    {"id": "hfe_paper_fig1", "path": "evidence/hfe_fig1.png", "source": "DeepMind HFE paper", "caption": "Pass rates by subject"}
  ],
  "visual_emphasis": [
    "Page 3: Side-by-side model comparison is key visual",
    "Page 5: Cost breakdown should be scannable"
  ],
  "series": "拆AI",
  "complexity": "complex"
}
```

### From Design to Production

```json
{
  "html_path": "output/hfe-eval.html",
  "preview_images": [
    "output/previews/page_01.png",
    "output/previews/page_02.png"
  ],
  "asset_manifest": [
    {"path": "assets/hfe_fig1.png", "verified": true, "source": "evidence/hfe_fig1.png"},
    {"path": "assets/comparison.png", "verified": true, "source": "generated"}
  ],
  "page_order": ["opening", "context", "mechanism", "comparison", "decision", "action"],
  "missing_evidence": [],
  "design_engine": "huashu-design",
  "aesthetic_review": "passed",
  "browser_check": {
    "1440x900": "passed",
    "1280x800": "passed",
    "overflow": "none",
    "image_load": "all_verified",
    "font_load": "verified"
  }
}
```

## Integration Notes

- Design adapter does NOT install external skills. User installs separately.
- Discovery checks standard locations, reports found/not found honestly
- If requested engine not available, reports limitation and suggests fallback
- Does not fake successful generation without actual render
- Browser validation required before marking design complete
- Missing core evidence blocks design completion (cannot fake with placeholders)
