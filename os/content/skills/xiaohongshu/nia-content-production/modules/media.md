# Media Routing Module

## Three Series, Six Editing Routes

Prohibit making all series PPT-style explanations. Production method matches content type.

## Series Definitions

### 1. AI 冲浪速报 (News Brief)

**Positioning**: Tech news, information judgment, new user reach

**Duration**: 30-60 seconds

**Content Structure**:
- What happened
- Why it matters to audience
- My judgment

**Default Production** (Route A):
- Real person narration
- Official news images
- Product update screenshots
- Dynamic subtitles
- Brief data inserts
- Lightweight animation when necessary

**Full HTML is not the default**; explicit requests and short HTML inserts remain allowed. Cannot become news recap or multiple unrelated hot topics.

### 2. 文科生拆AI (Technical Deep-Dive)

**Positioning**: Deep technical interpretation, model evaluation, AI product method, professional mindset

**Duration**: 90-180 seconds (complex topics 4-6 minutes, as argument requires)

**Suitable Topics**:
- Frontier Model Evaluation
- Agent Harness
- Model selection
- Benchmark construction
- AI reliability
- Context Engineering
- AI product design
- Multimodal capability
- Inference cost vs quality trade-offs

**Default Production** (Routes B/C/D):

Route B (Evidence-Heavy):
- Real person narration
- Original paper figures
- Original product screenshots
- Actual experiment recordings
- Dynamic mechanism diagrams
- Editorial data visualization

Route C (HTML-Enhanced):
- Route B elements
- Horizontal HTML when logic complexity requires visual aid
- HTML is tool, not mandatory format

Route D (Comparative):
- Side-by-side comparisons
- Before/after demonstrations
- Multi-model/method comparison tables
- Experiment result visualization

### 3. Build in Public

**Positioning**: Real creation process, project documentary, personal brand and business trust

**Duration**: 120-240 seconds (adjust per project needs)

**Content**:
- Problem I'm solving
- Why building this product
- Real build process
- Failures encountered
- Product and technical trade-offs
- Final real results
- Cost and experience review

**Default Production** (Routes E/F):

Route E (Documentary):
- Real footage
- Workspace and desk photography
- Actual development recordings
- Product demo
- Documentary-style editing
- Personal voiceover
- Handwritten annotations when necessary

Route F (Demo-First):
- Finished product demonstration
- Quick build process highlights
- Key decision explanations
- Results showcase
- Repository/download links

**Priority**: Show real product, not explanatory HTML of what was built.

## Routing Logic

```python
def route_media(series: str, content_type: str, available_assets: dict) -> str:
    """
    Returns editing route based on series and content.

    series: "速报" | "拆AI" | "Build"
    content_type: "news" | "mechanism" | "comparison" | "demo" | etc
    available_assets: {"footage": bool, "html": bool, "recordings": bool, ...}
    """

    if series == "速报":
        return "RouteA_News"

    elif series == "拆AI":
        if content_type == "comparison" or "before_after" in available_assets:
            return "RouteD_Comparative"
        elif available_assets.get("html") and complexity_requires_html(content):
            return "RouteC_HTML_Enhanced"
        else:
            return "RouteB_Evidence_Heavy"

    elif series == "Build":
        if available_assets.get("demo") and demo_quality_sufficient(assets):
            return "RouteF_Demo_First"
        else:
            return "RouteE_Documentary"

    return "RouteB_Evidence_Heavy"  # safe default
```

## Route Specifications

### Route A: News Brief

**Input Requirements**:
- Official announcement/news
- Product screenshots
- Complete narration script 30-60s

**Production Steps**:
1. Record narration
2. Collect official images/screenshots
3. Add dynamic subtitles
4. Brief data visualization if needed
5. Use HTML only when the user requests it or a specific insert needs it

**Output**: 30-60s vertical video, narration + images + subtitles

### Route B: Evidence-Heavy

**Input Requirements**:
- Complete narration script 90-180s
- Original paper figures
- Product screenshots
- Experiment recordings

**Production Steps**:
1. Record narration
2. Collect evidence assets (papers, screenshots, recordings)
3. Create mechanism diagrams if needed
4. Editorial data visualization
5. Dynamic subtitles
6. No HTML unless complex logic requires

**Output**: 90-180s vertical video, narration + evidence + diagrams + subtitles

### Route C: HTML-Enhanced

**Input Requirements**:
- Complete narration script 90-180s
- Evidence assets (as Route B)
- Identified complex logic sections requiring visual aid

**Production Steps**:
1. Record narration
2. 根据发布媒介制作：图文1080×1440静态画面，视频1080×1920插片；1440×900横版仅用于显式研究/档案源，不直接缩小放入竖屏。
3. Screen record HTML pages
4. Collect other evidence assets
5. Edit: narration + HTML recordings + evidence + subtitles

