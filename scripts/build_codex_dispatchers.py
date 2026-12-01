"""Build project-local Codex pointers to BALAI workflows and skills."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path


PROJECT_POINTER_MARKER = "<!-- Managed by BALAI Codex project skill pointer v1. -->"
PROJECT_POINTER_MANIFEST = ".balai-skill-pointer-manifest.json"
WORKFLOW_TARGET_NAMES = {"impeccable-impeccable": "impeccable"}


def extract_description(content: str, fallback: str) -> str:
    """Read the portable workflow description without importing legacy sync code."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", content, re.DOTALL)
    if match:
        for line in match.group(1).splitlines():
            if line.startswith("description:"):
                return line.split(":", 1)[1].strip().strip("'\"") or fallback
    inline = re.search(r"^##\s*description:\s*(.+?)\s*$", content, re.MULTILINE)
    return inline.group(1).strip() if inline else fallback


def _safe_skill_slug(value: str) -> str:
    """Return a stable, portable skill name from a source-relative path."""
    slug = re.sub(r"[^a-z0-9-]+", "-", value.lower().replace("\\", "/").replace("/", "-"))
    return re.sub(r"-+", "-", slug).strip("-") or "balai-skill"


def render_project_skill_pointer(name: str, description: str, source_path: str, kind: str, source_content: str) -> str:
    """Render a native project skill that routes to the canonical .agent source."""
    digest = hashlib.sha256(source_content.encode("utf-8")).hexdigest()
    return "\n".join((
        "---",
        f"name: {name}",
        f"description: {json.dumps(description)}",
        "---",
        "",
        PROJECT_POINTER_MARKER,
        f"<!-- Source: {source_path} | SHA256: {digest} -->",
        "",
        f"# BALAI {kind} pointer",
        "",
        "This is a discovery pointer. The canonical instructions live in the active project.",
        "",
        "1. Starting at the active workspace directory, find the nearest directory containing `.agent/`.",
        f"2. Read exactly `{source_path}` from that project and follow its instructions.",
        "3. If the project or source file is missing, stop and report that; do not use a global BALAI copy.",
        "",
    ))


def _load_pointer_manifest(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    try:
        return set(json.loads(path.read_text(encoding="utf-8")).get("files", []))
    except (OSError, json.JSONDecodeError):
        return set()


def build_codex_project_skill_pointers(project_root: str | Path, dry_run: bool = False) -> bool:
    """Build project-local native Codex skills as pointers into canonical .agent files."""
    project_root = Path(project_root)
    workflow_root = project_root / ".agent" / "workflows"
    portable_skill_root = project_root / ".agent" / "skills"
    if not workflow_root.is_dir() or not portable_skill_root.is_dir():
        print("❌ Codex project skill sources not found under .agent/workflows and .agent/skills")
        return False

    target_root = project_root / ".agents" / "skills"
    manifest_path = target_root / PROJECT_POINTER_MANIFEST
    previous_files = _load_pointer_manifest(manifest_path)
    generated: dict[str, str] = {}

    for source_path in sorted(workflow_root.glob("*.md")):
        if source_path.name.startswith("archive"):
            continue
        source_name = source_path.stem
        target_name = WORKFLOW_TARGET_NAMES.get(source_name, source_name)
        skill_name = f"workflow-{target_name}"
        relative_target = f"{skill_name}/SKILL.md"
        source_content = source_path.read_text(encoding="utf-8")
        rendered = render_project_skill_pointer(
            skill_name,
            extract_description(source_content, source_name),
            f".agent/workflows/{source_path.name}",
            "workflow",
            source_content,
        )
        if relative_target in generated:
            print(f"❌ Duplicate Codex project skill pointer target: {relative_target}")
            return False
        generated[relative_target] = rendered

    for source_path in sorted(portable_skill_root.rglob("SKILL.md")):
        relative_dir = source_path.parent.relative_to(portable_skill_root)
        relative_posix = relative_dir.as_posix()
        skill_name = _safe_skill_slug(relative_posix)
        relative_target = f"{relative_posix}/SKILL.md"
        source_content = source_path.read_text(encoding="utf-8")
        if relative_target in generated:
            print(f"❌ Duplicate Codex project skill pointer target: {relative_target}")
            return False
        generated[relative_target] = render_project_skill_pointer(
            skill_name,
            extract_description(source_content, relative_posix),
            f".agent/skills/{relative_posix}/SKILL.md",
            "skill",
            source_content,
        )

    updated = unchanged = protected = pruned = 0
    for relative_target, rendered in sorted(generated.items()):
        target_path = target_root / relative_target
        if target_path.exists() and (not target_path.is_file() or PROJECT_POINTER_MARKER not in target_path.read_text(encoding="utf-8")):
            print(f"  ⚠️  Preserved manually authored project skill: {target_path}")
            protected += 1
            continue
        if target_path.is_file() and target_path.read_text(encoding="utf-8") == rendered:
            unchanged += 1
            continue
        if not dry_run:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(rendered, encoding="utf-8")
        updated += 1

    generated_files = set(generated)
    for relative_target in sorted(previous_files - generated_files):
        target_path = target_root / relative_target
        if target_path.is_file() and PROJECT_POINTER_MARKER in target_path.read_text(encoding="utf-8"):
            if not dry_run:
                target_path.unlink()
            pruned += 1

    if not dry_run:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps({"version": 1, "files": sorted(generated_files)}, indent=2) + "\n",
            encoding="utf-8",
        )

    action = "Would build" if dry_run else "Built"
    print(
        f"✅ {action} Codex project skill pointers: {updated} updated, {unchanged} unchanged, "
        f"{pruned} stale managed entries pruned, {protected} manual entries preserved."
    )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build project-local Codex skills from .agent")
    parser.add_argument("project_root", nargs="?", default=os.getcwd(), help="Bootstrapped project root")
    parser.add_argument("--dry-run", action="store_true", help="Preview project skill changes without writing")
    args = parser.parse_args()
    raise SystemExit(0 if build_codex_project_skill_pointers(args.project_root, args.dry_run) else 1)
