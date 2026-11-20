"""Build instruction-only Codex pointers to project-local BALAI workflows."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path


# Reuse the established category so an existing legacy `workflow-plan` skill is
# preserved in place instead of producing a second visible entry under a new
# category. Once the reviewed cleanup removes that unmarked legacy body, the
# next build creates the dispatcher at this same canonical path.
MANAGED_ROOT_NAME = "workflow-prompts"
MANIFEST_FILENAME = ".balai-dispatch-manifest.json"
DISPATCHER_MARKER = "<!-- Managed by BALAI Codex dispatcher v1. -->"
WORKFLOW_TARGET_NAMES = {"impeccable-impeccable": "impeccable"}

def codex_skills_root() -> Path:
    """Return the user-global Codex skill root without assuming a Windows home."""
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    return codex_home / "skills"


def extract_description(content: str, fallback: str) -> str:
    """Read the portable workflow description without importing legacy sync code."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", content, re.DOTALL)
    if match:
        for line in match.group(1).splitlines():
            if line.startswith("description:"):
                return line.split(":", 1)[1].strip().strip("'\"") or fallback
    inline = re.search(r"^##\s*description:\s*(.+?)\s*$", content, re.MULTILINE)
    return inline.group(1).strip() if inline else fallback


def render_dispatcher(source_name: str, target_name: str, description: str) -> str:
    """Render a pointer that reads the active project's exact workflow."""
    return "\n".join((
        "---",
        f"name: workflow-{target_name}",
        f"description: {json.dumps(description)}",
        "---",
        "",
        DISPATCHER_MARKER,
        f"# BALAI workflow dispatcher: /{target_name}",
        "",
        "This is a discovery pointer, not a copy of the workflow. Use file and",
        "directory reads to locate its source; do not execute a resolver or setup",
        "script just to load the workflow.",
        "",
        "1. Starting at the active workspace directory, find the nearest directory",
        "   containing `.agent/`. Do not start from this global skill's directory.",
        f"2. Read exactly `.agent/workflows/{source_name}.md` in that nearest project",
        "   and follow its instructions. If the file or `.agent/` is missing, stop",
        "   and report the missing source. Never search a higher or different project",
        "   or use a global BALAI workflow body as a fallback.",
        "3. Run a script only if the canonical workflow and the user's task call",
        "   for it; scripts are never needed to load this pointer.",
        "",
    ))


def _load_manifest(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return set(data.get("files", []))
    except (OSError, json.JSONDecodeError):
        return set()


def _is_managed(path: Path) -> bool:
    try:
        return DISPATCHER_MARKER in path.read_text(encoding="utf-8")
    except OSError:
        return False


def _remove_empty_parents(path: Path, stop_at: Path) -> None:
    current = path.parent
    while current != stop_at:
        try:
            current.rmdir()
        except OSError:
            return
        current = current.parent


def build_codex_workflow_dispatchers(project_root: str | Path, dry_run: bool = False) -> bool:
    """Create/update only managed global workflow dispatchers from `.agent/`."""
    source_root = Path(project_root) / ".agent" / "workflows"
    if not source_root.is_dir():
        print(f"❌ Codex dispatcher source not found: {source_root}")
        return False
    target_root = codex_skills_root() / MANAGED_ROOT_NAME
    manifest_path = target_root / MANIFEST_FILENAME
    previous_files = _load_manifest(manifest_path)
    generated_files: set[str] = set()
    updated = unchanged = protected = 0

    for source_path in sorted(source_root.glob("*.md")):
        if source_path.name.startswith("archive"):
            continue
        source_name = source_path.stem
        target_name = WORKFLOW_TARGET_NAMES.get(source_name, source_name)
        target_path = target_root / f"workflow-{target_name}" / "SKILL.md"
        relative_target = target_path.relative_to(target_root).as_posix()
        generated_files.add(relative_target)

        source_content = source_path.read_text(encoding="utf-8")
        rendered = render_dispatcher(
            source_name,
            target_name,
            extract_description(source_content, source_name),
        )

        if target_path.exists() and (not target_path.is_file() or not _is_managed(target_path)):
            print(f"  ⚠️  Preserved manually authored Codex skill: {target_path}")
            protected += 1
            continue
        if target_path.is_file() and target_path.read_text(encoding="utf-8") == rendered:
            unchanged += 1
            continue
        if not dry_run:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(rendered, encoding="utf-8")
        updated += 1

    stale_files = previous_files - generated_files
    pruned = 0
    for relative_target in sorted(stale_files):
        target_path = target_root / relative_target
        if not target_path.is_file() or not _is_managed(target_path):
            continue
        if not dry_run:
            target_path.unlink()
            _remove_empty_parents(target_path, target_root)
        pruned += 1

    if not dry_run:
        manifest_path.write_text(
            json.dumps({"version": 1, "files": sorted(generated_files)}, indent=2) + "\n",
            encoding="utf-8",
        )

    action = "Would build" if dry_run else "Built"
    print(
        f"✅ {action} Codex workflow dispatchers: {updated} updated, "
        f"{unchanged} unchanged, {pruned} stale managed entries pruned, "
        f"{protected} manual entries preserved."
    )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build thin global Codex workflow dispatchers from project .agent")
    parser.add_argument("project_root", nargs="?", default=os.getcwd(), help="Bootstrapped project root")
    parser.add_argument("--dry-run", action="store_true", help="Preview dispatcher changes without writing")
    args = parser.parse_args()
    raise SystemExit(0 if build_codex_workflow_dispatchers(args.project_root, args.dry_run) else 1)
