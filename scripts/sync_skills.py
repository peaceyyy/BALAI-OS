import os
import shutil
import sys
import argparse
import time
import re
import json
import hashlib

from sync_validation import preflight_portable_tree, verify_managed_targets


CLAUDE_CODE_SKILL_SYNC_MARKER = "<!-- Managed by BALAI Claude Code skill sync. -->"
CLAUDE_CODE_MANIFEST_FILENAME = ".balai-managed-files.json"

# Must stay byte-identical to CODEX_SKILL_SYNC_MARKER in sync_workflows.py so
# both scripts recognize each other's managed files instead of treating them as
# manually authored and refusing to update them.
CODEX_SKILL_SYNC_MARKER = "<!-- Managed by BALAI Codex skill sync. -->"


def codex_global_publish_retired():
    """Refuse writes to Codex's user-global skill directory for BALAI content."""
    print("❌ Codex user-global BALAI publishing is retired.")
    print("   Bootstrap the project with `python boot_agent.py <path_to_project>`;")
    print("   its root AGENTS.md bridge routes Codex to .agent/.")
    print("   Existing ~/.codex/skills BALAI copies were not changed.")
    return False

# Primary personas use canonical names that differ from their filenames.
PERSONA_SLUG_OVERRIDES = {
    "all-around-architect_kairou": "kairou",
    "frontend-specialist_sparks": "sparks",
    "project-mentor_arc": "arc",
    "sanitation-engineer": "janitor",
}

# Supplementary docs under .agent/personas/ that are not standalone personas.
PERSONA_EXCLUDE = {
    "constitution",
    "kairou_scaffolding",
    "sparks_design_system",
}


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


def source_marker(source_path, content):
    """Return a stable marker that exposes the portable source and its revision."""
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return f"<!-- Source: {source_path} | SHA256: {digest} -->"


def next_backup_path(path):
    """Return a non-destructive backup path for an adopted Claude Code target."""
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
        print(f"  FAIL: Could not create directory: {error}")
        return False


def render_skill_source(source_content, source_path, sync_marker):
    """Preserve a portable SKILL.md while adding target-specific sync provenance."""
    frontmatter_match = re.match(r'^---\s*\n.*?\n---\s*\n?', source_content, re.DOTALL)
    marker = source_marker(source_path, source_content)
    if frontmatter_match:
        return (
            source_content[:frontmatter_match.end()].rstrip()
            + "\n\n"
            + sync_marker
            + "\n"
            + marker
            + "\n\n"
            + source_content[frontmatter_match.end():].lstrip()
        )
    return f"{sync_marker}\n{marker}\n\n{source_content}"


def managed_skill_files(source_directory):
    """List portable skill files that should be mirrored into a Claude Code skill directory."""
    files = []
    for root, dirs, filenames in os.walk(source_directory):
        dirs[:] = [name for name in dirs if name not in {"agents", "__pycache__"}]
        for filename in filenames:
            if filename.endswith(".pyc"):
                continue
            absolute_path = os.path.join(root, filename)
            files.append(os.path.relpath(absolute_path, source_directory))
    return sorted(files)


def discover_skill_directories(skills_root):
    """Yield (relative_dir, absolute_dir) for every directory that contains a SKILL.md."""
    for root, dirs, filenames in os.walk(skills_root):
        if "SKILL.md" in filenames:
            rel_dir = os.path.relpath(root, skills_root).replace(os.sep, "/")
            yield rel_dir, root
            dirs[:] = []  # Skill directories don't nest further portable skills.


def claude_code_target_roots(project_root, target_scope):
    """Return the requested Claude Code skill target roots as (label, path) pairs."""
    roots = []
    if target_scope in ("project", "both"):
        roots.append(("Project", os.path.join(project_root, ".claude", "skills")))
    if target_scope in ("user", "both"):
        roots.append(("User", os.path.expanduser("~/.claude/skills")))
    return roots


