import os
import re
import shutil
import argparse
import sys
import json
import hashlib

from sync_validation import preflight_portable_tree, verify_managed_targets


LEGACY_TARGET_ALIASES = {
    "inject-debugger": ["debug-deploy"],
}

def discover_workflow_names(workflow_dir):
    """List every portable workflow name, using the same filter as the other targets."""
    names = []
    for filename in sorted(os.listdir(workflow_dir)):
        if not filename.endswith(".md") or filename.startswith("archive"):
            continue
        names.append(os.path.splitext(filename)[0])
    return names

CODEX_SYNC_MARKER = "<!-- Managed by BALAI Codex workflow sync. -->"
CODEX_SKILL_SYNC_MARKER = "<!-- Managed by BALAI Codex skill sync. -->"

CLAUDE_CODE_WORKFLOW_SYNC_MARKER = "<!-- Managed by BALAI Claude Code workflow sync. -->"

ANTIGRAVITY_CLI_GLOBAL_SYNC_MARKER = "<!-- Managed by BALAI Antigravity CLI global skill sync. -->"
ANTIGRAVITY_CLI_MANIFEST_FILENAME = ".balai-agy-cli-manifest.json"

# Curated general-purpose / non-coding workflows exposed globally in ~/.gemini/config/skills/.
# Coding/dev workflows stay project-local in .agent/ (bootstrapped via boot_agent.py).
# Map: source workflow stem -> global CLI skill name (avoids built-in CLI slash collisions).
ANTIGRAVITY_CLI_GLOBAL_WORKFLOWS = {
    "apply-comments": "apply-comments",
    "caveman": "caveman",
    "clarify": "clarify",
    "create-slide": "create-slide",
    "create-theme": "create-theme",
    "deep-dive": "deep-dive",
    "enhance-prompt": "enhance-prompt",
    "homerify": "homerify",
    "interview": "interview",
    "learn": "teach",
    "open-slide": "open-slide",
    "save-prompt": "save-prompt",
    "search": "search",
    "ste": "ste",
    "study-architecture": "study-architecture",
}

# The portable source retained its historical doubled command name, while the
# existing Codex wrapper intentionally exposes the simpler `/impeccable` name.
CODEX_WORKFLOW_TARGET_NAMES = {
    "impeccable-impeccable": "impeccable",
}

CODEX_UI_SKILLS = (
    "ui-ux-design/frontend-design",
    "ui-ux-design/design-governance",
    "ui-ux-design/vibe-check",
)


def codex_global_publish_retired():
    """Refuse writes to Codex's user-global skill directory for BALAI content."""
    print("❌ Codex user-global BALAI publishing is retired.")
    print("   Bootstrap the project with `python boot_agent.py <path_to_project>`;")
    print("   its root AGENTS.md bridge routes Codex to .agent/.")
    print("   Existing ~/.codex/skills BALAI copies were not changed.")
    return False


def parse_frontmatter(content):
    """Return (frontmatter_dict, body) for markdown content."""
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*\n?', content, re.DOTALL)
    if not fm_match:
        return {}, content

    frontmatter_text = fm_match.group(1)
    body = content[fm_match.end():]
    frontmatter = {}

    for line in frontmatter_text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        frontmatter[key.strip()] = value.strip()

    return frontmatter, body


def extract_source_description(content):
    """Extract description from source frontmatter, inline blocks, or markdown header."""
    source_fm, _ = parse_frontmatter(content)
    if source_fm.get("description"):
        return source_fm["description"].strip()

    # Antigravity style often stores description in an inline metadata block:
    # ---\n# description: ...\n# ---
    block_match = re.search(r'^---\s*\n\s*description:\s*(.+?)\s*\n---\s*$', content, re.MULTILINE)
    if block_match:
        return block_match.group(1).strip()

    desc_match = re.search(r'^##\s*description:\s*(.+?)\s*$', content, re.MULTILINE)
    if desc_match:
        return desc_match.group(1).strip()

    # Last-resort fallback for loose formatting.
    line_match = re.search(r'^\s*description:\s*(.+?)\s*$', content, re.MULTILINE)
    if line_match:
        return line_match.group(1).strip()

    return None


def clean_source_content(content):
    """Remove source metadata wrappers while preserving workflow body."""
    _, body = parse_frontmatter(content)

    # Remove markdown description headers that should live in frontmatter.
    body = re.sub(r'^##\s*description:\s*.*?$\n?', '', body, flags=re.MULTILINE)

    # Remove repeated inline frontmatter-like description blocks if present.
    body = re.sub(r'^---\s*\n\s*description:.*?\n---\s*\n', '', body, flags=re.MULTILINE)

    return body.strip()