**Output**: 90-180s (or 4-6min) vertical video, narration + HTML segments + evidence + subtitles

**Note**: HTML segments are localized to complex logic sections, not entire video.

### Route D: Comparative

**Input Requirements**:
- Complete narration script
- Side-by-side comparison assets:
  - Before/after screenshots
  - Multi-model outputs
  - Experiment results matrix

**Production Steps**:
1. Record narration
2. Create comparison visualizations (side-by-side, tables, charts)
3. Highlight differences
4. Add dynamic subtitles
5. HTML only if comparison matrix too complex for single screen

**Output**: 90-180s vertical video, narration + comparison visualizations + subtitles

### Route E: Documentary

**Input Requirements**:
- Real footage (workspace, build process)
- Development recordings
- Product demo
- Voiceover script 120-240s

**Production Steps**:
1. Record voiceover
2. Edit footage: workspace shots + dev recordings + demo
3. Documentary-style pacing (allow breathing room)
4. Handwritten annotations for key points
5. Subtle subtitles (not competing with visuals)

**Output**: 120-240s vertical video, documentary-style, real footage + voiceover + annotations

### Route F: Demo-First

**Input Requirements**:
- Polished product demo
- Quick build highlights
- Results showcase
- Voiceover script 120-240s

**Production Steps**:
1. Record voiceover
2. Screen record product demo
3. Brief build process highlights (not full documentary)
4. Focus on results and decisions
5. Clear call-to-action (repo link, etc)

**Output**: 120-240s vertical video, demo-focused, quick build context + results

## Asset Requirements by Route

| Route | Narration | Footage | HTML | Paper Figures | Screenshots | Recordings | Demo |
|-------|-----------|---------|------|---------------|-------------|------------|------|
| A     | Required  | No      | No   | Optional      | Required    | No         | No   |
| B     | Required  | No      | No   | Required      | Required    | Optional   | No   |
| C     | Required  | No      | Yes  | Required      | Required    | Optional   | No   |
| D     | Required  | No      | Optional | Optional   | Required    | Optional   | No   |
| E     | Required  | Required| No   | No            | Optional    | Required   | Required |
| F     | Required  | Optional| No   | No            | Optional    | Optional   | Required |

## Common Editing Standards (All Routes)

### Technical Specs

- Output: 1080×1920 vertical
- Subtitles: Max 2 lines, avoid platform UI overlap
- Audio: -16 to -14 LUFS, true peak ≤-1dBTP (reference, adjust per platform/result)
- Font size: Test on actual phone preview

### Aesthetic Principles

- Real person presence
- Natural light
- Breathing space
- Restrained motion
- Clear dynamic subtitles
- Meaningful camera changes
- Real operation process
- Progress bars when necessary
- Chapter transitions
- Zoom into data/product details

**Prohibit**:
- Constant fast cuts
- Overuse of sound effects, push/pull, flashy motion
- Front 10 seconds with no information
- "Quiet premium" misunderstood as front 3 seconds with no information

**Front 3 seconds must**: Establish specific problem, benefit, or cognitive contrast quickly.

### Horizontal HTML in Vertical Video

Do not shrink horizontal HTML into vertical video directly.

Options:
- Localized crop with re-layout
- Independent dynamic insert
- Record horizontal, extract key sections with zoom/pan

Narration preserves natural pauses. No meaning-altering cuts in rough edit.

### Audio Validation

- Voice clarity
- Audio-visual sync
- Background music
- Volume consistency
- Sudden noise check
- License status

## Edit Plan Structure

```json
{
  "series": "拆AI",
  "route": "RouteC_HTML_Enhanced",
  "duration": 180,
  "shots": [
    {
      "index": 1,
      "time_in": 0,
      "time_out": 5,
      "narration": "为什么最强 AI 也会做错简单题？",
      "asset_source": "narration_01.mp3",
      "asset_in": 0,
      "asset_out": 5,
      "visual": "html_page_01_recording.mp4",
      "visual_type": "html_recording",
      "purpose": "opening_question",
      "crop": "vertical_1080x1920",
      "evidence_id": null,
      "subtitle": "为什么最强 AI 也会做错简单题？",
      "motion": "fade_in",
      "audio": "narration_01.mp3"
    }
  ],
  "assets": [
    {"path": "narration_01.mp3", "type": "audio", "verified": true},
    {"path": "html_page_01_recording.mp4", "type": "video", "verified": true}
  ]
}
```

Every shot records:
- Time in/out
- Narration text
- Asset source, in/out points
- Shot purpose
- Evidence ID if applicable
- Subtitle
- Motion/transition
- Usage reason

Final deliverables: actual video, subtitle file, necessary asset library, editable project (if tool supports).

If tool doesn't support editable export, state clearly and provide viable alternative deliverable.