def sync_skill_directory(source_directory, target_directory, source_relative_prefix, adopt, dry_run, sync_marker):
    """Sync one portable skill directory into one target directory."""
    source_skill_path = os.path.join(source_directory, "SKILL.md")
    target_skill_path = os.path.join(target_directory, "SKILL.md")

    with open(source_skill_path, "r", encoding="utf-8") as source_file:
        source_skill_content = source_file.read()

    existing_content = None
    if os.path.isfile(target_skill_path):
        with open(target_skill_path, "r", encoding="utf-8") as target_file:
            existing_content = target_file.read()

    is_managed = bool(existing_content) and sync_marker in existing_content
    adopted = False
    if existing_content and not is_managed:
        if not adopt:
            return "protected"
        if dry_run:
            return "updated"
        backup_directory = next_backup_path(target_directory)
        shutil.copytree(target_directory, backup_directory)
        shutil.rmtree(target_directory)
        adopted = True

    source_files = managed_skill_files(source_directory)
    rendered_skill = render_skill_source(
        source_skill_content,
        f"{source_relative_prefix}/SKILL.md",
        sync_marker,
    )

    manifest_path = os.path.join(target_directory, CLAUDE_CODE_MANIFEST_FILENAME)

    if is_managed and existing_content == rendered_skill:
        manifest_matches = False
        if os.path.isfile(manifest_path):
            try:
                with open(manifest_path, "r", encoding="utf-8") as manifest_file:
                    manifest_matches = json.load(manifest_file).get("files") == source_files
            except Exception:
                manifest_matches = False

        if manifest_matches:
            files_match = True
            for relative_file in source_files:
                if relative_file == "SKILL.md":
                    continue
                source_file_path = os.path.join(source_directory, relative_file)
                target_file_path = os.path.join(target_directory, relative_file)
                if not os.path.isfile(target_file_path):
                    files_match = False
                    break
                with open(source_file_path, "rb") as sf, open(target_file_path, "rb") as tf:
                    if sf.read() != tf.read():
                        files_match = False
                        break
            if files_match:
                return "unchanged"

    if dry_run:
        return "updated"

    if is_managed:
        backup_directory = next_backup_path(target_directory)
        shutil.copytree(target_directory, backup_directory)
        shutil.rmtree(target_directory)
        adopted = True
        print(f"  Backed up managed skill before update: {backup_directory}")

    os.makedirs(target_directory, exist_ok=True)

    previous_files = []
    if not adopted and os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as manifest_file:
                previous_files = json.load(manifest_file).get("files", [])
        except Exception:
            previous_files = []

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

    with open(manifest_path, "w", encoding="utf-8") as manifest_file:
        json.dump(
            {"source": source_relative_prefix, "files": source_files},
            manifest_file,
            indent=2,
        )

    return "updated"


def sync_claude_code_skills(project_root, dry_run=False, adopt=False, target_scope="both"):
    """Mirror every portable .agent/skills/**/SKILL.md into Claude Code skills."""
    skills_source_root = os.path.join(project_root, ".agent", "skills")

    if not os.path.isdir(skills_source_root):
        print(f"  FAIL: Source not found: {skills_source_root}")
        return False

    skill_dirs = list(discover_skill_directories(skills_source_root))
    print(f"\nFound {len(skill_dirs)} portable skill(s) under .agent/skills/")

    total_ok = True
    for root_name, target_root in claude_code_target_roots(project_root, target_scope):
        print(f"\n📍 Target: Claude Code skills [{root_name}] ({target_root})")
        if not ensure_directory(target_root, dry_run):
            total_ok = False
            continue

        updated = unchanged = protected = 0
        for rel_dir, source_directory in skill_dirs:
            target_directory = os.path.join(target_root, *rel_dir.split("/"))
            result = sync_skill_directory(
                source_directory,
                target_directory,
                f".agent/skills/{rel_dir}",
                adopt,
                dry_run,
                CLAUDE_CODE_SKILL_SYNC_MARKER,
            )
            if result == "updated":
                updated += 1
            elif result == "unchanged":
                unchanged += 1
            else:
                print(f"  WARN: Preserved manually authored skill: {rel_dir}")
                protected += 1

        action = "Would sync" if dry_run else "Synced"
        print(f"  Done: {action} {updated} skills ({unchanged} unchanged, {protected} manually protected).")

    return total_ok


def codex_skills_root():
    """Return the Codex user skill root, honoring CODEX_HOME like sync_workflows.py."""
    codex_home = os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))
    return os.path.join(codex_home, "skills")


def find_flat_codex_duplicates(target_root, skill_dirs):
    """Find hand-copied skills sitting flat under the Codex root instead of nested.

    Codex accumulated top-level copies (~/.codex/skills/designing-ui/) of skills
    whose managed home is nested (~/.codex/skills/ui-ux-design/designing-ui/).
    No sync command could reach the flat copies, so they drift silently.
    """
    nested_basenames = {
        rel_dir.split("/")[-1]: rel_dir
        for rel_dir, _ in skill_dirs
        if "/" in rel_dir
    }

    duplicates = []
    if not os.path.isdir(target_root):
        return duplicates

    for entry in sorted(os.listdir(target_root)):
        flat_path = os.path.join(target_root, entry)
        if not os.path.isfile(os.path.join(flat_path, "SKILL.md")):
            continue
        if entry in nested_basenames:
            duplicates.append((entry, flat_path, nested_basenames[entry]))
    return duplicates


