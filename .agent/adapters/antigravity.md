# Antigravity Adapter

Status: native BALAI OS adapter.

BALAI OS was originally designed around Antigravity. The repo-level
`.agent/global_instructions.md` should be treated as the native Antigravity
global instruction source unless a later adapter-specific source supersedes it.

Antigravity's role in the current three-agent pipeline: see
`.agent/adapters/README.md` → "BALAI Multi-Agent Roles" (generalist
workbench; quick edits; drafts `/report-task` reports for Codex to review).

## Global Rules Target

The current sync script writes:

- Source: `.agent/global_instructions.md`
- Target: `%USERPROFILE%\.gemini\GEMINI.md`

## Workflow Target

The current sync script writes:

- Source: `.agent/workflows/*.md`
- Target: `%USERPROFILE%\.gemini\antigravity\global_workflows/*.md`

## Terminal Policy

Antigravity currently carries the terminal blindness and phantom quote
workaround documented in `misc/terminal-blindness-solution.md`.

Adapter rule:

```text
Use `cmd /c [command] & REM \` for terminal commands when running through
Antigravity.
```

This rule is adapter-specific. Portable workflows should not hardcode it unless
the workflow is explicitly Antigravity-only.

## Native Strengths

- BALAI slash workflows are already shaped around Antigravity global workflows.
- Existing personas, skills, and protocols use Antigravity terminology.
- Multi-agent orchestration references Antigravity-style agent routing.
- The portable `design-governance` skill can guide UI work without requiring a
  provider-native Impeccable installation.

## Known Friction

- Terminal command policy is runtime-specific and should not leak into generic
  workflows.
- Some workflows refer to old or optional tools such as Context7, GitHub MCP, or
  `read_url_content`; those should be mapped per adapter before use.
- The portable `.agent/` Visibility constraint (`global_instructions.md`
  §6) maps to Antigravity's `list_dir`/`read_file` tools targeted explicitly
  at `.agent/`, and to `grep_search` with both `includeIgnoredFiles: true`
  and `includePattern: ".agent/**"` set together — never enable
  `includeIgnoredFiles` without that scoping, or every other gitignored file
  in the consuming project becomes searchable too.
- Adapter-specific annotations should remain here rather than in core BALAI
  philosophy files.
