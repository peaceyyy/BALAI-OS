# BALAI OS — Script Reference Guide

This document explains how to call each script in `scripts/` from the terminal.

All commands should be run from the **project root** (the folder containing `.agent/`).

> [!IMPORTANT]
> These scripts sync files to your local IDE tools for **reference and exploration**. They do **not** auto-import or activate anything. Copilot, for example, surfaces synced files only when you manually reference them in a chat or invoke a slash command.

---

## Where Files End Up

The scripts push files to the following platform-specific locations on your machine.
Replace `<username>` with your Windows username (e.g. `Peace`).

| Content                    | Copilot Target Path                                                             |
| -------------------------- | ------------------------------------------------------------------------------- |
| Global Instructions        | `C:\Users\<username>\AppData\Roaming\Code\User\.github\copilot-instructions.md` |
| Workflows (Slash Commands) | `C:\Users\<username>\AppData\Roaming\Code\User\workflows\`                      |
| Personas (Prompts)         | `C:\Users\<username>\AppData\Roaming\Code\User\prompts\`                        |
| Skills                     | `C:\Users\<username>\.copilot\skills\`                                          |
| Protocols & References     | _(synced to a target folder of your choice — see below)_                        |

Claude Code (`--claude-code` on `sync_workflows.py` / `sync_skills.py` /
`sync_global_rules.py`) defaults to project-local outputs. User-level Claude
paths are reserved for personal, cross-project capabilities. See
`.agent/adapters/claude-code.md`.

---

## Scripts

### `sync_global_rules.py`

Pushes `global_instructions.md` to your IDE global rules files.

```bash
# Push to both Antigravity (GEMINI.md) and Copilot (copilot-instructions.md)
python scripts/sync_global_rules.py

# Push to Copilot only
python scripts/sync_global_rules.py --copilot

# Push to Antigravity only
python scripts/sync_global_rules.py --antigravity