def source_marker(source_path, content):
    """Return a stable marker that exposes the portable source and its revision."""
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return f"<!-- Source: {source_path} | SHA256: {digest} -->"


def render_codex_skill(workflow_name, target_name, description, body, source_content):
    """Wrap one portable BALAI workflow in Codex skill metadata."""
    frontmatter = "\n".join((
        "---",
        f"name: workflow-{target_name}",
        f"description: {json.dumps(description)}",
        "---",
    ))
    return "\n\n".join((
        frontmatter,
        CODEX_SYNC_MARKER,
        source_marker(f".agent/workflows/{workflow_name}.md", source_content),
        f"# BALAI Workflow: /{target_name}",
        "This is a Codex wrapper for the portable BALAI workflow below. "
        "Use the active Codex tools and approval rules; do not assume "
        "Antigravity-only commands or connectors are available.",
        body.strip(),
        "",
    ))


def next_backup_path(path):
    """Return a non-destructive backup path for an adopted Codex target."""
    candidate = f"{path}.pre-balai-sync.bak"
    index = 1
    while os.path.exists(candidate):
        candidate = f"{path}.pre-balai-sync.{index}.bak"
        index += 1
    return candidate


def ensure_directory(path, dry_run):
    """Create a directory only for a real sync, never during preview."""
    if os.path.isdir(path):
        return True
    if dry_run:
        print(f"  Would create: {path}")
        return True
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except OSError as error:
        print(f"  ❌ Could not create directory: {error}")
        return False


def sync_codex_workflows(workflow_dir, dry_run=False, adopt=False):
    """Sync managed Codex workflow wrappers while preserving manual files by default."""
    return codex_global_publish_retired()


