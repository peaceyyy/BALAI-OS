# ADR-001: Keep BALAI Semantics Portable with Native Bridges and Codex Dispatchers

## Status

Accepted — 2026-08-20

## Context

BALAI workflows, skills, personas, and protocols are authored in `.agent/`,
but Codex, Claude Code, Copilot, and Antigravity discover different file names,
directories, metadata, and hooks. Hand-copied target files drifted, and
relative paths from portable skills could not resolve after a global export.

## Decision

`.agent/` remains the only authored semantic source. Each adapter may expose a
native bridge or pointer, but no bridge duplicates a BALAI body:

| Provider | Native export |
| --- | --- |
| Codex | Root `AGENTS.md` plus project `.agents/skills/` pointers |
| Claude Code | Project `.claude/skills/**/SKILL.md` generated full copies |
| Copilot | workflow `<name>.prompt.md` with Copilot frontmatter |
| Antigravity | native global workflow Markdown |

A literal `.agent/...` reference is project-root relative in the portable
source. The project is bootstrapped with that tree, so the reference is not
silently rewritten into a target-relative path.

All sync scripts must honor `--dry-run` without writing, validate source
filenames and literal references before targets are touched, back up every
overwrite, and support read-only provenance verification where the target is
managed.

## Rationale

This keeps intent portable without pretending that one provider's directory
convention is another provider's contract. Codex's `@` picker discovers the
project's pointers and follows them to the active project's `.agent/` tree.

## Trade-offs

- Every project must be bootstrapped before BALAI behavior is available.
- Codex dispatchers are a workspace-resolving pointer layer; they must fail
  closed instead of falling back to another project or a global workflow body.
- Existing global exports require a separate backup-preserving cleanup.

## 2026-10-26 Amendment

The global index remains useful for cross-project command discovery. Its
dispatchers now direct Codex to read the nearest project's exact `.agent/`
workflow with file tools. Runtime Python resolution was removed because it
prevented even instruction-only workflows from loading when Python was broken.
Project-local Codex skills are supported and remain an optional pointer layout.

## 2026-11-22 Amendment

Project-local skill pointers replace global BALAI workflow dispatchers as
the Codex discovery surface. Bootstrap and the standalone builder generate
pointers from the target project's `.agent/` under its `.agents/skills/`.
