# Decision: Portable-first — `.agent/` is the single source; drop the user-global BALAI tier

**Date**: 2026-08-20
**Status**: Active. As of 2026-11-22, Codex publishes BALAI workflows and
skills through project-local pointers. Legacy exports are handled separately.
**Scope**: adapter, tooling
**Source**: conversation 2026-08-20; `misc/balai-portable-first-adapter-plan.md` (Codex proposal) + `misc/balai-portable-first-adapter-plan.claude-review.md` (Claude Code review); human decision "it's 1"

## Decision

Each project's workspace `.agent/` is the **only** full source of BALAI
capabilities. Agents read workflows, skills, personas, and protocols from that
folder. The **user-global** export tier (`~/.claude/skills/`, and the
user-global `~/.codex/skills/` BALAI content) is **dropped for BALAI content** —
it is reserved only for genuinely personal, cross-project skills that never had
an `.agent/` home. Bootstrapping every project with `.agent/` (via
`boot_agent.py`) is mandatory and is the human's standing responsibility. There
is intentionally **no degraded fallback** for an un-bootstrapped project.

## Why

- Removes the largest defect class: a pointer/wrapper only resolves where a fixed
  `.agent/` exists, so a user-global copy either duplicates a project it can't
  identify or points at a file that isn't there.
- Makes `.agent/**` cross-references resolvable by construction (fixes RC2 in
  `docs/reports/2026-08-20-sync-blockers-and-prevention.md`).
- One canonical body per capability → nothing to fork → drift (RC3) cannot
  accumulate in a wrapper that carries no body.
- Bootstrapping is under the owner's control, so "un-bootstrapped project" does
  not occur in practice.

## Applies To

- `scripts/sync_skills.py` and `scripts/sync_workflows.py` — the `--claude-code`
  default of writing both project **and** user roots must become **project-only**
  for BALAI content.
- Codex reads `.agent/**` through root `AGENTS.md`. The native skill picker
  discovers generated pointers in each project's `.agents/skills/`.
- `.agent/adapters/*.md`, `scripts/SCRIPTS.md` — must state the single-source
  contract once implemented.

## Do Not Do

- Do not archive/delete the existing `~/.codex/skills/` or `~/.claude/skills/`
  BALAI copies until the 47 Codex workflow `.pre-balai-sync.bak` files are diffed
  (some forks may be load-bearing) and the Codex (a)/(b) mechanics question is
  answered.
- Resolve BALAI workflow and skill instructions from the active project's
  `.agent/` tree.

## Revisit When

- If mandatory bootstrapping ever becomes impractical (e.g. many un-bootstrapped
  projects in play), the "no fallback" consequence must be re-weighed.