def _legacy_sync_codex_workflows(workflow_dir, dry_run=False, adopt=False):
    """Historical implementation retained temporarily for reviewed cleanup work."""
    codex_home = os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))
    target_root = os.path.join(codex_home, "skills", "workflow-prompts")

    selected_workflows = discover_workflow_names(workflow_dir)

    print(f"\n📍 Target: Codex workflows ({target_root})")
    if not ensure_directory(target_root, dry_run):
        return False

    updated = 0
    unchanged = 0
    protected = 0

    for workflow_name in selected_workflows:
        source_path = os.path.join(workflow_dir, f"{workflow_name}.md")
        if not os.path.exists(source_path):
            print(f"  ❌ Missing workflow source: {workflow_name}.md")
            continue

        with open(source_path, "r", encoding="utf-8") as source_file:
            source_content = source_file.read()

        target_name = CODEX_WORKFLOW_TARGET_NAMES.get(workflow_name, workflow_name)
        skill_directory = os.path.join(target_root, f"workflow-{target_name}")
        target_path = os.path.join(skill_directory, "SKILL.md")
        description = extract_source_description(source_content) or workflow_name
        rendered_skill = render_codex_skill(
            workflow_name,
            target_name,
            description,
            clean_source_content(source_content),
            source_content,
        )

        existing_content = None
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8") as target_file:
                existing_content = target_file.read()

        is_managed = bool(existing_content) and CODEX_SYNC_MARKER in existing_content
        if existing_content and not is_managed:
            if not adopt:
                print(f"  ⚠️  Preserved manually authored skill: workflow-{target_name}")
                protected += 1
                continue
            if dry_run:
                print(f"  Would adopt and back up: workflow-{target_name}")
            else:
                backup_path = next_backup_path(target_path)
                shutil.copy2(target_path, backup_path)
                print(f"  Backed up manual skill: {backup_path}")

        if existing_content and is_managed and existing_content != rendered_skill and not dry_run:
            backup_path = next_backup_path(target_path)
            shutil.copy2(target_path, backup_path)
            print(f"  Backed up managed skill before update: {backup_path}")

        if existing_content == rendered_skill:
            unchanged += 1
            continue

        if dry_run:
            updated += 1
            continue

        os.makedirs(skill_directory, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as target_file:
            target_file.write(rendered_skill)
        updated += 1

    action = "Would sync" if dry_run else "Synced"
    print(
        f"  ✨ {action} {updated} workflows "
        f"({unchanged} unchanged, {protected} manually protected)."
    )
    return True


def render_codex_skill_source(source_content, source_path):
    """Preserve a portable SKILL.md while adding Codex sync provenance."""
    frontmatter_match = re.match(r'^---\s*\n.*?\n---\s*\n?', source_content, re.DOTALL)
    marker = source_marker(source_path, source_content)
    if frontmatter_match:
        return (
            source_content[:frontmatter_match.end()].rstrip()
            + "\n\n"
            + CODEX_SKILL_SYNC_MARKER
            + "\n"
            + marker
            + "\n\n"
            + source_content[frontmatter_match.end():].lstrip()
        )
    return f"{CODEX_SKILL_SYNC_MARKER}\n{marker}\n\n{source_content}"


def managed_skill_files(source_directory):
    """List portable skill files that should be mirrored into Codex."""
    files = []
    for root, dirs, filenames in os.walk(source_directory):
        dirs[:] = [name for name in dirs if name not in {"agents", "__pycache__"}]
        for filename in filenames:
            if filename.endswith(".pyc"):
                continue
            absolute_path = os.path.join(root, filename)
            files.append(os.path.relpath(absolute_path, source_directory))
    return sorted(files)


def skill_files_match(source_directory, target_directory, source_files, rendered_skill):
    """Check the full managed surface, not only the wrapper file."""
    target_skill_path = os.path.join(target_directory, "SKILL.md")
    if not os.path.isfile(target_skill_path):
        return False
    with open(target_skill_path, "r", encoding="utf-8") as target_file:
        if target_file.read() != rendered_skill:
            return False

    manifest_path = os.path.join(target_directory, ".balai-managed-files.json")
    if not os.path.isfile(manifest_path):
        return False
    with open(manifest_path, "r", encoding="utf-8") as manifest_file:
        if json.load(manifest_file).get("files") != source_files:
            return False

    for relative_file in source_files:
        if relative_file == "SKILL.md":
            continue
        source_file_path = os.path.join(source_directory, relative_file)
        target_file_path = os.path.join(target_directory, relative_file)
        if not os.path.isfile(target_file_path):
            return False
        with open(source_file_path, "rb") as source_file, open(target_file_path, "rb") as target_file:
            if source_file.read() != target_file.read():
                return False
    return True


def sync_codex_ui_skills(project_root, dry_run=False, adopt=False):
    """Mirror selected portable UI skills into the global Codex user skill directory."""
    return codex_global_publish_retired()


def _legacy_sync_codex_ui_skills(project_root, dry_run=False, adopt=False):
    """Historical implementation retained temporarily for reviewed cleanup work."""
    codex_home = os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))
    source_root = os.path.join(project_root, ".agent", "skills")
    target_root = os.path.join(codex_home, "skills")

    print(f"\n📍 Target: Codex UI skills ({target_root})")
    if not ensure_directory(target_root, dry_run):
        return False

    updated = 0
    unchanged = 0
    protected = 0

    for relative_skill_path in CODEX_UI_SKILLS:
        source_directory = os.path.join(source_root, relative_skill_path)
        source_skill_path = os.path.join(source_directory, "SKILL.md")
        target_directory = os.path.join(target_root, relative_skill_path)
        target_skill_path = os.path.join(target_directory, "SKILL.md")

        if not os.path.isfile(source_skill_path):
            print(f"  ❌ Missing portable skill source: {relative_skill_path}")
            continue

        with open(source_skill_path, "r", encoding="utf-8") as source_file:
            source_skill_content = source_file.read()

        existing_content = None
        if os.path.isfile(target_skill_path):
            with open(target_skill_path, "r", encoding="utf-8") as target_file:
                existing_content = target_file.read()

        is_managed = existing_content and CODEX_SKILL_SYNC_MARKER in existing_content
        adopted = False
        if existing_content and not is_managed:
            if not adopt:
                print(f"  ⚠️  Preserved manually authored skill: {relative_skill_path}")
                protected += 1
                continue
            if dry_run:
                print(f"  Would adopt and back up: {relative_skill_path}")
            else:
                backup_directory = next_backup_path(target_directory)
                shutil.copytree(target_directory, backup_directory)
                print(f"  Backed up manual skill: {backup_directory}")
                shutil.rmtree(target_directory)
                adopted = True

        source_files = managed_skill_files(source_directory)
        rendered_skill = render_codex_skill_source(
            source_skill_content,
            f".agent/skills/{relative_skill_path}/SKILL.md",
        )

        if is_managed and skill_files_match(
            source_directory,
            target_directory,
            source_files,
            rendered_skill,
        ):
            unchanged += 1
            continue

        if dry_run:
            updated += 1
            continue

        os.makedirs(target_directory, exist_ok=True)
        previous_manifest_path = os.path.join(target_directory, ".balai-managed-files.json")
        previous_files = []
        if not adopted and os.path.isfile(previous_manifest_path):
            with open(previous_manifest_path, "r", encoding="utf-8") as manifest_file:
                previous_files = json.load(manifest_file).get("files", [])

        for relative_file in previous_files:
            if relative_file not in source_files:
                stale_path = os.path.join(target_directory, relative_file)
                if os.path.isfile(stale_path):
                    os.remove(stale_path)

        for relative_file in source_files:
            source_file_path = os.path.join(source_directory, relative_file)
            target_file_path = os.path.join(target_directory, relative_file)
            os.makedirs(os.path.dirname(target_file_path), exist_ok=True)
            if relative_file == "SKILL.md":
                with open(target_file_path, "w", encoding="utf-8") as target_file:
                    target_file.write(rendered_skill)
            else:
                shutil.copy2(source_file_path, target_file_path)

        with open(previous_manifest_path, "w", encoding="utf-8") as manifest_file:
            json.dump(
                {
                    "source": f".agent/skills/{relative_skill_path}",
                    "files": source_files,
                },
                manifest_file,
                indent=2,
            )
        updated += 1

    action = "Would sync" if dry_run else "Synced"
    print(f"  ✨ {action} {updated} UI skills ({unchanged} unchanged, {protected} manually protected).")
    return True


