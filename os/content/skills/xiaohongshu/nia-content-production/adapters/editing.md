# Editing Adapter

## Purpose

Route to appropriate video editing tools and workflows based on series, available assets, complexity.

## Installed Editing Tools (External)

These require separate installation and setup. Adapter provides discovery and routing, not installation.

### Video Editing

1. **ChatCut**
   - Integration with CapCut / 剪映 via chat interface
   - Use for: Automated timeline generation from script + asset manifest
   - Requires: Valid ChatCut setup and project access

2. **CapCut / 剪映**
   - Desktop application
   - Use for: Manual or semi-automated editing
   - Can import structured edit plans

3. **FFmpeg / FFprobe**
   - Command-line tools
   - Use for: Video validation, format conversion, basic operations
   - Required for release validation

### Audio

4. **Whisper**
   - Speech-to-text for transcription
   - Use for: Narration transcription, subtitle generation
   - Multiple size options (base/small/medium/large)

### Specialized

5. **HyperFrames**
   - Frame extraction and analysis
   - Use for: Identifying key frames, visual QA

## Discovery Logic

```python
import shutil
from pathlib import Path
from typing import Optional, Dict

def discover_editing_tools() -> Dict[str, Optional[str]]:
    """
    Discover available editing tools.

    Returns dict of tool_name -> path/command if available, None if not.
    """

    tools = {}

    # Command-line tools
    for tool in ["ffmpeg", "ffprobe", "whisper"]:
        tools[tool] = shutil.which(tool)

    # Application paths (platform-specific)
    # This is example logic; actual discovery varies by platform
    capcut_paths = [
        Path("/Applications/CapCut.app"),
        Path.home() / "Applications" / "CapCut.app",
        Path("C:/Program Files/CapCut/CapCut.exe"),
    ]

    for path in capcut_paths:
        if path.exists():
            tools["capcut"] = str(path)
            break
    else:
        tools["capcut"] = None

    # ChatCut availability depends on configuration, not just file existence
    # Cannot definitively check without attempting connection
    tools["chatcut"] = "unknown"  # Requires user confirmation

    return tools
```

## Routing Logic

See modules/media.md for route specifications (A-F).

```python
def route_editing_workflow(route: str, available_tools: dict) -> dict:
    """
    Determine editing workflow based on route and available tools.

    route: "RouteA_News" | "RouteB_Evidence_Heavy" | etc
    available_tools: Result from discover_editing_tools()

    Returns workflow specification.
    """

    workflow = {
        "route": route,
        "steps": [],
        "tools_required": [],
        "tools_missing": [],
        "can_proceed": True
    }

    # All routes need FFmpeg for validation
    if available_tools.get("ffmpeg"):
        workflow["tools_required"].append("ffmpeg")
    else:
        workflow["tools_missing"].append("ffmpeg")
        workflow["can_proceed"] = False

    # Route-specific requirements
    if route in ["RouteA_News", "RouteB_Evidence_Heavy", "RouteC_HTML_Enhanced", "RouteD_Comparative"]:
        # These routes primarily involve assembling recordings + narration
        workflow["steps"] = [
            "record_narration",
            "collect_visual_assets",
            "generate_edit_plan",
            "execute_edit",  # Manual or via ChatCut if available
            "validate_output"
        ]

        if available_tools.get("whisper"):
            workflow["steps"].insert(1, "transcribe_narration")

        if available_tools.get("chatcut") == "available":
            workflow["editing_mode"] = "automated"
        elif available_tools.get("capcut"):
            workflow["editing_mode"] = "manual_with_plan"
        else:
            workflow["editing_mode"] = "manual_external"

    elif route in ["RouteE_Documentary", "RouteF_Demo_First"]:
        # These routes involve more footage management
        workflow["steps"] = [
            "organize_footage",
            "record_voiceover",
            "rough_cut",
            "fine_cut",
            "color_grade_optional",
            "export",
            "validate_output"
        ]

        # These typically require manual editing or dedicated NLE
        if available_tools.get("capcut"):
            workflow["editing_mode"] = "manual_nle"
        else:
            workflow["editing_mode"] = "external_nle"

    return workflow
```

## Edit Plan Generation

Structured edit plan format (see modules/media.md for full schema):

