#!/usr/bin/env python3
"""
skill_registry.py - NIA Content OS Skill Registry Router

Registry path: os/content/skill-registry.json
Paths relative to: os/content

No external dependencies. Read-only registry operations.
"""

import json
import sys
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


VALID_WORKFLOWS = {
    "xiaohongshu",
    "brand-collab",
    "video",
    "podcast",
    "wechat",
    "visual",
    "writing",
    "research",
    "publishing",
    "qa"
}

REQUIRED_MODEL = "claude-fable-5-2"


def load_registry(path: Path) -> Dict[str, Any]:
    """
    Load and validate skill registry from JSON file.

    Args:
        path: Path to skill-registry.json

    Returns:
        Parsed registry dict

    Raises:
        FileNotFoundError: Registry file not found
        ValueError: Invalid registry format or validation failure
    """
    if not path.exists():
        raise FileNotFoundError(f"Registry not found: {path}")

    try:
        with open(path, 'r', encoding='utf-8') as f:
            registry = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in registry: {e}")

    # Validate schema
    if not isinstance(registry, dict) or registry.get("schema_version") != 1:
        raise ValueError("Unsupported schema_version, expected 1")

    if "skills" not in registry:
        raise ValueError("Missing 'skills' key in registry")

    # Validate skills
    _validate_skills(registry["skills"], path.parent)

    return registry


def _validate_skills(skills: List[Dict[str, Any]], content_root: Path) -> None:
    """
    Validate skill entries for duplicates, mode consistency, and path safety.

    Args:
        skills: List of skill dicts
        content_root: Root directory for relative path resolution (os/content)

    Raises:
        ValueError: Validation failure
    """
    if not isinstance(skills, list):
        raise ValueError("skills must be a list")
    seen_ids = set()

    for skill in skills:
        # Check required fields
        if not isinstance(skill, dict):
            raise ValueError("Invalid skill entry")
        skill_id = skill.get("id")
        if not skill_id:
            raise ValueError("Skill missing 'id' field")

        # Check duplicates
        if skill_id in seen_ids:
            raise ValueError(f"Duplicate skill id: {skill_id}")
        seen_ids.add(skill_id)

        # Validate mode
        mode = skill.get("mode")
        if mode not in {"bundled", "alias", "provider"}:
            raise ValueError(f"Invalid mode '{mode}' for skill {skill_id}")

        # Validate path based on mode
        path = skill.get("path")

        if mode in {"bundled", "alias"}:
            if not path:
                raise ValueError(f"Skill {skill_id} mode '{mode}' requires 'path'")

            # Check path safety (no absolute, no parent traversal escape)
            skill_path = Path(path)
            if skill_path.is_absolute():
                raise ValueError(f"Skill {skill_id} path must be relative: {path}")

            # Resolve and check it stays within content_root
            full_path = (content_root / skill_path).resolve()
            try:
                full_path.relative_to(content_root.resolve())
            except ValueError:
                raise ValueError(f"Skill {skill_id} path escapes content root: {path}")

            # Check existence for bundled and alias
            if not full_path.is_file() or full_path.name != "SKILL.md":
                raise ValueError(f"Skill {skill_id} path does not exist: {full_path}")

        elif mode == "provider":
            if path is not None:
                raise ValueError(f"Skill {skill_id} mode 'provider' must have null path")

        # Validate workflows
        workflows = skill.get("workflows", [])
        if not isinstance(workflows, list):
            raise ValueError(f"Skill {skill_id} workflows must be a list")

        invalid_workflows = set(workflows) - VALID_WORKFLOWS
        if invalid_workflows:
            raise ValueError(
                f"Skill {skill_id} has invalid workflows: {invalid_workflows}"
            )


