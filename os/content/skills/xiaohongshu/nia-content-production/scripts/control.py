#!/usr/bin/env python3
"""NIA Content Production Control Script

Unified CLI for research, editorial, media routing, release validation.
"""

import argparse
import importlib.util
import json
import sys
import math
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from urllib.parse import urlsplit


def surf_identity(review=False, directory=None):
    """Resolve only the local, hash-bound NeoOS 2 PNG. A study cannot become release art."""
    directory = Path(directory) if directory else Path.home() / 'content-os/data/editorial/neoos'
    policy = {"spec": "accounts/nia-ai/ip/README.md", "release_approved": False,
              "version": "2.0", "asset_status": "reference_missing"}
    for state in (("approved", "candidate") if review else ("approved",)):
        manifest = directory / (state + ".json")
        if not manifest.exists():
            continue
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        png = directory / (state + ".png")
        raw = png.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if (png.is_symlink() or not raw.startswith(b'\x89PNG\r\n\x1a\n')
                or meta.get("version") != policy["version"] or meta.get("sha256") != digest
                or meta.get("state") != state or meta.get("owner_approved") is not (state == "approved")):
            raise ValueError("NeoOS asset does not match the registered identity")
        return {**policy, "asset_status": state, "asset_sha256": digest}, png
    return policy, None


def resolve_path(path_str: str, base: Optional[Path] = None) -> Path:
    """Resolve path safely, prevent traversal attacks."""
    path_obj = Path(path_str)

    if ".." in path_obj.parts:
        raise ValueError(f"Path traversal not allowed: {path_str}")

    if base is not None:
        if path_obj.is_absolute():
            raise ValueError(f"Absolute path not allowed when base provided: {path_str}")
        resolved = (base / path_obj).resolve()
        try:
            resolved.relative_to(base.resolve())
        except ValueError:
            raise ValueError(f"Path escapes base directory: {path_str}")
        return resolved

    return Path(path_str).expanduser().resolve()


class EvidenceChecker:
    """Validate evidence manifest for publication requirements."""

    def __init__(self, manifest: Dict, manifest_path: Path):
        self.manifest = manifest
        self.manifest_dir = manifest_path.parent

        if "parent" in manifest:
            parent_path = resolve_path(manifest["parent"], self.manifest_dir)
            self.manifest_dir = parent_path.parent

    def check(self) -> Dict[str, Any]:
        """Validate all evidence entries."""
        evidence = self.manifest.get("evidence", [])

        if not evidence:
            return {"status": "FAIL", "detail": "No evidence provided"}

        errors = []
        try:
            from PIL import Image
            pillow_available = True
        except ImportError:
            pillow_available = False

        image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif"}
        has_images = any(
            Path(e.get("path", "")).suffix.lower() in image_extensions
            for e in evidence if "path" in e
        )

        for idx, item in enumerate(evidence):
            required_fields = ["id", "path", "source", "type", "provenance", "license", "sha256"]
            for field in required_fields:
                if field not in item or not item[field]:
                    errors.append(f"evidence[{idx}] missing or empty {field}")

            if "type" in item and item["type"] not in ["Evidence", "Context", "Mood"]:
                errors.append(f"evidence[{idx}] invalid type: {item['type']}")

            valid_provenance = ["screenshot", "original_figure", "photo", "generated"]
            if "provenance" in item and item["provenance"] not in valid_provenance:
                errors.append(f"evidence[{idx}] invalid provenance: {item['provenance']}")

            if item.get("provenance") == "generated" and item.get("type") == "Evidence":
                errors.append(f"evidence[{idx}] generated artwork cannot substantiate an actual experiment or scene")
            if item.get("provenance") == "generated":
                desc = str(item).lower()
                real_scene_indicators = ["experiment", "real scene", "actual", "laboratory"]
                if any(indicator in desc for indicator in real_scene_indicators):
                    errors.append(f"evidence[{idx}] generated content cannot be evidence of real scenes/experiments")

            if item.get("license") == "unknown":
                errors.append(f"evidence[{idx}] license unknown blocks publication")

            if "source" in item and item["source"]:
                parsed = urlsplit(item["source"])
                if parsed.scheme not in ["http", "https"]:
                    errors.append(f"evidence[{idx}] source must be http(s) URL")
                if parsed.username or parsed.password:
                    errors.append(f"evidence[{idx}] source URL contains credentials")
                if not parsed.hostname:
                    errors.append(f"evidence[{idx}] source URL missing hostname")

            if "path" not in item or not item["path"]:
                continue

            path_str = item["path"]
            try:
                resolved = resolve_path(path_str, self.manifest_dir)
            except ValueError as e:
                errors.append(f"evidence[{idx}] path error: {e}")
                continue

            if resolved.is_symlink():
                link_target = resolved.resolve()
                try:
                    link_target.relative_to(self.manifest_dir.resolve())
                except ValueError:
                    errors.append(f"evidence[{idx}] symlink points outside base: {path_str}")
                    continue

            if not resolved.is_file():
                errors.append(f"evidence[{idx}] path is not a file: {path_str}")
                continue

            if "sha256" in item and item["sha256"]:
                try:
                    actual_hash = self._compute_sha256(resolved)
                    if actual_hash != item["sha256"]:
                        errors.append(f"evidence[{idx}] SHA256 mismatch for {path_str}")
                except Exception as e:
                    errors.append(f"evidence[{idx}] failed to compute hash: {e}")

            if pillow_available and resolved.suffix.lower() in image_extensions:
                try:
                    with Image.open(resolved) as img:
                        img.load()
                except Exception as e:
                    errors.append(f"evidence[{idx}] image decode failed: {e}")

        if not pillow_available and has_images:
            return {
                "status": "UNVERIFIED",
                "detail": "Pillow not installed; images unverified"
            }

        if errors:
            return {"status": "FAIL", "detail": "; ".join(errors)}

        return {"status": "PASS", "detail": f"{len(evidence)} evidence items validated"}

    def _compute_sha256(self, path: Path) -> str:
        """Compute SHA256 hash of file."""
        sha256 = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()