def sync_codex_assets(
    project_root,
    workflow_dir,
    dry_run=False,
    include_ui_skills=False,
    adopt=False,
):
    """Synchronize portable BALAI assets into Codex."""
    workflows_ok = sync_codex_workflows(
        workflow_dir,
        dry_run=dry_run,
        adopt=adopt,
    )
    skills_ok = True
    if include_ui_skills:
        skills_ok = sync_codex_ui_skills(project_root, dry_run=dry_run, adopt=adopt)
    return workflows_ok and skills_ok


def render_claude_skill(workflow_name, description, body, source_content):
    """Wrap one portable BALAI workflow in a Claude Code skill."""
    frontmatter = "\n".join((
        "---",
        f"name: workflow-{workflow_name}",
        f"description: {json.dumps(description)}",
        "---",
    ))
    return "\n\n".join((
        frontmatter,
        CLAUDE_CODE_WORKFLOW_SYNC_MARKER,
        source_marker(f".agent/workflows/{workflow_name}.md", source_content),
        f"# BALAI Workflow: /{workflow_name}",
        "This is a Claude Code skill wrapper for the portable BALAI workflow below. "
        "Use Claude Code's native tools and permission model; do not assume "
        "Antigravity-only commands or MCP servers are configured unless they "
        "appear in the active tool list.",
        body.strip(),
        "",
    ))


def claude_code_target_roots(project_root, target_scope):
    """Return the requested Claude Code skill target roots as (label, path) pairs."""
    roots = []
    if target_scope in ("project", "both"):
        roots.append(("Project", os.path.join(project_root, ".claude", "skills")))
    if target_scope in ("user", "both"):
        roots.append(("User", os.path.expanduser("~/.claude/skills")))
    return roots


def sync_claude_code_workflows(project_root, workflow_dir, dry_run=False, adopt=False, target_scope="both"):
    """Sync every portable BALAI workflow into Claude Code skills (project and/or user)."""
    roots = claude_code_target_roots(project_root, target_scope)
    total_ok = True

    for root_name, target_root in roots:
        print(f"\n📍 Target: Claude Code workflow skills [{root_name}] ({target_root})")
        if not ensure_directory(target_root, dry_run):
            total_ok = False
            continue

        updated = 0
        unchanged = 0
        protected = 0

        for filename in sorted(os.listdir(workflow_dir)):
            if not filename.endswith(".md") or filename.startswith("archive"):
                continue

            workflow_name = filename[:-3].strip()
            source_path = os.path.join(workflow_dir, filename)
            with open(source_path, "r", encoding="utf-8") as source_file:
                source_content = source_file.read()

            description = extract_source_description(source_content) or workflow_name
            rendered_skill = render_claude_skill(
                workflow_name,
                description,
                clean_source_content(source_content),
                source_content,
            )

            skill_directory = os.path.join(target_root, f"workflow-{workflow_name}")
            target_path = os.path.join(skill_directory, "SKILL.md")

            existing_content = None
            if os.path.exists(target_path):
                with open(target_path, "r", encoding="utf-8") as target_file:
                    existing_content = target_file.read()

            is_managed = bool(existing_content) and CLAUDE_CODE_WORKFLOW_SYNC_MARKER in existing_content
            if existing_content and not is_managed:
                if not adopt:
                    print(f"  ⚠️  Preserved manually authored skill: workflow-{workflow_name}")
                    protected += 1
                    continue
                if dry_run:
                    print(f"  Would adopt and back up: workflow-{workflow_name}")
                else:
                    backup_path = next_backup_path(target_path)
                    shutil.copy2(target_path, backup_path)
                    print(f"  Backed up manual skill: {backup_path}")

            if existing_content and is_managed and existing_content != rendered_skill and not dry_run:
                backup_path = next_backup_path(target_path)
                shutil.copy2(target_path, backup_path)
                print(f"  Backed up managed skill before update: {backup_path}")

            if existing_content == rendered_skill:
                unchanged += 1
                continue

            if dry_run:
                updated += 1
                continue

            os.makedirs(skill_directory, exist_ok=True)
            with open(target_path, "w", encoding="utf-8") as target_file:
                target_file.write(rendered_skill)
            updated += 1

        action = "Would sync" if dry_run else "Synced"
        print(
            f"  ✨ {action} {updated} workflow skills "
            f"({unchanged} unchanged, {protected} manually protected)."
        )

    return total_ok


