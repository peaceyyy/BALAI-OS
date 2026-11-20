# BALAI OS Adapter Layer

The adapter layer separates BALAI OS intent from platform-specific execution.

Core BALAI files define what an agent should do: personas, workflows, skills,
protocols, approval gates, and verification expectations. Adapter files define
how those same expectations should be carried out in a specific agent runtime.

Use this folder when a rule depends on the host tool rather than BALAI itself.

## Current Adapters

| Adapter | Status | Purpose |
| --- | --- | --- |
| `antigravity.md` | Native | Documents the original BALAI OS runtime assumptions. |
| `codex.md` | Draft | Maps BALAI OS behavior onto Codex Desktop constraints. |
| `claude-code.md` | Active | Maps BALAI OS onto Claude Code's skills/CLAUDE.md/settings.json model. |

## BALAI Multi-Agent Roles

BALAI OS is used across three agent runtimes at once, and in practice they
have settled into distinct roles in a pipeline rather than three copies of
the same generalist agent. This is an observed usage pattern, not a hard
restriction — any agent can still do any task when asked.

| Agent | Role |
| --- | --- |
| **Antigravity** | Generalist workbench — the IDE itself. Quick edits (alignment, small text/copy changes) and drafting `/report-task` task-completion reports. |
| **Codex** | Reviews drafted reports, then does deep backend/technical implementation. Gated by the Human Review Workflow (`global_instructions.md` §7) — implementation and verification are separate stages; Codex does not auto-run tests/e2e after implementing. |
| **Claude Code** | Receives the reviewed report and implements it, with a distinguishing capability the other two lack: live browser automation and Artifacts. Its team role is frontend implementation plus visual/integration verification — see `claude-code.md`'s "Team Role" section for the mechanism (a dedicated `frontend-verifier` subagent) and its own conditional gating policy. |

`/report-task` (`.agent/workflows/report-task.md`) is the existing shared
handoff artifact for this pipeline — no separate cross-agent handoff format
is needed.

## What Belongs Here

- Terminal execution policy.
- File editing policy.
- Web, browser, GitHub, YouTube, and MCP capability mapping.
- Slash-command, prompt, skill, hook, or workflow format differences.
- Sandbox, approval, and credential handling rules.
- Known stale assumptions or unsupported behavior for the platform.

## Design Governance Mapping

The portable source for human-centered UI direction is
`.agent/skills/ui-ux-design/design-governance/`. Every adapter should load it
for UI planning, implementation, and critique. A provider-native Impeccable
install, detector, hook, or CI task is an optional enforcement mechanism; it
must not become the source of product or design authority.

The deterministic detector can be shared across agents. Automatic invocation
cannot: each adapter must document the relevant hook, task, or manual fallback.

## What Does Not Belong Here

- Persona philosophy.
- Domain-specific coding guidance.
- Project architecture rules.
- Workflow intent or success criteria that should be portable.

## Portability Rule

Workflows should describe intent in portable terms, then defer platform mechanics
to the active adapter.

Example:

```text
Run the validation metric using the active adapter's terminal policy.
```

instead of:

```text
Run `cmd /c npm test & REM \`.
```

Antigravity can still implement that validation with its terminal workaround,
while Codex can use its normal shell tool and sandbox approval model.

## Canonical BALAI Folder

BALAI OS uses `.agent/` as its canonical project-local folder.

If a platform expects a different folder name or export shape, handle that in
the relevant adapter or sync script rather than changing workflow artifact paths.

## Reference And Sync Contract

The portable `.agent/` tree is the semantic source of truth. A literal
`.agent/...` path in a portable skill, workflow, or persona is resolved from the
BALAI project root; it is not a target-relative Markdown link. This avoids
fragile `../../..` path math and makes source dependencies mechanically
checkable before a sync.

Adapters must do four things:

1. Validate literal portable references and Windows-safe source filenames before writing any target. Dynamic examples such as `.agent/skills/**/SKILL.md` are documentation, not dependencies.
2. Keep native output project-local and thin: Codex uses root `AGENTS.md` to
   route to `.agent/`; Claude Code uses project-local skill pointers; Copilot
   workflows use `.prompt.md` plus its own frontmatter; Antigravity retains its
   native workflow files.
3. Never publish a full BALAI body into a user-global agent directory or claim
   that a portable cross-tree reference has been copied beside a native entry.
4. Preserve provenance for legacy managed exports. `--verify` reports their
   source/target drift without writing.

The current contract is deliberately project-rooted: every bootstrapped project
contains `.agent/` and only the small native bridge it needs. A future native
index may improve discovery, but must remain project-local and pointer-only;
it must not create an unstructured support bundle or a second BALAI body.