```python
import json
from typing import List, Dict

def generate_edit_plan(
    series: str,
    route: str,
    narration_script: str,
    asset_manifest: List[Dict],
    duration_target: int
) -> Dict:
    """
    Generate structured edit plan.

    Returns edit plan dict (can serialize to JSON).
    """

    # Parse script into segments
    segments = parse_script_to_segments(narration_script)

    # Match segments to assets
    shots = []
    current_time = 0

    for idx, segment in enumerate(segments):
        # Determine appropriate visual asset for this segment
        asset = match_asset_to_segment(segment, asset_manifest)

        shot_duration = estimate_duration(segment["text"])

        shot = {
            "index": idx + 1,
            "time_in": current_time,
            "time_out": current_time + shot_duration,
            "narration": segment["text"],
            "asset_source": asset["path"] if asset else None,
            "asset_in": 0,  # Adjust if using subset of longer asset
            "asset_out": shot_duration,
            "visual_type": asset["type"] if asset else "placeholder",
            "purpose": segment["purpose"],
            "evidence_id": segment.get("evidence_id"),
            "subtitle": segment["text"],
            "motion": "cut",  # or "fade", "dissolve", etc based on purpose
            "audio": f"narration_{idx+1:02d}.mp3"
        }

        shots.append(shot)
        current_time += shot_duration

    edit_plan = {
        "series": series,
        "route": route,
        "duration": current_time,
        "shots": shots,
        "assets": asset_manifest
    }

    return edit_plan
```

## Validation

Before marking edit complete:

```python
import subprocess

def validate_video_output(video_path: str, edit_plan: dict) -> dict:
    """
    Validate rendered video against edit plan.

    Uses FFprobe to check technical properties.
    """

    validation = {
        "valid": True,
        "issues": []
    }

    # Check file exists
    if not Path(video_path).exists():
        validation["valid"] = False
        validation["issues"].append({"type": "missing_file", "detail": video_path})
        return validation

    # Probe video properties
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", video_path],
            capture_output=True,
            text=True,
            check=True
        )
        probe_data = json.loads(result.stdout)
    except Exception as e:
        validation["valid"] = False
        validation["issues"].append({"type": "probe_failed", "detail": str(e)})
        return validation

    # Validate resolution (should be 1080x1920 for vertical)
    video_stream = next((s for s in probe_data["streams"] if s["codec_type"] == "video"), None)
    if video_stream:
        width = int(video_stream.get("width", 0))
        height = int(video_stream.get("height", 0))

        if width != 1080 or height != 1920:
            validation["issues"].append({
                "type": "resolution_mismatch",
                "expected": "1080x1920",
                "actual": f"{width}x{height}"
            })

    # Validate duration (should match edit plan within tolerance)
    actual_duration = float(probe_data["format"].get("duration", 0))
    expected_duration = edit_plan["duration"]

    if abs(actual_duration - expected_duration) > 2.0:  # 2 second tolerance
        validation["issues"].append({
            "type": "duration_mismatch",
            "expected": expected_duration,
            "actual": actual_duration
        })

    # Check audio stream exists
    audio_stream = next((s for s in probe_data["streams"] if s["codec_type"] == "audio"), None)
    if not audio_stream:
        validation["valid"] = False
        validation["issues"].append({"type": "missing_audio"})

    if validation["issues"]:
        validation["valid"] = False

    return validation
```

## Asset Verification

```python
def verify_assets(asset_manifest: List[Dict]) -> dict:
    """
    Verify all assets in manifest exist and are readable.

    Returns verification report.
    """

    report = {
        "all_verified": True,
        "assets": []
    }

    for asset in asset_manifest:
        asset_report = {
            "path": asset["path"],
            "type": asset["type"],
            "exists": False,
            "readable": False,
            "issue": None
        }

        path = Path(asset["path"])

        if not path.exists():
            asset_report["issue"] = "file_not_found"
            report["all_verified"] = False
        elif not path.is_file():
            asset_report["issue"] = "not_a_file"
            report["all_verified"] = False
        else:
            asset_report["exists"] = True

            # Try to read first few bytes
            try:
                with open(path, "rb") as f:
                    f.read(1024)
                asset_report["readable"] = True
            except Exception as e:
                asset_report["issue"] = f"not_readable: {str(e)}"
                report["all_verified"] = False

        report["assets"].append(asset_report)

    return report
```

## Integration Notes

- Editing adapter does NOT install external tools. User installs separately.
- Discovery checks for tools, reports found/not found honestly
- If required tool missing, reports limitation and suggests manual workflow
- Edit plan generation does not execute editing. It produces structured plan for editor (human or automated).
- Validation uses FFprobe (required). Cannot validate without it.
- ChatCut integration requires user confirmation of setup. Do not assume available.
- For manual editing workflows, provide structured plan and clear handoff instructions
