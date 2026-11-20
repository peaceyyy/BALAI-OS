import os
import re
import shutil
import argparse
import sys
import hashlib

from sync_validation import preflight_portable_tree


CLAUDE_CODE_SYNC_MARKER = "<!-- Managed by BALAI Claude Code global rules sync. -->"
CLAUDE_CODE_IMPORT_LINE = "@~/.claude/BALAI.md"

# Antigravity-only bullets that actively conflict with Claude Code's native
# permission-prompt tool model. Matched by heading text, not section number,
# since the source has a pre-existing duplicate "## 3." heading.
CLAUDE_CODE_STRIP_PATTERNS = (
    r'- Never at all costs run anything on the terminal or the Powershell on your own accord\..*?(?=\n\n- |\n\n## )',
    r'- \*\*🚨 CRITICAL: Terminal Blindness & Phantom Quote Workaround\*\*.*?(?=\n\n- |\n\n## )',
)


def source_marker(source_path, content):
    """Return a stable marker that exposes the portable source and its revision."""
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return f"<!-- Source: {source_path} | SHA256: {digest} -->"


def next_backup_path(path):
    """Return a non-destructive backup path for an adopted target."""
    candidate = f"{path}.pre-balai-sync.bak"
    index = 1
    while os.path.exists(candidate):
        candidate = f"{path}.pre-balai-sync.{index}.bak"
        index += 1
    return candidate


def render_claude_code_global_rules(source_content, source_path):
    """Strip Antigravity-only sections and wrap with Claude Code sync provenance."""
    body = source_content
    for pattern in CLAUDE_CODE_STRIP_PATTERNS:
        body = re.sub(pattern, '', body, flags=re.DOTALL)
    body = re.sub(r'\n{3,}', '\n\n', body).strip()

    footer = (
        "## Claude Code Notes\n\n"
        "This file is generated from `.agent/global_instructions.md` by "
        "`python scripts/sync_global_rules.py --claude-code`. Do not hand-edit it — "
        "edit the portable source and re-run the sync. See "
        "`.agent/adapters/claude-code.md` for the full Claude Code adapter: "
        "workflow/persona/skill mapping, MCP policy, and known friction."
    )

    return "\n\n".join((
        CLAUDE_CODE_SYNC_MARKER,
        source_marker(source_path, source_content),
        body,
        footer,
        "",
    ))