def prune_flat_codex_duplicates(duplicates, dry_run):
    """Back up then remove flat Codex duplicates that shadow a nested managed skill."""
    for entry, flat_path, nested_rel in duplicates:
        if dry_run:
            print(f"  Would prune flat duplicate: {entry} (managed at {nested_rel})")
            continue
        backup_directory = next_backup_path(flat_path)
        shutil.copytree(flat_path, backup_directory)
        shutil.rmtree(flat_path)
        print(f"  Pruned flat duplicate: {entry} -> backed up to {os.path.basename(backup_directory)}")


def sync_codex_skills(project_root, dry_run=False, adopt=False, prune_flat=False):
    """Mirror every portable .agent/skills/**/SKILL.md into Codex skills."""
    return codex_global_publish_retired()


def _legacy_sync_codex_skills(project_root, dry_run=False, adopt=False, prune_flat=False):
    """Historical implementation retained temporarily for reviewed cleanup work."""
    skills_source_root = os.path.join(project_root, ".agent", "skills")

    if not os.path.isdir(skills_source_root):
        print(f"  FAIL: Source not found: {skills_source_root}")
        return False

    skill_dirs = list(discover_skill_directories(skills_source_root))
    print(f"\nFound {len(skill_dirs)} portable skill(s) under .agent/skills/")

    target_root = codex_skills_root()
    print(f"\n📍 Target: Codex skills ({target_root})")
    if not ensure_directory(target_root, dry_run):
        return False

    updated = unchanged = protected = 0
    for rel_dir, source_directory in skill_dirs:
        target_directory = os.path.join(target_root, *rel_dir.split("/"))
        result = sync_skill_directory(
            source_directory,
            target_directory,
            f".agent/skills/{rel_dir}",
            adopt,
            dry_run,
            CODEX_SKILL_SYNC_MARKER,
        )
        if result == "updated":
            updated += 1
        elif result == "unchanged":
            unchanged += 1
        else:
            print(f"  WARN: Preserved manually authored skill: {rel_dir}")
            protected += 1

    action = "Would sync" if dry_run else "Synced"
    print(f"  Done: {action} {updated} skills ({unchanged} unchanged, {protected} manually protected).")

    duplicates = find_flat_codex_duplicates(target_root, skill_dirs)
    if duplicates:
        if prune_flat:
            prune_flat_codex_duplicates(duplicates, dry_run)
        else:
            print(f"\n  WARN: {len(duplicates)} flat duplicate(s) shadow a nested managed skill:")
            for entry, _, nested_rel in duplicates:
                print(f"    - {entry}  (managed copy lives at {nested_rel})")
            print("    Re-run with --prune-codex-flat to back them up and remove them.")

    return True


def sync_codex_assets(dry_run=False, adopt=False, prune_flat=False):
    """Legacy API retained so callers cannot publish global BALAI copies."""
    return codex_global_publish_retired()


def discover_persona_files(personas_root):
    """List (stem, absolute_path) for every portable persona file."""
    entries = []
    for filename in sorted(os.listdir(personas_root)):
        if not filename.endswith(".md"):
            continue
        stem = filename[:-3]
        if stem.lower() in PERSONA_EXCLUDE:
            continue
        entries.append((stem, os.path.join(personas_root, filename)))
    return entries


def extract_persona_description(content):
    """Pull a skill description from persona frontmatter or the Role line."""
    frontmatter, _ = parse_frontmatter(content)
    if frontmatter.get("description"):
        return frontmatter["description"].strip().strip("'\"")

    role_match = re.search(r'^>\s*\*\*Role\*\*:\s*(.+?)\s*$', content, re.MULTILINE)
    if role_match:
        return f"Adopt this persona ({role_match.group(1).strip()})."

    return None


def render_persona_skill(slug, description, source_content, source_path, sync_marker):
    """Wrap one portable BALAI persona in a target-native skill."""
    frontmatter = "\n".join((
        "---",
        f"name: persona-{slug}",
        f"description: {json.dumps(description)}",
        "---",
    ))
    _, body = parse_frontmatter(source_content)
    return "\n\n".join((
        frontmatter,
        sync_marker,
        source_marker(source_path, source_content),
        (body.strip() or source_content.strip()),
        "",
    ))