class EditPlanChecker:
    """Validate edit plan structure and timeline consistency."""

    def __init__(self, manifest: Dict):
        self.manifest = manifest

    def check(self) -> Dict[str, Any]:
        """Validate edit plan against requirements."""
        plan = self.manifest.get("edit_plan")
        if not plan:
            return {"status": "FAIL", "detail": "No edit_plan found"}

        errors = []

        canvas = plan.get("canvas", {})
        for field in ["width", "height", "fps"]:
            val = canvas.get(field)
            if not isinstance(val, (int, float)):
                errors.append(f"canvas.{field} must be numeric, got {type(val).__name__}")
            elif isinstance(val, bool):
                errors.append(f"canvas.{field} cannot be boolean")
            elif not math.isfinite(val):
                errors.append(f"canvas.{field} must be finite")
            elif val <= 0:
                errors.append(f"canvas.{field} must be positive")

        shots = plan.get("shots", [])
        if not shots:
            errors.append("shots list is empty")
            return {"status": "FAIL", "detail": "; ".join(errors)}

        assets = self.manifest.get("assets", [])
        asset_map = {}
        for asset in assets:
            asset_id = asset.get("id")
            if asset_id:
                if asset_id in asset_map:
                    errors.append(f"duplicate asset id: {asset_id}")
                metadata = asset.get("metadata", {})
                duration = metadata.get("verified_duration")
                if not asset.get("path") or not isinstance(duration, (int, float)) or isinstance(duration, bool) or not math.isfinite(duration) or duration <= 0:
                    errors.append(f"asset {asset_id} requires path and finite positive verified_duration")
                asset_map[asset_id] = {
                    "path": asset.get("path"),
                    "duration": duration if isinstance(duration, (int, float)) else None
                }

        evidence_ids = {e.get("id") for e in self.manifest.get("evidence", []) if "id" in e}

        required_shot_fields = ["start", "end", "narration", "source", "purpose", "crop",
                                "evidence_ids", "subtitle", "motion", "audio", "reason"]

        prev_end = None
        seen_ids = set()

        for idx, shot in enumerate(shots):
            for field in required_shot_fields:
                if field not in shot:
                    errors.append(f"shot[{idx}] missing required field: {field}")

            shot_id = shot.get("id")
            if shot_id:
                if shot_id in seen_ids:
                    errors.append(f"shot[{idx}] duplicate id: {shot_id}")
                seen_ids.add(shot_id)

            for field in ["narration", "purpose", "reason", "subtitle", "crop", "motion", "audio"]:
                val = shot.get(field)
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"shot[{idx}] {field} must be nonempty string")

            for field in ["subtitle"]:
                val = shot.get(field)
                if val is not None and not isinstance(val, str):
                    errors.append(f"shot[{idx}] {field} must be string")

            for field in ["motion", "audio"]:
                val = shot.get(field)
                if val is not None:
                    if not isinstance(val, str):
                        errors.append(f"shot[{idx}] {field} must be string")
                    elif val and val.lower() != "none":
                        pass

            start = shot.get("start")
            end = shot.get("end")

            if not isinstance(start, (int, float)) or isinstance(start, bool):
                errors.append(f"shot[{idx}] start must be numeric")
            elif not math.isfinite(start):
                errors.append(f"shot[{idx}] start must be finite")
            elif start < 0:
                errors.append(f"shot[{idx}] start must be >= 0")

            if not isinstance(end, (int, float)) or isinstance(end, bool):
                errors.append(f"shot[{idx}] end must be numeric")
            elif not math.isfinite(end):
                errors.append(f"shot[{idx}] end must be finite")
            elif end <= 0:
                errors.append(f"shot[{idx}] end must be positive")

            if isinstance(start, (int, float)) and isinstance(end, (int, float)):
                if math.isfinite(start) and math.isfinite(end):
                    if end <= start:
                        errors.append(f"shot[{idx}] end must be > start")

                    if prev_end is not None:
                        if start < prev_end:
                            errors.append(f"shot[{idx}] overlaps previous shot")

                    prev_end = end

            source = shot.get("source")
            if isinstance(source, dict):
                for req_field in ["source_id", "source_in", "source_out"]:
                    if req_field not in source:
                        errors.append(f"shot[{idx}] source missing {req_field}")

                source_id = source.get("source_id")
                if not source_id:
                    errors.append(f"shot[{idx}] source_id is required")
                if source_id:
                    if source_id not in asset_map:
                        errors.append(f"shot[{idx}] source_id not in assets: {source_id}")
                    else:
                        asset_info = asset_map[source_id]
                        source_in = source.get("source_in")
                        source_out = source.get("source_out")

                        for field, val in [("source_in", source_in), ("source_out", source_out)]:
                            if val is not None:
                                if not isinstance(val, (int, float)) or isinstance(val, bool):
                                    errors.append(f"shot[{idx}] {field} must be numeric")
                                elif not math.isfinite(val):
                                    errors.append(f"shot[{idx}] {field} must be finite")
                                elif val < 0:
                                    errors.append(f"shot[{idx}] {field} must be >= 0")

                        if (isinstance(source_in, (int, float)) and isinstance(source_out, (int, float))
                            and math.isfinite(source_in) and math.isfinite(source_out)):
                            if source_out <= source_in:
                                errors.append(f"shot[{idx}] source_out must be > source_in")

                            asset_duration = asset_info["duration"]
                            if asset_duration is not None and math.isfinite(asset_duration):
                                if source_in < 0 or source_out > asset_duration:
                                    errors.append(f"shot[{idx}] source range outside asset duration")

                                source_range = source_out - source_in
                                if isinstance(start, (int, float)) and isinstance(end, (int, float)):
                                    shot_duration = end - start
                                    if shot_duration > source_range:
                                        errors.append(f"shot[{idx}] shot duration exceeds source range")

            else:
                errors.append(f"shot[{idx}] source must be an object")
            ev_ids = shot.get("evidence_ids")
            if isinstance(ev_ids, list):
                if not ev_ids:
                    errors.append(f"shot[{idx}] evidence_ids is empty list")
                for ev_id in ev_ids:
                    if ev_id not in evidence_ids:
                        errors.append(f"shot[{idx}] evidence_id not found: {ev_id}")
            elif ev_ids is not None:
                errors.append(f"shot[{idx}] evidence_ids must be list")

        if errors:
            return {"status": "FAIL", "detail": "; ".join(errors[:10])}

        return {"status": "PASS", "detail": f"{len(shots)} shots validated"}


