import os
import shutil
import sys

# Windows consoles default to cp1252, which cannot encode the status emojis
# below. Force UTF-8 so a boot never dies on a print (mirrors the sync scripts).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass


CODEX_BRIDGE_TEMPLATE = os.path.join(".agent", "templates", "codex_AGENTS.md")
ATHENA_ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(ATHENA_ROOT, "scripts")


def _load_sync_helpers():
    """Import the sync generators lazily so a missing/broken script never blocks
    the core .agent copy. Returns a dict of callables, or None on failure."""
    if SCRIPTS_DIR not in sys.path:
        sys.path.insert(0, SCRIPTS_DIR)
    try:
        from sync_skills import sync_claude_code_skills, sync_claude_code_personas
        from sync_workflows import sync_claude_code_workflows
        from sync_global_rules import render_claude_code_global_rules
        from build_codex_dispatchers import build_codex_project_skill_pointers
        return {
            "skills": sync_claude_code_skills,
            "personas": sync_claude_code_personas,
            "workflows": sync_claude_code_workflows,
            "render_rules": render_claude_code_global_rules,
            "codex_skills": build_codex_project_skill_pointers,
        }
    except Exception as error:
        print(f"  ⚠️  Could not import sync helpers; Claude Code setup skipped: {error}")
        return None


def ensure_codex_bridge(project_root):
    """Create the thin project-level Codex bridge without replacing user rules."""
    template_path = os.path.join(project_root, CODEX_BRIDGE_TEMPLATE)
    target_path = os.path.join(project_root, "AGENTS.md")

    if os.path.exists(target_path):
        print(f"  -> Preserved existing Codex instructions: {target_path}")
        print(f"     BALAI bridge template remains at {template_path}")
        return

    if not os.path.isfile(template_path):
        print(f"  ⚠️  Codex bridge template missing: {template_path}")
        return

    try:
        shutil.copyfile(template_path, target_path)
        print(f"✅ Created Codex bridge: {target_path}")
    except OSError as error:
        print(f"❌ Error creating Codex bridge: {error}")


def ensure_claude_bridge(project_root, helpers):
    """Create the project CLAUDE.md from the copied global_instructions.md.

    Uses the same Antigravity-stripping renderer as sync_global_rules.py so the
    project rulebook matches Claude Code's permission model. Preserves an
    existing CLAUDE.md — the project owner merges by hand, mirroring AGENTS.md.
    """
    target_path = os.path.join(project_root, "CLAUDE.md")
    source_rules = os.path.join(project_root, ".agent", "global_instructions.md")

    if os.path.exists(target_path):
        print(f"  -> Preserved existing CLAUDE.md: {target_path}")
        print(f"     Add `@.agent/global_instructions.md` or merge BALAI rules by hand.")
        return

    if not helpers:
        print("  ⚠️  Sync helpers unavailable; CLAUDE.md bridge not created.")
        return

    if not os.path.isfile(source_rules):
        print(f"  ⚠️  Missing {source_rules}; CLAUDE.md bridge not created.")
        return

    try:
        with open(source_rules, "r", encoding="utf-8") as source_file:
            content = source_file.read()
        rendered = helpers["render_rules"](content, ".agent/global_instructions.md")
        with open(target_path, "w", encoding="utf-8", newline="\n") as target_file:
            target_file.write(rendered)
        print(f"✅ Created CLAUDE.md bridge: {target_path}")
    except Exception as error:
        print(f"❌ Error creating CLAUDE.md bridge: {error}")


def generate_claude_skills(project_root, helpers):
    """Generate <project>/.claude/skills from the project's own copied .agent/.

    Calls the sync generators with the TARGET as project_root, so they read the
    freshly-copied .agent/ and write the target's .claude/skills. Called directly
    (not via the CLI wrappers), so the reference validator does not gate a boot.
    """
    if not helpers:
        print("  ⚠️  Sync helpers unavailable; .claude/skills not generated.")
        return

    workflow_dir = os.path.join(project_root, ".agent", "workflows")
    try:
        helpers["skills"](project_root, target_scope="project")
        helpers["personas"](project_root, target_scope="project")
        helpers["workflows"](project_root, workflow_dir, target_scope="project")
        print("✅ Generated .claude/skills (workflows + personas + skills)")
    except Exception as error:
        print(f"❌ Error generating .claude/skills: {error}")


def generate_codex_skills(project_root, helpers):
    """Generate native Codex skill entries in the target project."""
    if not helpers:
        print("  ⚠️  Sync helpers unavailable; Codex project skills not generated.")
        return
    try:
        helpers["codex_skills"](project_root)
    except Exception as error:
        print(f"❌ Error generating Codex project skills: {error}")