# Push to Claude Code: project CLAUDE.md + user ~/.claude/BALAI.md
python scripts/sync_global_rules.py --claude-code
```

**What it writes:**

- `%USERPROFILE%\.gemini\GEMINI.md` (Antigravity)
- `%APPDATA%\Code\User\.github\copilot-instructions.md` (Copilot)
- `<repo>\CLAUDE.md` and `%USERPROFILE%\.claude\BALAI.md` (Claude Code)

> [!NOTE]
> `--claude-code` strips the Antigravity-only terminal workaround section
> before writing (it would conflict with Claude Code's own permission-prompt
> model). It never touches your personal `~/.claude/CLAUDE.md` directly —
> pass `--link` to have it back that file up and append a single
> `@~/.claude/BALAI.md` import line, or add that line yourself. Add
> `--dry-run` to preview.

---

### `sync_workflows.py`

Pushes `.agent/workflows/*.md` to your IDE workflow directories.

```bash
# Push to both Antigravity and Copilot
python scripts/sync_workflows.py

# Push to Copilot only
python scripts/sync_workflows.py --copilot

# Push to Antigravity only
python scripts/sync_workflows.py --antigravity

# Sync every workflow into Claude Code skills (project-only by default)
python scripts/sync_workflows.py --claude-code

# Force sync even if validation fails (missing description: field)
python scripts/sync_workflows.py --force
```

**Codex:** Bootstrapping creates a root `AGENTS.md` bridge and builds thin
global workflow dispatchers under `~/.codex/skills/workflow-prompts/`. The
dispatchers make persistent Codex commands visible, then direct Codex to read
the active project's `.agent/workflows/<name>.md`. They never contain workflow
bodies or run a Python resolver when invoked.

```bash
python boot_agent.py "C:\Path\To\YourProject"
```

The former `--codex` full-copy flags were removed. To rebuild only the thin
dispatcher index outside a normal boot, run:

```bash
python scripts/build_codex_dispatchers.py "C:\Path\To\YourProject"
```

It can prune only stale dispatcher files it previously marked under
`workflow-prompts/`; it preserves unmarked legacy copies in place and does not
alter personal skills. Building the index is a setup action. After changing
the generator, existing installed dispatchers must be rebuilt before their
instructions change; restarting Codex alone only reloads the old files.

**What it writes:**

- `%APPDATA%\Code\User\workflows\<name>.prompt.md` (Copilot slash commands)
- `%USERPROFILE%\.gemini\antigravity\global_workflows\<name>.md` (Antigravity)

> [!NOTE]
> The script automatically rewrites frontmatter to match what each platform expects. Copilot gets `name`, `description`, and `argument-hint` (if previously set). Existing `argument-hint` values in Copilot target files are preserved on re-sync.

`--claude-code` writes workflow skills to the project-local `.claude/skills/`
by default. The user-level scope remains an explicit personal-tier override,
not a BALAI default.

```bash
# Sync to project .claude/skills (default)
python scripts/sync_workflows.py --claude-code

# Restrict to one target
python scripts/sync_workflows.py --claude-code --claude-code-scope project
python scripts/sync_workflows.py --claude-code --claude-code-scope user

# Preview first
python scripts/sync_workflows.py --claude-code --dry-run

# Adopt (back up + replace) a manually authored Claude Code skill
python scripts/sync_workflows.py --claude-code --adopt-claude-code
```

**What it writes:**

- `.claude/skills/workflow-<name>/SKILL.md` (project by default)

See `.agent/adapters/claude-code.md` for the full mapping and rationale.

---

### `sync_skills.py`

Pushes the entire `.agent/skills/` folder (including all category subdirectories and `skill_index_*.md` files) to a target.

```bash
# Push to ~/.copilot/skills (skips references/)
python scripts/sync_skills.py --copilot

# Push to a custom directory
python scripts/sync_skills.py "C:\Path\To\Target"

# Force sync
python scripts/sync_skills.py --copilot --force
```

**What it writes to `~/.copilot/skills/`:**

```
skills/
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
```

**Codex:** Project `AGENTS.md` routes direct reads of `.agent/skills/`,
`.agent/personas/`, and `.agent/workflows/`. Only workflow dispatchers are
generated globally, under `~/.codex/skills/workflow-prompts/`; no BALAI skill,
persona, or workflow body is exported there. Existing legacy global copies are
retained pending the backup-preserving cleanup review.

**Claude Code:** `--claude-code` mirrors every `.agent/skills/**/SKILL.md`
1:1 (preserving category directories, `skill_index_*.md` excluded — Claude
Code auto-invokes skills by description and doesn't need the index
indirection) and also wraps every `.agent/personas/*.md` into a
`persona-<slug>/SKILL.md` skill. Same `--claude-code-scope`,
`--dry-run`, and `--adopt-claude-code` flags as `sync_workflows.py`.

```bash
python scripts/sync_skills.py --claude-code
python scripts/sync_skills.py --claude-code --claude-code-scope project --dry-run
```

Writes `.claude/skills/<category>/<name>/SKILL.md` and
`.claude/skills/persona-<slug>/SKILL.md` under the project root by default. A
per-skill `.balai-managed-files.json` manifest tracks
which files are sync-managed so stale files get cleaned up on re-sync
without touching manually authored skills.

---

### `sync_protocols.py`

Pushes `.agent/protocols/` (which contains both `guidelines/` and `references/`) to a target directory.

```bash
# Push to a custom directory (e.g. a project you're working in)
python scripts/sync_protocols.py "C:\Path\To\YourProject\.agent"

# Push to ~/.copilot (for Copilot reference access)
python scripts/sync_protocols.py --copilot

# Push to current working directory
python scripts/sync_protocols.py
```

**What it writes:**

```
protocols/
  ├── guidelines/            <- cognitive protocols 01-20 + guideline_index.md
  └── references/
        ├── llms.txt
        ├── learning_profile.md
        └── code-documentation/
```

---

## Typical Full Sync (First-Time Setup)

Run all scripts in sequence to push everything to Copilot at once:

```bash
python scripts/sync_global_rules.py --copilot
python scripts/sync_workflows.py --copilot
python scripts/sync_skills.py --copilot
```

Protocols are not pushed automatically to Copilot by default — they are bootstrapped into individual projects via `boot_agent.py` instead.

---

## Bootstrapping a New Project

`boot_agent.py` copies the entire `.agent/` folder into a target project root. This is the recommended way to initialize BALAI OS in a new workspace.

```bash
python boot_agent.py "C:\Path\To\YourProject"
```

This copies personas, skills, guidelines, references, workflows, templates, and global instructions into the target project's `.agent/` directory.