def sync_claude_code_global_rules(dry_run=False, link=False):
    """Sync global_instructions.md into project CLAUDE.md and a user-level BALAI.md."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    src_rules = os.path.join(project_root, ".agent", "global_instructions.md")

    if not os.path.exists(src_rules):
        print(f"\n❌ ERROR: Source file not found at {src_rules}")
        return False

    with open(src_rules, "r", encoding="utf-8") as source_file:
        source_content = source_file.read()

    rendered = render_claude_code_global_rules(source_content, ".agent/global_instructions.md")

    targets = (
        ("Project CLAUDE.md", os.path.join(project_root, "CLAUDE.md")),
        ("User BALAI.md", os.path.expanduser("~/.claude/BALAI.md")),
    )

    success = True
    for name, dst_path in targets:
        print(f"\n🎯 Target ({name}): {dst_path}")
        existing = None
        if os.path.exists(dst_path):
            with open(dst_path, "r", encoding="utf-8") as f:
                existing = f.read()

        if existing == rendered:
            print("✅ Already up to date")
            continue

        if dry_run:
            print("  Would write updated content")
            continue

        try:
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            if existing is not None:
                backup_path = next_backup_path(dst_path)
                shutil.copy2(dst_path, backup_path)
                print(f"  Backed up existing target: {backup_path}")
            with open(dst_path, "w", encoding="utf-8") as f:
                f.write(rendered)
            print("✅ Synced successfully")
        except Exception as e:
            print(f"❌ Failed to sync: {e}")
            success = False

    user_claude_md = os.path.expanduser("~/.claude/CLAUDE.md")
    if link:
        existing_personal = ""
        if os.path.exists(user_claude_md):
            with open(user_claude_md, "r", encoding="utf-8") as f:
                existing_personal = f.read()

        if CLAUDE_CODE_IMPORT_LINE in existing_personal:
            print(f"\n✅ {user_claude_md} already imports BALAI.md")
        elif dry_run:
            print(f"\n  Would back up and append import line to {user_claude_md}")
        else:
            try:
                if existing_personal:
                    backup_path = next_backup_path(user_claude_md)
                    shutil.copy2(user_claude_md, backup_path)
                    print(f"  Backed up personal CLAUDE.md: {backup_path}")
                os.makedirs(os.path.dirname(user_claude_md), exist_ok=True)
                addition = f"\n\n## BALAI OS\n\nSee {CLAUDE_CODE_IMPORT_LINE}\n"
                with open(user_claude_md, "a" if existing_personal else "w", encoding="utf-8") as f:
                    f.write(addition if existing_personal else addition.lstrip())
                print(f"✅ Linked BALAI.md from {user_claude_md}")
            except Exception as e:
                print(f"❌ Failed to link {user_claude_md}: {e}")
                success = False
    else:
        print(
            f"\nℹ️  To make BALAI OS global rules load automatically in every project, "
            f"add this line to {user_claude_md}:\n  {CLAUDE_CODE_IMPORT_LINE}\n"
            f"(or re-run with --link to do this automatically, with a backup)."
        )

    return success


def sync_global_rules(target=None, dry_run=False):
    """
    Syncs the Global Rules to specified targets.
    target: 'antigravity', 'copilot', or None (both)
    """
    
    print("=" * 60)
    print("🌐 SYNCING GLOBAL RULES")
    print("=" * 60)

    # Source: The Single Source of Truth
    # Located in .agent/global_instructions.md relative to the project root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_rules = os.path.join(base_dir, ".agent", "global_instructions.md")
    
    if not os.path.exists(src_rules):
        print(f"\n❌ ERROR: Source file not found at {src_rules}")
        return False

    targets = []
    
    # 1. Antigravity Global Rules
    # Directory: %USERPROFILE%\.gemini
    antigravity_dir = os.path.expandvars(r"%USERPROFILE%\.gemini")
    
    # 2. VS Code Copilot Rules
    # Directory: %APPDATA%\Code\User\.github
    vscode_github_dir = os.path.expandvars(r"%APPDATA%\Code\User\.github")

    # Define targets based on arguments
    if target == "antigravity" or target is None:
        targets.append({
            "name": "Antigravity Global Rules",
            "dir": antigravity_dir,
            "filename": "GEMINI.md" 
        })
        
    if target == "copilot" or target is None:
        targets.append({
            "name": "VS Code Copilot Rules",
            "dir": vscode_github_dir,
            "filename": "copilot-instructions.md"
        })

    success = True
    
    for t in targets:
        dst_dir = t["dir"]
        dst_file = os.path.join(dst_dir, t["filename"])
        
        print(f"\n📂 Source: {src_rules}")
        print(f"🎯 Target ({t['name']}): {dst_file}")
        
        try:
            # Read source content before touching the target. This keeps
            # --dry-run a total no-write contract for every adapter.
            with open(src_rules, 'r', encoding='utf-8') as f_src:
                content = f_src.read()

            if dry_run:
                print("  Would back up an existing target and write updated content")
                continue

            # Ensure directory exists only for a real write.
            os.makedirs(dst_dir, exist_ok=True)

            if os.path.exists(dst_file):
                backup_path = next_backup_path(dst_file)
                shutil.copy2(dst_file, backup_path)
                print(f"  Backed up existing target: {backup_path}")
            
            # Write to destination
            with open(dst_file, 'w', encoding='utf-8') as f_dst:
                f_dst.write(content)
                
            print(f"✅ Synced successfully to {t['name']}")
            
        except Exception as e:
            print(f"❌ Failed to sync to {t['name']}: {e}")
            success = False

    return success

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync Global Rules (GEMINI.md / global_instructions.md)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--antigravity", action="store_true", help="Sync only to Antigravity global rules")
    group.add_argument("--copilot", action="store_true", help="Sync only to VS Code Copilot rules")
    group.add_argument("--claude-code", action="store_true", help="Sync to project CLAUDE.md and user ~/.claude/BALAI.md")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files for every supported target")
    parser.add_argument("--force", action="store_true", help="Continue despite portable-source validation errors")
    parser.add_argument(
        "--link",
        action="store_true",
        help="Back up and append an import line to ~/.claude/CLAUDE.md so BALAI.md loads globally (Claude Code only).",
    )

    args = parser.parse_args()

    try:
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    if args.link and not args.claude_code:
        parser.error("--link requires --claude-code")

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not preflight_portable_tree(project_root, force=args.force):
        sys.exit(1)

    if args.claude_code:
        run_success = sync_claude_code_global_rules(dry_run=args.dry_run, link=args.link)
        print("\n" + "=" * 60)
        print("✨ Done." if run_success else "⚠️  Sync incomplete.")
        print("=" * 60)
        sys.exit(0 if run_success else 1)

    target = None
    if args.antigravity:
        target = "antigravity"
    elif args.copilot:
        target = "copilot"

    run_success = sync_global_rules(target, dry_run=args.dry_run)

    print("\n" + "=" * 60)
    if run_success:
        print("✨ Done.")
    else:
        print("⚠️  Sync incomplete.")
    print("=" * 60)