def render_antigravity_cli_global_skill(
    workflow_name,
    target_name,
    description,
    source_content,
    canonical_repo_root,
):
    """Wrap one curated portable BALAI workflow as a thin global Antigravity CLI skill pointer."""
    canonical_posix = os.path.abspath(canonical_repo_root).replace("\\", "/")
    frontmatter = "\n".join((
        "---",
        f"name: {target_name}",
        f"description: {json.dumps(description)}",
        "---",
    ))
    return "\n\n".join((
        frontmatter,
        ANTIGRAVITY_CLI_GLOBAL_SYNC_MARKER,
        source_marker(f".agent/workflows/{workflow_name}.md", source_content),
        f"# BALAI Workflow: /{target_name}",
        (
            "This is a thin global discovery pointer for Antigravity CLI (`agy`). "
            "The canonical workflow and any supporting `.agent/` files live in BALAI's `.agent/` tree."
        ),
        "\n".join((
            f"1. If the active workspace (or an ancestor directory) contains `.agent/workflows/{workflow_name}.md`, "
            "read that file and resolve any `.agent/...` references relative to that workspace root.",
            f"2. Otherwise, read `{canonical_posix}/.agent/workflows/{workflow_name}.md` and resolve any "
            f"`.agent/...` references (such as `.agent/skills/...`, `.agent/personas/...`, or `.agent/protocols/...`) "
            f"relative to `{canonical_posix}/`.",
            "3. Follow the loaded workflow instructions faithfully.",
        )),
        "",
    ))


def sync_antigravity_cli_global_workflows(project_root, workflow_dir, dry_run=False):
    """Sync curated general-purpose BALAI workflows as thin pointers in ~/.gemini/config/skills/."""
    target_root = os.path.expanduser("~/.gemini/config/skills")
    manifest_path = os.path.join(target_root, ANTIGRAVITY_CLI_MANIFEST_FILENAME)

    print(f"\n📍 Target: Antigravity CLI global workflow pointers ({target_root})")
    if not ensure_directory(target_root, dry_run):
        return False

    previous_skills = set()
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as mf:
                previous_skills = set(json.load(mf).get("skills", []))
        except (OSError, json.JSONDecodeError):
            previous_skills = set()

    updated = unchanged = protected = pruned = 0
    active_skills = set()
    total_ok = True

    for source_name, target_name in sorted(ANTIGRAVITY_CLI_GLOBAL_WORKFLOWS.items()):
        source_path = os.path.join(workflow_dir, f"{source_name}.md")
        if not os.path.isfile(source_path):
            print(f"  ❌ Missing workflow source: {source_name}.md")
            total_ok = False
            continue

        with open(source_path, "r", encoding="utf-8") as sf:
            source_content = sf.read()

        description = extract_source_description(source_content) or source_name
        rendered = render_antigravity_cli_global_skill(
            source_name,
            target_name,
            description,
            source_content,
            project_root,
        )

        active_skills.add(target_name)
        skill_dir = os.path.join(target_root, target_name)
        target_path = os.path.join(skill_dir, "SKILL.md")

        existing_content = None
        if os.path.isfile(target_path):
            with open(target_path, "r", encoding="utf-8") as tf:
                existing_content = tf.read()

        if existing_content is not None and ANTIGRAVITY_CLI_GLOBAL_SYNC_MARKER not in existing_content:
            print(f"  ⚠️  Preserved manually authored global skill: {target_name}")
            protected += 1
            continue

        if existing_content == rendered:
            unchanged += 1
            continue

        if dry_run:
            updated += 1
            continue

        os.makedirs(skill_dir, exist_ok=True)
        with open(target_path, "w", encoding="utf-8", newline="\n") as tf:
            tf.write(rendered)
        updated += 1

    for stale_name in sorted(previous_skills - active_skills):
        stale_dir = os.path.join(target_root, stale_name)
        stale_file = os.path.join(stale_dir, "SKILL.md")
        if os.path.isfile(stale_file):
            try:
                with open(stale_file, "r", encoding="utf-8") as sf:
                    if ANTIGRAVITY_CLI_GLOBAL_SYNC_MARKER in sf.read():
                        if not dry_run:
                            shutil.rmtree(stale_dir)
                        pruned += 1
            except OSError:
                pass

    if not dry_run:
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as mf:
            json.dump(
                {
                    "version": 1,
                    "source": os.path.abspath(project_root).replace("\\", "/"),
                    "skills": sorted(active_skills),
                },
                mf,
                indent=2,
            )
            mf.write("\n")

    action = "Would sync" if dry_run else "Synced"
    print(
        f"  ✨ {action} {updated} global CLI workflow pointers "
        f"({unchanged} unchanged, {pruned} pruned, {protected} manual preserved)."
    )
    return total_ok