def sync_personas_into_root(persona_entries, target_root, label, adopt, dry_run, sync_marker):
    """Wrap every portable persona into one target skill root."""
    print(f"\n📍 Target: {label} ({target_root})")
    if not ensure_directory(target_root, dry_run):
        return False

    updated = unchanged = protected = 0
    for stem, source_path in persona_entries:
        slug = PERSONA_SLUG_OVERRIDES.get(stem.lower(), stem.lower())

        with open(source_path, "r", encoding="utf-8") as source_file:
            source_content = source_file.read()

        description = extract_persona_description(source_content) or f"Adopt the {slug} persona."
        rendered_skill = render_persona_skill(
            slug, description, source_content, f".agent/personas/{stem}.md", sync_marker,
        )

        skill_directory = os.path.join(target_root, f"persona-{slug}")
        target_path = os.path.join(skill_directory, "SKILL.md")

        existing_content = None
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8") as target_file:
                existing_content = target_file.read()

        if existing_content and sync_marker not in existing_content:
            if not adopt:
                print(f"  WARN: Preserved manually authored skill: persona-{slug}")
                protected += 1
                continue
            if dry_run:
                print(f"  Would adopt and back up: persona-{slug}")
            else:
                backup_path = next_backup_path(target_path)
                shutil.copy2(target_path, backup_path)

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
    print(f"  Done: {action} {updated} persona skills ({unchanged} unchanged, {protected} manually protected).")
    return True


def sync_claude_code_personas(project_root, dry_run=False, adopt=False, target_scope="both"):
    """Wrap every portable .agent/personas/*.md into a Claude Code persona skill."""
    personas_root = os.path.join(project_root, ".agent", "personas")

    if not os.path.isdir(personas_root):
        print(f"  FAIL: Source not found: {personas_root}")
        return False

    persona_entries = discover_persona_files(personas_root)
    print(f"\nFound {len(persona_entries)} portable persona(s) under .agent/personas/")

    total_ok = True
    for root_name, target_root in claude_code_target_roots(project_root, target_scope):
        ok = sync_personas_into_root(
            persona_entries,
            target_root,
            f"Claude Code persona skills [{root_name}]",
            adopt,
            dry_run,
            CLAUDE_CODE_SKILL_SYNC_MARKER,
        )
        total_ok = ok and total_ok

    return total_ok


def sync_codex_personas(project_root, dry_run=False, adopt=False):
    """Wrap every portable .agent/personas/*.md into a Codex persona skill."""
    return codex_global_publish_retired()


def _legacy_sync_codex_personas(project_root, dry_run=False, adopt=False):
    """Historical implementation retained temporarily for reviewed cleanup work."""
    personas_root = os.path.join(project_root, ".agent", "personas")

    if not os.path.isdir(personas_root):
        print(f"  FAIL: Source not found: {personas_root}")
        return False

    persona_entries = discover_persona_files(personas_root)
    print(f"\nFound {len(persona_entries)} portable persona(s) under .agent/personas/")

    return sync_personas_into_root(
        persona_entries,
        codex_skills_root(),
        "Codex persona skills",
        adopt,
        dry_run,
        CODEX_SKILL_SYNC_MARKER,
    )