class ReleaseChecker:
    """Validate review records; the CLI combines evidence and media gates."""

    def __init__(self, manifest: Dict, manifest_path: Path):
        self.manifest = manifest
        self.manifest_path = manifest_path
        self.manifest_dir = manifest_path.parent

    def check(self) -> Dict[str, Any]:
        """Validate release requirements."""
        scope = self.manifest.get("scope")
        if scope not in ["article", "video"]:
            return {"status": "FAIL", "detail": f"Invalid scope: {scope}"}

        reviews = self.manifest.get("reviews", {})
        required_checks = ["research", "narrative", "visual", "voice", "authenticity", "rights"]

        if scope == "video":
            required_checks.extend(["editing", "sync"])

        errors = []
        blocking = []

        generator = self.manifest.get("generator", "")
        if not isinstance(generator, str) or not generator.strip():
            errors.append("generator identity required")

        for check_name in required_checks:
            review = reviews.get(check_name)

            if not review:
                errors.append(f"{check_name}: missing review")
                blocking.append(check_name)
                continue

            status = review.get("status")
            if not status:
                errors.append(f"{check_name}: missing status")
                blocking.append(check_name)
                continue

            if status not in ["PASS", "FAIL", "UNVERIFIED", "N/A"]:
                errors.append(f"{check_name}: invalid status '{status}'")
                blocking.append(check_name)
                continue

            if status == "N/A":
                if check_name in ["editing", "sync"] and scope != "video":
                    continue
                else:
                    errors.append(f"{check_name}: N/A not allowed for required check")
                    blocking.append(check_name)
                    continue

            if status in ["FAIL", "UNVERIFIED"]:
                blocking.append(check_name)
                errors.append(f"{check_name}: {status}")

            reviewer = review.get("reviewer")
            if not reviewer or not str(reviewer).strip():
                errors.append(f"{check_name}: reviewer identity required")
            elif generator and str(reviewer).strip() == str(generator).strip():
                errors.append(f"{check_name}: reviewer cannot be same as generator")

            evidence_path = review.get("evidence")
            if evidence_path:
                try:
                    resolved = resolve_path(evidence_path, self.manifest_dir)
                    if not resolved.is_file():
                        errors.append(f"{check_name}: evidence file not found")
                except ValueError as e:
                    errors.append(f"{check_name}: evidence path error: {e}")
            else:
                errors.append(f"{check_name}: evidence path required")

        technical_gate_passed = not blocking and not errors

        human_conf = self.manifest.get("human_confirmation")
        publishable = False

        if technical_gate_passed:
            if human_conf and isinstance(human_conf, dict):
                if human_conf.get("confirmed") is True:
                    person = human_conf.get("person")
                    evidence_path = human_conf.get("evidence")

                    if person and str(person).strip():
                        if evidence_path:
                            try:
                                resolved = resolve_path(evidence_path, self.manifest_dir)
                                if resolved.is_file():
                                    publishable = True
                                else:
                                    errors.append("human_confirmation: evidence file not found")
                            except ValueError as e:
                                errors.append(f"human_confirmation: evidence path error: {e}")
                        else:
                            errors.append("human_confirmation: evidence required")
                    else:
                        errors.append("human_confirmation: person identity required")
            else:
                errors.append("human_confirmation: required dict with confirmed=True, person, evidence")

        return {
            "status": "PASS" if technical_gate_passed else "FAIL",
            "technical_gate_passed": technical_gate_passed,
            "publishable": publishable,
            "blocking_checks": blocking,
            "errors": errors,
            "detail": "; ".join(errors) if errors else "All checks passed",
            "note": "Cannot verify reviewer identity; self-report limitation documented"
        }