def sync_workflows(
    project_root,
    target_selection=None,
    force_mode=False,
    dry_run=False,
    include_ui_skills=False,
    adopt_codex=False,
    adopt_claude_code=False,
    claude_code_scope="both",
):
    """
    Synchronizes workflows to Copilot, Antigravity, or Claude Code project targets.
    
    Source: .agent/workflows/*.md
    Targets:
      1. VS Code Copilot: %APPDATA%/Code/User/workflows/*.prompt.md
      2. Antigravity: %USERPROFILE%/.gemini/antigravity/global_workflows/*.prompt.md
    
    Transformation:
    1. Extract description from source YAML frontmatter or markdown headers
    2. Preserve VSCode YAML frontmatter (name, argument-hint) from existing target files
    3. Merge: VSCode frontmatter + cleaned source content
    4. Clean source content: remove duplicate description headers
    """
    
    if target_selection == "codex":
        return codex_global_publish_retired()

    print("=" * 60)
    print("🔄 SYNCING WORKFLOWS")
    print("=" * 60)
    
    # Source: .agent/workflows/*.md
    workflow_dir = os.path.join(project_root, ".agent", "workflows")
    
    if not os.path.exists(workflow_dir):
        print(f"❌ Source not found: {workflow_dir}")
        return False

    print("\n🔍 PHASE 0: Portable source preflight")
    if not preflight_portable_tree(project_root, force=force_mode):
        return False

    # Define targets
    targets = []
    
    # Target 1: VS Code Copilot
    copilot_dir = os.path.expandvars(r"%APPDATA%\Code\User\workflows")
    if target_selection == "copilot" or target_selection is None:
        targets.append({
            "name": "VS Code Copilot",
            "dir": copilot_dir,
            "ext": ".prompt.md"
        })
        
    # Target 2: Antigravity Global Workflows
    antigravity_dir = os.path.expandvars(r"%USERPROFILE%\.gemini\antigravity\global_workflows")
    if target_selection == "antigravity" or target_selection is None:
        targets.append({
            "name": "Antigravity Global Workflows",
            "dir": antigravity_dir,
            "ext": ".md"
        })

    total_success = True

    # Validation function
    def validate_workflow(content, filename):
        # 1. Check description existence
        if not extract_source_description(content):
            return False, "Missing description (expected source frontmatter, inline description block, or '## description:' header)."
        
        return True, ""

    print(f"\n🔍 PHASE 1: Validation")
    validation_failed = False
    invalid_files = []

    # Pre-validation pass
    for filename in sorted(os.listdir(workflow_dir)):
        if not filename.endswith(".md") or filename.startswith("archive"):
            continue
            
        src_path = os.path.join(workflow_dir, filename)
        try:
            with open(src_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            is_valid, err = validate_workflow(content, filename)
            if not is_valid:
                invalid_files.append((filename, err))
                validation_failed = True
        except Exception as e:
            invalid_files.append((filename, f"Read error: {e}"))
            validation_failed = True

    if validation_failed:
        print(f"\n❌ Found {len(invalid_files)} invalid workflows:")
        for fname, err in invalid_files:
            print(f"  - {fname}: {err}")
            
        if not force_mode:
            print(f"\n⛔ Sync aborted. Fix errors or run with --force to override.")
            return False
        else:
            print(f"\n⚠️  Force mode enabled. Proceeding despite errors...")
    else:
        print("✅  All workflows passed validation.")

    if target_selection == "claude-code":
        return sync_claude_code_workflows(
            project_root,
            workflow_dir,
            dry_run=dry_run,
            adopt=adopt_claude_code,
            target_scope=claude_code_scope,
        )

    if target_selection == "antigravity-cli":
        return sync_antigravity_cli_global_workflows(
            project_root,
            workflow_dir,
            dry_run=dry_run,
        )

    print(f"\n🔄 PHASE 2: Syncing")
    
    for target in targets:
        target_name = target["name"]
        target_dir = target["dir"]
        target_ext = target["ext"]
        
        print(f"\n📍 Target: {target_name} ({target_dir})")
        
        # Create directory if needed. Existing directories are merge targets.
        if os.path.exists(target_dir) and not os.path.isdir(target_dir):
            print(f"  ❌ Target path exists but is not a directory: {target_dir}")
            print("     Move or rename that file, then rerun sync.")
            total_success = False
            continue

        target_access_limited = False
        try:
            os.makedirs(target_dir, exist_ok=True)
        except PermissionError as e:
            if dry_run:
                print(f"  ⚠️  Target exists but this runtime cannot inspect it: {e}")
                print("     Dry-run will estimate sync without preserving target-only metadata.")
                target_access_limited = True
            else:
                print(f"  ❌ Target is not writable from this runtime: {e}")
                total_success = False
                continue
        except FileExistsError:
            # A race or restricted path can make exists/isdir checks lie. Treat
            # the path as an existing merge target and let file writes prove
            # whether it is actually usable.
            pass
        except OSError as e:
            if getattr(e, "winerror", None) == 183:
                pass
            else:
                print(f"  ❌ Error creating directory: {e}")
                total_success = False
                continue
        
        updated_files = set()
        count = 0
        unchanged_count = 0
        shrink_warnings = []
        
        # Process each source file
        for filename in sorted(os.listdir(workflow_dir)):
            if not filename.endswith(".md") or filename.startswith("archive"):
                continue
                
            src_path = os.path.join(workflow_dir, filename)
            base_name = filename.replace(".md", "")
            
            try:
                with open(src_path, 'r', encoding='utf-8') as f:
                    source_content = f.read()
            except Exception as e:
                print(f"  ❌ Failed to read source {filename}: {e}")
                continue
            
            source_description = extract_source_description(source_content)
            cleaned_content = clean_source_content(source_content)

            # Guardrail: surface suspicious shrinkage early without blocking sync.
            src_non_empty_lines = len([ln for ln in source_content.splitlines() if ln.strip()])
            cleaned_non_empty_lines = len([ln for ln in cleaned_content.splitlines() if ln.strip()])
            if src_non_empty_lines >= 20 and cleaned_non_empty_lines / max(src_non_empty_lines, 1) < 0.7:
                shrink_warnings.append((filename, src_non_empty_lines, cleaned_non_empty_lines))
            
            # Target file path
            dst_filename = f"{base_name}{target_ext}"
            dst_path = os.path.join(target_dir, dst_filename)

            alias_paths = []
            for alias_name in LEGACY_TARGET_ALIASES.get(base_name, []):
                alias_filename = f"{alias_name}{target_ext}"
                alias_paths.append((alias_filename, os.path.join(target_dir, alias_filename)))
            
            # Read existing target file to preserve target-specific frontmatter fields.
            existing_target_frontmatter = {}
            metadata_source_path = None
            if os.path.exists(dst_path):
                metadata_source_path = dst_path
            else:
                for _, alias_path in alias_paths:
                    if os.path.exists(alias_path):
                        metadata_source_path = alias_path
                        break

            if metadata_source_path:
                try:
                    with open(metadata_source_path, 'r', encoding='utf-8') as f:
                        existing_content = f.read()

                    existing_target_frontmatter, _ = parse_frontmatter(existing_content)
                except Exception:
                    pass # Ignore read errors on target, just overwrite
            
            # Build new frontmatter by preserving target keys except authoritative source keys.
            merged_frontmatter = {
                "name": base_name,
                "description": source_description or base_name,
            }

            for key, value in existing_target_frontmatter.items():
                if key in ("name", "description"):
                    continue
                merged_frontmatter[key] = value

            frontmatter_lines = ["---"]
            for key, value in merged_frontmatter.items():
                frontmatter_lines.append(f"{key}: {value}")
            
            frontmatter_lines.append("---")
            frontmatter = "\n".join(frontmatter_lines)
            
            # Merge: frontmatter + cleaned content
            final_content = f"{frontmatter}\n\n{cleaned_content.strip()}\n"

            existing_text = None
            if os.path.exists(dst_path):
                try:
                    with open(dst_path, 'r', encoding='utf-8') as f:
                        existing_text = f.read()
                except Exception:
                    existing_text = None

            if existing_text == final_content:
                updated_files.add(dst_filename)
                unchanged_count += 1
                continue
            
            if dry_run:
                updated_files.add(dst_filename)
                count += 1
                continue

            # Write to target
            try:
                with open(dst_path, 'w', encoding='utf-8') as f:
                    f.write(final_content)

                updated_files.add(dst_filename)
                count += 1
                # print(f"  ✓ {dst_filename}") # Be less verbose
            except Exception as e:
                print(f"  ❌ Failed to write {dst_filename}: {e}")
        
        action_word = "Would sync" if dry_run else "Synced"
        print(f"  ✨ {action_word} {count} workflows ({unchanged_count} unchanged).")

        if shrink_warnings:
            print(f"  ⚠️  Detected {len(shrink_warnings)} potential source-cleaning shrink warnings:")
            for fname, src_lines, cleaned_lines in shrink_warnings:
                print(f"     - {fname}: source={src_lines} lines, cleaned={cleaned_lines} lines")
        
        # Report orphaned files
        orphaned_files = []
        legacy_alias_filenames = set()
        for source_name, aliases in LEGACY_TARGET_ALIASES.items():
            # Only ignore aliases when the source workflow exists.
            source_file = os.path.join(workflow_dir, f"{source_name}.md")
            if not os.path.exists(source_file):
                continue
            for alias_name in aliases:
                legacy_alias_filenames.add(f"{alias_name}{target_ext}")

        try:
            for f in sorted(os.listdir(target_dir)):
                if f.endswith(target_ext) and f not in updated_files and f not in legacy_alias_filenames:
                    orphaned_files.append(f)
        except Exception:
            pass
            
        if orphaned_files:
            print(f"  ⚠️  Found {len(orphaned_files)} orphaned files (in target only):")
            for orphan in orphaned_files:
                print(f"     - {orphan}")
        else:
            print("  ✅ No orphaned files found.")

    return total_success

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync Workflows")
    parser.add_argument("project_root", nargs="?", default=os.getcwd(), help="Root directory of the project")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--antigravity", action="store_true", help="Sync only to Antigravity global workflows")
    group.add_argument(
        "--antigravity-cli",
        action="store_true",
        help="Sync curated general-purpose workflows as thin pointers in ~/.gemini/config/skills/",
    )
    group.add_argument("--copilot", action="store_true", help="Sync only to VS Code Copilot workflows")
    group.add_argument("--claude-code", action="store_true", help="Sync all workflows into Claude Code skills")
    parser.add_argument("--force", action="store_true", help="Force sync ignoring validation errors")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Read-only check that managed Claude Code workflow targets match their recorded source hash.",
    )
    parser.add_argument(
        "--adopt-claude-code",
        action="store_true",
        help="Back up and replace an unmarked Claude Code skill with a managed export.",
    )
    parser.add_argument(
        "--claude-code-scope",
        choices=["project", "user", "both"],
        default="project",
        help=(
            "Which Claude Code target(s) to write for --claude-code. "
            "Default 'project' (<repo>/.claude/skills) per the portable-first "
            "decision: BALAI content is project-local only. 'user' / 'both' "
            "publish into ~/.claude/skills, a tier reserved for personal "
            "cross-project skills — avoid for BALAI content."
        ),
    )

    args = parser.parse_args()

    try:
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    target_arg = None
    if args.antigravity:
        target_arg = "antigravity"
    elif args.antigravity_cli:
        target_arg = "antigravity-cli"
    elif args.copilot:
        target_arg = "copilot"
    elif args.claude_code:
        target_arg = "claude-code"

    if args.adopt_claude_code and target_arg != "claude-code":
        parser.error("--adopt-claude-code requires --claude-code")

    if args.verify:
        if target_arg == "claude-code":
            success = True
            for label, target_root in claude_code_target_roots(args.project_root, args.claude_code_scope):
                success = verify_managed_targets(
                    args.project_root,
                    target_root,
                    CLAUDE_CODE_WORKFLOW_SYNC_MARKER,
                    f"Claude Code workflow sync [{label}]",
                ) and success
        else:
            parser.error("--verify requires --claude-code")
        sys.exit(0 if success else 1)

    success = sync_workflows(
        args.project_root,
        target_arg,
        args.force,
        args.dry_run,
        False,
        False,
        args.adopt_claude_code,
        args.claude_code_scope,
    )
    
    print("\n" + "=" * 60)
    if success:
        print("Done.")
    else:
        print("⚠️  Sync completed with errors or aborted.")
    print("=" * 60)
