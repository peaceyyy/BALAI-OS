"""Shared, non-writing preflight and provenance checks for BALAI sync scripts.

The portable `.agent/` tree is the source of truth.  Its references use a
deliberate project-root convention: a static `.agent/...` path is resolved from
the BALAI project root, not from the markdown file that mentions it.  Adapters
may compile that contract later, but must not silently treat those paths as
target-relative links.
"""

import hashlib
import os
import re


MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
BACKTICK_AGENT_PATH_RE = re.compile(r"`(\.agent/[^`\r\n]+)`")
SOURCE_MARKER_RE = re.compile(
    r"<!-- Source: (?P<source>[^|]+) \| SHA256: (?P<digest>[0-9a-f]{64}) -->"
)
WINDOWS_ILLEGAL_FILENAME_CHARS = set('<>:"/\\|?*')
NON_LITERAL_PATH_CHARS = set("*[]<>{}$")


def _is_static_path(path):
    return bool(path) and not any(char in path for char in NON_LITERAL_PATH_CHARS)


def _within(path, root):
    try:
        return os.path.commonpath((os.path.abspath(path), os.path.abspath(root))) == os.path.abspath(root)
    except ValueError:
        return False


def _markdown_references(content):
    """Yield literal markdown or backticked portable paths with their source kind."""
    for match in BACKTICK_AGENT_PATH_RE.finditer(content):
        yield "portable", match.group(1).strip()

    for match in MARKDOWN_LINK_RE.finditer(content):
        target = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
        if not target or target.startswith(("#", "http://", "https://", "mailto:", "data:")):
            continue
        yield "markdown", target.split("#", 1)[0]


def validate_portable_tree(project_root):
    """Return all source-tree errors that must block a safe sync.

    Dynamic examples such as `.agent/skills/**/SKILL.md` are documentation,
    not concrete dependencies, so they are intentionally excluded.  Concrete
    `.agent/...` references are project-root relative; other markdown links
    retain normal file-relative markdown semantics.
    """
    agent_root = os.path.join(project_root, ".agent")
    errors = []
    if not os.path.isdir(agent_root):
        return [f"Missing portable source tree: {agent_root}"]

    for current_root, dirs, files in os.walk(agent_root):
        for entry in [*dirs, *files]:
            if entry != entry.strip() or entry.endswith(".") or any(char in entry for char in WINDOWS_ILLEGAL_FILENAME_CHARS):
                rel_path = os.path.relpath(os.path.join(current_root, entry), project_root)
                errors.append(f"Illegal Windows source filename: {rel_path}")

        for filename in files:
            if not filename.lower().endswith(".md"):
                continue
            source_path = os.path.join(current_root, filename)
            relative_source = os.path.relpath(source_path, project_root)
            try:
                with open(source_path, "r", encoding="utf-8") as source_file:
                    content = source_file.read()
            except OSError as error:
                errors.append(f"Cannot read {relative_source}: {error}")
                continue

            for kind, reference in _markdown_references(content):
                if not _is_static_path(reference):
                    continue
                if kind == "portable" or reference.startswith(".agent/"):
                    candidate = os.path.join(project_root, reference.replace("/", os.sep))
                    expected_root = project_root
                elif os.path.isabs(reference):
                    # Absolute filesystem links are host-specific and cannot be
                    # validated or ported safely by this repository.
                    errors.append(f"Host-specific absolute link in {relative_source}: {reference}")
                    continue
                else:
                    candidate = os.path.join(current_root, reference.replace("/", os.sep))
                    expected_root = project_root

                if not _within(candidate, expected_root):
                    errors.append(f"Escaping reference in {relative_source}: {reference}")
                elif not os.path.exists(candidate):
                    errors.append(f"Missing reference in {relative_source}: {reference}")

    return errors


def preflight_portable_tree(project_root, force=False):
    """Print source errors and return whether a sync may continue."""
    errors = validate_portable_tree(project_root)
    if not errors:
        print("✅ Portable source references and filenames passed validation.")
        return True

    print(f"❌ Portable source validation found {len(errors)} error(s):")
    for error in errors:
        print(f"  - {error}")
    if force:
        print("⚠️  Force mode enabled. Continuing despite portable-source errors.")
        return True
    print("⛔ Sync aborted. Fix the portable source or run with --force to override.")
    return False


def verify_managed_targets(project_root, target_root, sync_marker, label):
    """Check recorded source hashes without writing target files."""
    if not os.path.isdir(target_root):
        print(f"❌ {label}: target root does not exist: {target_root}")
        return False

    checked = 0
    failures = []
    for current_root, _, files in os.walk(target_root):
        if "SKILL.md" not in files:
            continue
        target_path = os.path.join(current_root, "SKILL.md")
        try:
            with open(target_path, "r", encoding="utf-8") as target_file:
                content = target_file.read()
        except OSError as error:
            failures.append(f"Cannot read {target_path}: {error}")
            continue
        if sync_marker not in content:
            continue
        checked += 1
        marker = SOURCE_MARKER_RE.search(content)
        if not marker:
            failures.append(f"Missing provenance marker: {target_path}")
            continue
        source_rel = marker.group("source").strip()
        source_path = os.path.join(project_root, source_rel.replace("/", os.sep))
        if not _within(source_path, project_root) or not os.path.isfile(source_path):
            failures.append(f"Missing recorded source for {target_path}: {source_rel}")
            continue
        with open(source_path, "rb") as source_file:
            current_hash = hashlib.sha256(source_file.read()).hexdigest()
        if current_hash != marker.group("digest"):
            failures.append(f"Stale managed target: {target_path} (source changed: {source_rel})")

    if failures:
        print(f"❌ {label}: {len(failures)} provenance issue(s) across {checked} managed target(s):")
        for failure in failures:
            print(f"  - {failure}")
        return False
    print(f"✅ {label}: {checked} managed target(s) match their recorded portable source hash.")
    return True