def ensure_gitignore(project_root):
    """Ignore the generated .claude/skills/ so the build artifact never gets
    committed or hand-edited — keeping .agent/ the single thing anyone touches.

    Idempotent (safe on every re-boot). Skips the source BALAI repo, which
    intentionally commits its own .claude/skills/ to self-host.
    """
    if os.path.normpath(os.path.abspath(project_root)) == os.path.normpath(ATHENA_ROOT):
        print("  -> Source BALAI repo: leaving .gitignore as-is (self-hosts .claude/skills/).")
        return

    gitignore_path = os.path.join(project_root, ".gitignore")
    existing = ""
    if os.path.isfile(gitignore_path):
        with open(gitignore_path, "r", encoding="utf-8") as gitignore_file:
            existing = gitignore_file.read()

    if ".claude/skills" in existing:
        print("  -> .gitignore already ignores .claude/skills/")
        return

    prefix = "" if (not existing or existing.endswith("\n")) else "\n"
    block = (
        f"{prefix}\n"
        "# BALAI: generated Claude Code skills — build artifact of .agent/.\n"
        "# Do not hand-edit or commit; rebuild with boot_agent.py.\n"
        ".claude/skills/\n"
    )
    try:
        with open(gitignore_path, "a", encoding="utf-8") as gitignore_file:
            gitignore_file.write(block)
        print(f"✅ Ignored .claude/skills/ in {gitignore_path}")
    except OSError as error:
        print(f"  ⚠️  Could not update .gitignore: {error}")


def boot_project(project_root):
    """
    Initializes a project with BALAI OS — ready for BOTH Codex and Claude Code.

    Copies .agent/ (the single source), then generates the thin native bridges:
      - AGENTS.md   -> Codex reads .agent/ directly
      - .agents/skills/ -> Codex project skill pointers built from .agent/
      - CLAUDE.md   -> Claude Code rulebook (Antigravity-stripped)
      - .claude/skills/ -> Claude Code slash commands + skills, built from .agent/

    Re-run any time after adding/renaming a skill or workflow to refresh both.

    USAGE:
      python boot_agent.py "C:/Path/To/Your/Project"
      (no path = install into the current directory)
    """
    print(f"Booting BALAI OS Agent in: {project_root}")

    src_agent = os.path.join(ATHENA_ROOT, ".agent")
    target_agent = os.path.join(project_root, ".agent")
    target_logs = os.path.join(project_root, "logs", "sessions")

    if not os.path.exists(src_agent):
        print(f"❌ Error: Source .agent folder not found at {src_agent}")
        return

    # 1. Copy the single source of truth.
    print("📦 Copying .agent folder...")
    try:
        if os.path.exists(target_agent):
            print("  -> Target .agent folder already exists. Merging/Overwriting...")
        shutil.copytree(src_agent, target_agent, dirs_exist_ok=True)
        print(f"✅ Successfully copied .agent to {target_agent}")
    except Exception as error:
        print(f"❌ Error copying .agent folder: {error}")
        return

    helpers = _load_sync_helpers()

    # 2. Codex bridge and native project skills.
    ensure_codex_bridge(project_root)
    print("🛠️  Generating Codex project skills from .agent/...")
    generate_codex_skills(project_root, helpers)

    # 3. Claude Code rulebook bridge.
    ensure_claude_bridge(project_root, helpers)

    # 4. Claude Code slash commands + skills, generated from the copied .agent/.
    print("🛠️  Generating Claude Code skills from .agent/...")
    generate_claude_skills(project_root, helpers)

    # 5. Keep the generated copy out of version control (build artifact).
    ensure_gitignore(project_root)

    # 6. Logs directory.
    if not os.path.exists(target_logs):
        os.makedirs(target_logs)
        print(f"✅ Created directory: {target_logs}")
    else:
        print(f"  -> Logs directory already exists at {target_logs}")

    print("\n✨ Agent Boot Complete — Codex and Claude Code are both ready.")
    print("   Tip: restart the Claude Code session in the project so it re-scans skills.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # A path passed as "...\dir\" leaves a stray quote on Windows because the
        # trailing backslash escapes the closing quote. Strip quotes and normalize.
        target_dir = os.path.normpath(sys.argv[1].strip().strip('"').strip("'"))
    else:
        target_dir = os.getcwd()
        print(f"ℹ️  No path provided. Installing into CURRENT directory: {target_dir}")
        print("💡 Tip: To install elsewhere, run: python boot_agent.py <path_to_project>")

    boot_project(target_dir)