def sync_claude_code_assets(dry_run=False, adopt=False, target_scope="both"):
    """Synchronize portable BALAI skills and personas into Claude Code."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    skills_ok = sync_claude_code_skills(project_root, dry_run=dry_run, adopt=adopt, target_scope=target_scope)
    personas_ok = sync_claude_code_personas(project_root, dry_run=dry_run, adopt=adopt, target_scope=target_scope)
    return skills_ok and personas_ok


def sync_skills(target_root=None, force_mode=False, sync_refs=True):
    """
    Synchronizes .agent/skills and .agent/protocols/references to a target directory.

    NOTE: Skills are now organized into category subdirectories:
      .agent/skills/
        ├── core-engineering/
        ├── ui-ux-design/
        ├── devops-and-ops/
        ├── meta-agent-tools/
        ├── specialized-domains/
        ├── skill_index_kairou.md
        ├── skill_index_sparks.md
        ├── skill_index_arc.md
        ├── skill_index_janitor.md
        └── skill_index_secondary.md

    The entire skills/ directory is copied recursively to preserve this structure.
    """

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    if target_root is None:
        target_root = os.getcwd()

    target_root = os.path.abspath(target_root)

    print(f"Starting Sync Skills Script")
    print(f"Project Root: {project_root}")
    print(f"Target Root:  {target_root}")
    if force_mode:
        print(f"FORCE MODE ENABLED.")
    print("-" * 40)

    if not preflight_portable_tree(project_root, force=force_mode):
        return False

    # 1. Sync References
    if sync_refs:
        src_refs = os.path.join(project_root, ".agent", "protocols", "references")
        dst_refs = os.path.join(target_root, "references")

        print(f"\nEvaluating 'references':")
        if os.path.exists(src_refs):
            try:
                shutil.copytree(src_refs, dst_refs, dirs_exist_ok=True)
                print(f"  OK: Successfully synced 'references'")
            except Exception as e:
                print(f"  FAIL: Error syncing 'references': {e}")
        else:
            print(f"  FAIL: Source not found: {src_refs}")
    else:
        print("\nSkipping 'references' sync (disabled).")

    # 2. Sync Skills — Full Recursive Copy
    src_skills = os.path.join(project_root, ".agent", "skills")
    dst_skills = os.path.join(target_root, "skills")

    print(f"\nEvaluating 'skills':")
    if not os.path.exists(src_skills):
        print(f"  FAIL: Source not found: {src_skills}")
        return

    start_time = time.time()

    print(f"\nSyncing 'skills' (recursive — includes category subdirs and skill indexes)...")
    try:
        shutil.copytree(src_skills, dst_skills, dirs_exist_ok=True)
        elapsed = time.time() - start_time

        # Count top-level items for a useful summary
        categories = [d for d in os.listdir(src_skills) if os.path.isdir(os.path.join(src_skills, d))]
        indexes = [f for f in os.listdir(src_skills) if f.startswith("skill_index_") and f.endswith(".md")]
        print(f"  OK: Synced {len(categories)} category folder(s) and {len(indexes)} skill index file(s) in {elapsed:.1f}s.")
    except Exception as e:
        print(f"  FAIL: Failed to sync skills: {e}")

    print("-" * 40)
    print(f"Skills Sync Complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync Skills & References")
    parser.add_argument("target", nargs="?", default=None, help="Target directory")
    parser.add_argument("--force", action="store_true", help="Force sync ignoring validation errors")
    parser.add_argument("--copilot", action="store_true", help="Sync to ~/.copilot/skills (skips references)")
    parser.add_argument("--claude-code", action="store_true", help="Sync all skills and personas into Claude Code")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview Claude Code changes without writing files",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Read-only check that managed Claude Code skills match their recorded source hash.",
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
        pass # Older python or specific environments

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    if args.verify:
        if not args.claude_code:
            parser.error("--verify requires --claude-code")
        success = True
        if args.claude_code:
            for label, target_root in claude_code_target_roots(project_root, args.claude_code_scope):
                success = verify_managed_targets(
                    project_root,
                    target_root,
                    CLAUDE_CODE_SKILL_SYNC_MARKER,
                    f"Claude Code skill sync [{label}]",
                ) and success
        sys.exit(0 if success else 1)

    if args.claude_code:
        if not preflight_portable_tree(project_root, force=args.force):
            sys.exit(1)
        try:
            success = True
            if args.claude_code:
                success = sync_claude_code_assets(
                    args.dry_run, args.adopt_claude_code, args.claude_code_scope
                ) and success
        except KeyboardInterrupt:
            print("\n🛑 Operation cancelled by user.")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Fatal Error: {e}")
            sys.exit(1)
        sys.exit(0 if success else 1)

    target_root = args.target
    do_sync_refs = True

    if args.copilot:
        target_root = os.path.expanduser("~/.copilot")
        do_sync_refs = False
        print(f"🤖  Targeting Copilot Directory: {target_root}")
        
        # Ensure the .copilot directory itself exists
        if not os.path.exists(target_root):
            try:
                os.makedirs(target_root)
                print(f"  ✅ Created missing directory: {target_root}")
            except Exception as e:
                print(f"  ❌ Failed to create directory {target_root}: {e}")
                sys.exit(1)

    try:
        success = sync_skills(target_root, args.force, do_sync_refs)
        sys.exit(0 if success is not False else 1)
    except KeyboardInterrupt:
        print("\n🛑 Operation cancelled by user.")
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
