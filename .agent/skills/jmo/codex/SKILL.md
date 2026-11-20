---
name: codex
description: Hand off a scoped implementation, code review, or technical second opinion to the OpenAI Codex CLI from Claude Code. Use when the user asks to delegate work to Codex or get an independent review.
disable-model-invocation: true
---

# Codex handoff

This is JMO's standalone handoff skill. It is not gstack's `/codex` skill and does not require gstack.

## BALAI boundary

Use `/codex` as the BALAI route. A request to install this skill does
not authorize launching another agent. If already running in Codex, do not
recursively launch Codex; use the current session unless the user explicitly
requests a separate review or handoff. Prefer native coordination when it is
available and the user has authorized it.

Any receiving agent must read the target project's `AGENTS.md` and canonical
`.agent/` sources, preserve unrelated changes, and respect the same execution
gate. Include this explicitly in the handoff: after code edits, present files
and stop; no tests, builds, linting, type checks, servers, or verification until
"Human review approved; run verification." Browser automation and E2E require
separate explicit approval. Never pass a blanket instruction to run checks.

## Prepare the task

1. For an authorized CLI handoff, locate Codex with `Get-Command codex` in PowerShell or `command -v codex` in POSIX shells. Consult current official CLI documentation before selecting flags. If missing, direct the user to https://developers.openai.com/codex/cli/ and explain that they must install and sign in. Do not claim a handoff ran when the CLI is unavailable.
2. Read the repository instructions and inspect `git status --short`. Identify the working directory, requested mode (review, advice, or implementation), allowed files, and acceptance criteria. Default to read-only review when the request does not authorize edits.
3. Write a focused prompt containing the user's task, relevant paths, constraints, and required checks. Include enough context for a separate agent without passing credentials or unrelated private material. Tell Codex which files are already modified and to preserve those changes.

## Run Codex

Use the user's configured model. Pass the prompt through stdin or a quoted heredoc, not interpolated shell text. Replace the example directory with the actual absolute project path:

The following is a POSIX shell example, not PowerShell syntax. On Windows use
the native runner's stdin support or a PowerShell single-quoted here-string
piped to Codex; preserve literal prompt content and the absolute project path.

```sh
codex exec --sandbox read-only --cd '/absolute/project/path' - <<'TASK'
Review the specified changes. Do not edit files. Report actionable findings with file locations, evidence, and uncertainty. Follow the repository's instructions.
TASK
```

For an authorized implementation, use `--sandbox workspace-write` and a prompt with the exact task, allowed files, acceptance criteria, and the deferred verification gate. Do not use flags that bypass approvals or sandboxing. If the task cannot run within the current permissions, report that limitation.

Wait for completion and read the exit status and output. Do not let Claude and Codex edit the same files concurrently. For parallel work, use separate worktrees and explicit file ownership; integrate only after reviewing the resulting changes.

## Report and preserve review gates

For an authorized read-only review, inspect cited code before presenting findings as confirmed. After implementation, present the changed files and stop for human review; do not run checks or a second verification pass automatically. Report the child agent's claimed results separately from what was actually verified. Do not automatically commit, push, or deploy unless that is part of the user's task.

Task: $ARGUMENTS