def list_workflow(registry: Dict[str, Any], workflow: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    List skills matching a workflow, or all skills if workflow is None.

    Args:
        registry: Loaded registry dict
        workflow: Workflow name to filter by, or None for all

    Returns:
        List of matching skill dicts

    Raises:
        ValueError: Unknown workflow name
    """
    if workflow is not None and workflow not in VALID_WORKFLOWS:
        raise ValueError(
            f"Unknown workflow: {workflow}. Valid workflows: {sorted(VALID_WORKFLOWS)}"
        )

    skills = registry.get("skills", [])

    if workflow is None:
        return skills

    return [
        skill for skill in skills
        if workflow in skill.get("workflows", [])
    ]


def model_policy(required_model: Optional[str] = None) -> Dict[str, Any]:
    """
    Return model policy configuration.

    Args:
        required_model: Model name to verify (default: claude-fable-5-2)

    Returns:
        Model policy dict

    Raises:
        ValueError: Model mismatch
    """
    policy = {
        "content_production_model": REQUIRED_MODEL,
        "tool_qa_model": "codex-or-runtime",
        "enforcement": "required",
        "note": "Provider identity verified at runtime by runner, not claimed here"
    }

    if required_model is not None and required_model != REQUIRED_MODEL:
        raise ValueError(
            f"Model mismatch: required '{REQUIRED_MODEL}', got '{required_model}'"
        )

    return policy


def resolve_skill(registry, skill_id, content_root, skill_roots=None):
    """Locate a Skill document without implying its services are connected."""
    entries = {skill["id"]: skill for skill in registry["skills"]}
    if skill_id not in entries:
        raise ValueError(f"Unknown skill: {skill_id}")
    entry = entries[skill_id]
    if entry["mode"] == "alias":
        resolved = resolve_skill(registry, entry["canonical_id"], content_root, skill_roots)
        return {**entry, "availability": resolved["availability"],
                "resolved_path": resolved["resolved_path"]}
    if entry["mode"] == "bundled":
        return {**entry, "availability": "bundled",
                "resolved_path": str((content_root / entry["path"]).resolve())}
    name = skill_id.rsplit(":", 1)[-1]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise ValueError(f"Invalid provider name: {name}")
    codex = Path.home() / ".codex"
    if skill_id.startswith("chatcut:"):
        # Generic names such as export and voice belong to this plugin only.
        caches = ([codex / "plugins/cache"] if skill_roots is None else skill_roots)
        for base in caches:
            paths = base.glob(f"chatcut-inc/chatcut/*/skills/{name}/SKILL.md")
            for doc in sorted(paths, key=lambda p: tuple(map(int, re.findall(r"\d+", p.parents[2].name))), reverse=True):
                if doc.is_file():
                    return {**entry, "availability": "skill_document_found", "resolved_path": str(doc.resolve())}
        return {**entry, "availability": "runtime_or_install_required", "resolved_path": None}
    roots = skill_roots if skill_roots is not None else [codex / "skills", Path.home() / ".agents/skills", Path.home() / ".claude/skills"]
    for root in roots:
        candidates = [root / name / "SKILL.md", root / ".system" / name / "SKILL.md"]
        candidates.extend(sorted(root.glob(f"external/*/skills/{name}/SKILL.md")))
        candidates.extend(sorted(root.glob(f"external/*/plugins/*/skills/{name}/SKILL.md")))
        candidates.extend([root / "external" / name / "SKILL.md", root / "video-use/skills" / name / "SKILL.md"])
        for candidate in candidates:
            if candidate.is_file():
                return {**entry, "availability": "skill_document_found", "resolved_path": str(candidate.resolve())}
    if skill_roots is None:
        for candidate in sorted((codex / "plugins/cache").glob(f"*/*/*/skills/{name}/SKILL.md"), reverse=True):
            if candidate.is_file():
                return {**entry, "availability": "skill_document_found", "resolved_path": str(candidate.resolve())}
    return {**entry, "availability": "runtime_or_install_required", "resolved_path": None}


def provider_audit(registry, root):
    """Local, non-executing inventory. Never infer sign-in or editor readiness."""
    from hashlib import sha256
    adapters = {
        "market-os-decision-research": root.parent / "market/content-research/content_handoff.py",
        "wechat-publisher": root / "skills/wechat/wechat-draft/SKILL.md",
        "yichen-jianying-edit": root / "skills/video/content-os-video-edit/scripts/run.py",
    }
    rows = []
    for entry in registry["skills"]:
        if entry["mode"] != "provider":
            continue
        name = entry["id"]
        doc = resolve_skill(registry, name, root)["resolved_path"]
        adapter = adapters.get(name)
        rows.append(dict(id=name, workflows=entry["workflows"], entry_found=bool(doc),
                         sha256=sha256(Path(doc).read_bytes()).hexdigest() if doc else None,
                         alternate_entry=adapter.name if adapter and adapter.is_file() else None,
                         runtime_verified=False))
    return rows


def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="NIA Content OS Skill Registry Router"
    )
    parser.add_argument(
        "--workflow",
        help="List skills for a specific workflow"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate registry and exit"
    )
    parser.add_argument("--provider-audit", action="store_true", help="Inspect provider documents and fallback paths only")
    parser.add_argument("--resolve", help="Find the bundled or installed Skill document by ID")
    parser.add_argument(
        "--registry",
        default=str(Path(__file__).resolve().parents[1] / "skill-registry.json"),
        help="Path to registry file (default: os/content/skill-registry.json)"
    )

    parser.add_argument("--material", help="Route a local material name or brief without uploading it")
    args = parser.parse_args()

    try:
        registry_path = Path(args.registry)
        registry = load_registry(registry_path)

        if args.material is not None:
            import subprocess
            value = args.material.strip().lower()
            if not value or len(value) > 1024:
                raise ValueError("Provide a short material name or brief")
            root = Path(__file__).resolve().parents[1]
            base = root / "skills/xiaohongshu/nia-content-production"
            rules = json.loads((base / "references/desk-rules.json").read_text(encoding="utf-8"))
            route = next(((workflow, skill) for pattern, workflow, skill in rules["handoff"]
                          if re.search(pattern, value)), ("xiaohongshu", "nia-content-production"))
            workflow, skill = route
            info = resolve_skill(registry, skill, registry_path.parent)
            if not info["resolved_path"]:
                raise ValueError("Missing entry: " + skill)
            result = {"workflow": workflow, "entry": info, "executed": False}
            if workflow == "xiaohongshu":
                run = subprocess.run([sys.executable, "-B", str(base / "scripts/control.py"),
                                      "route", "--material=" + value], capture_output=True, text=True)
                if run.returncode:
                    raise ValueError("Check Content OS production route")
                result["production"] = json.loads(run.stdout)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.provider_audit:
            print(json.dumps(provider_audit(registry, registry_path.parent), indent=2, ensure_ascii=False))
            return 0

        if args.resolve:
            result = resolve_skill(registry, args.resolve, registry_path.parent)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0 if result["resolved_path"] else 1

        if args.check:
            # Just validation, already done in load_registry
            result = {
                "status": "valid",
                "skill_count": len(registry.get("skills", [])),
                "model_policy": model_policy()
            }
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.workflow:
            skills = list_workflow(registry, args.workflow)
            result = {
                "workflow": args.workflow,
                "count": len(skills),
                "skills": [
                    {
                        "id": s["id"],
                        "mode": s["mode"],
                        "path": s["path"],
                        **({"canonical_id": s["canonical_id"]} if "canonical_id" in s else {}),
                        "description": s["description"]
                    }
                    for s in skills
                ]
            }
        else:
            # List all skills
            skills = list_workflow(registry, None)
            result = {
                "total_skills": len(skills),
                "skills": [
                    {
                        "id": s["id"],
                        "mode": s["mode"],
                        "path": s["path"],
                        **({"canonical_id": s["canonical_id"]} if "canonical_id" in s else {}),
                        "workflows": s.get("workflows", []),
                        "description": s["description"]
                    }
                    for s in skills
                ]
            }

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    except (FileNotFoundError, ValueError) as e:
        error = {
            "error": str(e),
            "type": type(e).__name__
        }
        print(json.dumps(error, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    except Exception as e:
        error = {
            "error": f"Unexpected error: {e}",
            "type": type(e).__name__
        }
        print(json.dumps(error, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