class DependencyInventory:
    """Track external dependencies without executing them."""

    def __init__(self):
        self.registry_root = Path(__file__).resolve().parents[3]
        catalog_path = self.registry_root / "catalog.json"
        self.catalog = (
            json.loads(catalog_path.read_text(encoding="utf-8"))
            if catalog_path.is_file() else {}
        )
        self.skills_dirs = [
            self.registry_root,
            Path.home() / ".codex" / "skills",
            Path.home() / ".codex" / "skills" / "external",
            Path.home() / ".agents" / "skills",
            Path.home() / ".claude" / "skills",
            Path.home() / ".codex" / "skills" / "video-use" / "skills",
            Path.home() / "NiaOS" / "os" / "content" / "skills",
            Path.home() / ".nia" / "skills",
            Path.cwd() / "external",
        ]

    def discover_skill(self, skill_name: str) -> Optional[Dict[str, str]]:
        """Discover installed skill in nested categories."""
        if skill_name == "chatcut" or skill_name.startswith("chatcut:"):
            base = self.registry_root.parent
            spec = importlib.util.spec_from_file_location("nia_registry", base / "scripts/skill_registry.py")
            router = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(router)
            registry = router.load_registry(base / "skill-registry.json")
            key = "chatcut:chatcut-plugin-basics" if skill_name == "chatcut" else skill_name
            if key in {s["id"] for s in registry["skills"]}:
                doc = router.resolve_skill(registry, key, base)["resolved_path"]
                if doc:
                    return self._skill_info(skill_name, Path(doc).parent)
            return {"name": skill_name, "path": "N/A", "discovered": "no"}
        entry = self.catalog.get(skill_name, {})
        if entry.get("kind") == "bundled":
            skill_path = self.registry_root / entry["path"]
            if skill_path.is_file():
                return self._skill_info(skill_name, skill_path.parent)
        for base in self.skills_dirs:
            direct = base / skill_name
            if direct.exists() and (direct / "SKILL.md").exists():
                return self._skill_info(skill_name, direct)

            if base.exists():
                for category in base.iterdir():
                    if category.is_dir():
                        nested = category / skill_name
                        if nested.exists() and (nested / "SKILL.md").exists():
                            return self._skill_info(skill_name, nested)

        return {"name": skill_name, "path": "N/A", "discovered": "no"}

    def _skill_info(self, name: str, path: Path) -> Dict[str, str]:
        return {
            "name": name,
            "path": str(path.resolve()),
            "discovered": "yes"
        }

    def get_git_info(self, path: Path) -> Dict[str, str]:
        """Get git info without shell injection."""
        if not path.exists() or not (path / ".git").exists():
            return {"git_sha": "N/A", "git_remote": "N/A"}

        sha = "N/A"
        remote = "N/A"

        try:
            result = subprocess.run(
                ["git", "-C", str(path), "rev-parse", "HEAD"],
                capture_output=True, text=True, timeout=5, check=False
            )
            if result.returncode == 0:
                sha = result.stdout.strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        try:
            result = subprocess.run(
                ["git", "-C", str(path), "remote", "get-url", "origin"],
                capture_output=True, text=True, timeout=5, check=False
            )
            if result.returncode == 0:
                raw_remote = result.stdout.strip()
                parsed = urlsplit(raw_remote)
                if parsed.username or parsed.password:
                    netloc = parsed.hostname or ""
                    if parsed.port:
                        netloc += f":{parsed.port}"
                    remote = f"{parsed.scheme}://{netloc}{parsed.path}"
                else:
                    remote = raw_remote
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return {"git_sha": sha, "git_remote": remote}

    def report(self) -> List[Dict[str, str]]:
        """Generate dependency inventory."""
        inventory = []
        for skill, entry in self.catalog.items():
            info = self.discover_skill(skill)
            entry_path = self.registry_root / entry["path"] if "path" in entry else None
            if entry["kind"] == "legacy" and entry_path.is_file():
                info = {"path": str(entry_path), "discovered": "yes"}
            path = Path(info["path"]) if info["discovered"] == "yes" else None
            git_info = self.get_git_info(path) if path else {"git_sha": "N/A", "git_remote": "N/A"}
            inventory.append({
                "skill": skill,
                "discovered": info["discovered"],
                "kind": entry["kind"],
                "entry": entry.get("path"),
                "path": info["path"],
                "git_sha": git_info["git_sha"],
                "git_remote": git_info["git_remote"],
            })

        return inventory


from functools import lru_cache


@lru_cache(maxsize=1)
def desk_rules():
    path = Path(__file__).resolve().parents[1] / "references/desk-rules.json"
    return json.loads(path.read_text(encoding="utf-8"))


def infer_route(material):
    """Only classify locally supplied names/text. No network, file reads or approval."""
    import re
    value = material.strip().lower()
    if not value:
        raise ValueError("empty routing input")
    rules = desk_rules()

    def first(field, fallback):
        return next((key for pattern, key in rules[field] if re.search(pattern, value)), fallback)

    kind = first("kind", "topic")
    series = first("series", "explain")
    return kind, series


def cmd_route(args):
    """Route content to production pipeline with series-specific profiles."""
    import json
    from pathlib import Path

    material = getattr(args, "material", "")
    if material.strip():
        kind, series = infer_route(material)
        args.input_kind = args.input_kind or kind
        args.series = args.series or series
    if not args.input_kind or not args.series:
        print(json.dumps({"error": "provide --material or both --input-kind and --series"}))
        return 1

    # Load series profiles
    profiles_path = Path(__file__).resolve().parents[1] / "references" / "series-profiles.json"

    try:
        with open(profiles_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(json.dumps({
            "error": "series-profiles.json not found",
            "expected_path": str(profiles_path)
        }, indent=2, ensure_ascii=False))
        return 1

    html_profiles_path = profiles_path.with_name("series-html-profiles.json")
    html_profiles = json.loads(html_profiles_path.read_text(encoding="utf-8"))["profiles"]
    profiles = config["series_profiles"]
    routing = config["routing_logic"]

    # Validate series
    if args.series not in profiles:
        print(json.dumps({
            "error": "Invalid series",
            "provided": args.series,
            "available": list(profiles.keys())
        }, indent=2, ensure_ascii=False))
        return 1

    profile = dict(profiles[args.series])
    medium = getattr(args, "medium", "auto")
    if args.input_kind in ("raw_video", "reference_video", "final_video", "mixed"):
        medium = "video"
    elif medium == "auto":
        medium = "image" if profile.get("publication_plan", {}).get("default_medium") == "image_post" else "video"
    if medium == "image":
        profile["stage_sequence"] = profile["image_stage_sequence"]

    # Determine next operation based on input kind and series
    if args.input_kind == "cover":
        next_op = "cover-layout"
    elif args.input_kind == "topic":
        next_op = routing["topic"][args.series]
    elif args.input_kind == "script":
        next_op = ({"surf": "news-page-plan", "explain": "explainer-page-plan", "build": "build-page-plan"}[args.series] if medium == "image" else routing["script"][args.series])
    elif args.input_kind == "html":
        next_op = routing["html"]["all"]
    elif args.input_kind == "raw_video":
        next_op = "transcription"
    elif args.input_kind == "mixed":
        next_op = "media-inventory"
    elif args.input_kind == "reference_video":
        next_op = "shot-analysis"
    elif args.input_kind == "final_video":
        next_op = routing["final_video"]["all"]
    else:
        print(json.dumps({
            "error": "Invalid input_kind",
            "provided": args.input_kind
        }, indent=2, ensure_ascii=False))
        return 1

    # Determine required skills based on input and series
    inventory = DependencyInventory()
    required_skills = []

    if args.input_kind == "cover":
        required_skills.append("nia-xhs-cover")
    elif args.input_kind == "topic":
        required_skills.append("nia-xhs-topic-gate")
        if args.series in ("surf","explain"):required_skills.append("market-os-decision-research")
    elif args.input_kind == "script":
        required_skills.append("nia-xhs-interactive-html" if medium == "image" else "content-os-video-edit")
    elif args.input_kind == "html":
        required_skills.append("nia-xhs-interactive-html")
    elif args.input_kind in ("raw_video", "reference_video", "mixed", "final_video"):
        required_skills.append("nia-video-editing-os")
        if args.input_kind != "final_video":
            required_skills.append("content-os-video-edit")

    # Check dependencies
    supporting = []
    missing = []

    for skill in required_skills:
        info = inventory.discover_skill(skill)
        if info["discovered"] == "yes":
            supporting.append({"skill": skill, "path": info["path"]})
        else:
            missing.append(skill)

    # Build result
    result = {
        "input_kind": args.input_kind,
        "channel_scope": config.get("channel_scope"),
        "current_sample_review": config.get("current_sample_review"),
        "publication_medium": medium,
        "html_presentation": ({"format": "栏目专属封面", "canvas": profile["cover_profile"]["canvas"], "structure": profile["cover_profile"]["layout"], "role": "cover"} if args.input_kind == "cover" else html_profiles[args.series]["archive" if getattr(args, "html_role", "publication") == "archive" else medium]),
        "cover_profile": profile["cover_profile"],
        "page_logic": profile.get("page_logic"),
        "research_handoff": {"provider":"market-os-decision-research", "required_for_new_research":args.series in ("surf","explain"),"bundle_schema":"1.0","command":"research-check --input research-bundle.json", "status":"not_executed_by_route", "build_policy":"project artifacts first; external market claims use same research bundle"},
        "series": profile["name"],
        "series_code": args.series,
        "next_operation": next_op,
        "production_profile": profile["production_profile"],
        "publication_plan": profile.get("publication_plan"),
        "editorial_preflight": config.get("editorial_preflight"),
        "editorial_depth_policy": config.get("editorial_depth_policy"),
        "shared_stages": profile["shared_stages"],
        "stage_sequence": profile["stage_sequence"],
        "prior_gate_status": "not inferred from input kind; verify existing evidence",
        "media_policy": profile["media_policy"],
        "evidence_requirements": profile["evidence_requirements"],
        "supporting_skills": supporting,
        "missing_dependencies": missing
    }

    sequence = profile["stage_sequence"]
    if args.input_kind == "cover":
        result["remaining_stages"] = ["cover-layout", "cover-export", "independent-cover-qa", "author-confirmation"]
    elif args.input_kind in ("topic", "script", "final_video"):
        anchor = "topic-gate" if args.input_kind == "topic" else next_op
        result["remaining_stages"] = sequence[sequence.index(anchor):]
    else:
        edit_stage = {"surf": "news-edit", "explain": "explainer-edit", "build": "documentary-edit"}[args.series]
        if medium == "image":
            edit_stage = "image-layout"
        result["remaining_stages"] = [next_op] + sequence[sequence.index(edit_stage):]
    result["brand_identity"] = dict(config["brand_identity"], neoos={
        "spec": "accounts/nia-ai/ip/README.md",
        "draft_mark": "skills/xiaohongshu/nia-content-production/assets/ip/neoos-draft.svg",
        "approved_reference": "requires_separate_reference",
        "release_approved": False,
    })
    if args.series == "surf":
        result["brand_identity"]["neoos"], _ = surf_identity(review=True)
    result["production_status"] = config["status"]
    if args.input_kind == "html":
        result["html_note"] = routing["html"]["note"]
        result["html_role"] = getattr(args, "html_role", "publication")

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def cmd_dependency_inventory(args):
    """Report dependency inventory."""
    inventory = DependencyInventory()
    report = inventory.report()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def market_provider_path():
    info=DependencyInventory().discover_skill('market-os-decision-research')
    if info['discovered']=='yes':
        path=Path(info['path'])/'scripts/content_handoff.py'
        if path.is_file():return path
    content_root = Path(__file__).resolve().parents[4]
    for parent in content_root.parents:
        sibling = parent / "os/market/content-research/content_handoff.py"
        if sibling.is_file():
            return sibling
    raise FileNotFoundError('Market research handoff provider is not installed')

def check_research_file(path):
    provider=market_provider_path()
    spec=importlib.util.spec_from_file_location('market_content_handoff',provider)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    bundle=json.loads(Path(path).expanduser().read_text())
    result=module.validate_bundle(bundle);result['provider_path']=str(provider)
    return bundle,result

def cmd_research_check(args):
    try:
        bundle,result=check_research_file(args.input)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result['status']=='PASS' else 1
    except (OSError,ValueError,ImportError) as exc:
        print(json.dumps({'status':'FAIL','errors':[str(exc)],'publication_ready':False},ensure_ascii=False))
        return 1


def cmd_evidence_check(args):
    """Validate evidence manifest."""
    try:
        manifest_path = resolve_path(args.manifest)
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        checker = EvidenceChecker(manifest, manifest_path)
        result = checker.check()

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["status"] == "PASS" else 1
    except Exception as e:
        print(json.dumps({"status": "FAIL", "detail": str(e)}, indent=2), file=sys.stderr)
        return 1


def cmd_edit_plan_check(args):
    """Validate edit plan."""
    try:
        manifest_path = resolve_path(args.manifest)
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        checker = EditPlanChecker(manifest)
        result = checker.check()

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["status"] == "PASS" else 1
    except Exception as e:
        print(json.dumps({"status": "FAIL", "detail": str(e)}, indent=2), file=sys.stderr)
        return 1


def cmd_release_check(args):
    """Validate release readiness."""
    try:
        manifest_path = resolve_path(args.manifest)
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        scope = manifest.get("scope", "article")
        evidence = manifest.get("evidence", [])

        if scope == "article" and not evidence:
            result = {"status": "FAIL", "detail": "Articles cannot be empty without evidence"}
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 1

        evidence_checker = EvidenceChecker(manifest, manifest_path)
        evidence_result = evidence_checker.check()

        release_checker = ReleaseChecker(manifest, manifest_path)
        release_result = release_checker.check()

        combined = {
            "evidence": evidence_result,
            "reviews": release_result,
        }

        if scope == "video":
            edit_checker = EditPlanChecker(manifest)
            edit_result = edit_checker.check()
            combined["edit_plan"] = edit_result

            overall_pass = (evidence_result["status"] == "PASS" and
                          edit_result["status"] == "PASS" and
                          release_result["status"] == "PASS")
        else:
            overall_pass = (evidence_result["status"] == "PASS" and
                          release_result["status"] == "PASS")

        if manifest.get('research_bundle') or manifest.get('research_schema_version') == '1.0':
            reference=manifest.get('research_bundle')
            if not isinstance(reference,str) or not reference.strip():
                research_result={'status':'FAIL','errors':['research_bundle required for schema 1.0']}
            else:
                try:
                    bundle,research_result=check_research_file(resolve_path(reference,manifest_path.parent))
                    if manifest.get('series') and bundle.get('series')!=manifest['series']:
                        research_result={'status':'FAIL','errors':['research bundle series mismatch']}
                except (OSError,ValueError,ImportError) as exc:
                    research_result={'status':'FAIL','errors':[str(exc)]}
            combined['research_bundle']=research_result
            overall_pass=overall_pass and research_result['status']=='PASS'
        combined["overall_status"] = "PASS" if overall_pass else "FAIL"
        # Review approval is only one component; expose one unambiguous
        # publication decision after evidence/timeline checks are combined.
        review_gate = release_result.pop("technical_gate_passed", False)
        human_approved_review = release_result.pop("publishable", False)
        release_result["review_gate_passed"] = review_gate
        release_result["human_confirmation_valid"] = human_approved_review
        combined["technical_gate_passed"] = overall_pass
        combined["publishable"] = overall_pass and human_approved_review

        print(json.dumps(combined, indent=2, ensure_ascii=False))
        return 0 if overall_pass else 1
    except Exception as e:
        print(json.dumps({"status": "FAIL", "detail": str(e)}, indent=2), file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(description="NIA Content Production Control")
    subparsers = parser.add_subparsers(dest="command", required=True)

    route_parser = subparsers.add_parser("route")
    route_parser.add_argument("--html-role", choices=["publication", "archive"], default="publication")
    route_parser.add_argument("--medium", choices=["auto", "image", "video"], default="auto", help="Publishing medium; editorial choice must precede new HTML")
    route_parser.add_argument("--material", default="", help="Local title, file name or brief; explicit flags override inference")
    route_parser.add_argument("--input-kind",
        choices=["topic", "script", "html", "cover", "raw_video", "mixed", "reference_video", "final_video"])
    route_parser.add_argument("--series", choices=["surf", "explain", "build"])

    dep_parser = subparsers.add_parser("dependency-inventory")
    dep_parser.add_argument("--json", action="store_true", help="JSON is the default output")

    research_parser = subparsers.add_parser("research-check")
    research_parser.add_argument("--input", required=True)

    ev_parser = subparsers.add_parser("evidence-check")
    ev_parser.add_argument("--manifest", required=True)

    edit_parser = subparsers.add_parser("edit-plan-check")
    edit_parser.add_argument("--manifest", required=True)

    release_parser = subparsers.add_parser("release-check")
    release_parser.add_argument("--manifest", required=True)

    args = parser.parse_args()

    commands = {
        "route": cmd_route,
        "dependency-inventory": cmd_dependency_inventory,
        "evidence-check": cmd_evidence_check,
        "research-check": cmd_research_check,
        "edit-plan-check": cmd_edit_plan_check,
        "release-check": cmd_release_check,
    }

    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
