# Decision: Portable-first — `.agent/` is the single source; drop the user-global BALAI tier

**Date**: 2026-08-20
**Status**: Active — Codex project bridge and thin global workflow dispatcher
index implemented on 2026-08-23; legacy global-copy cleanup remains pending
review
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
- `~/.codex/skills/` — user-global by nature; full BALAI exports placed there
  (skills + personas, incl. 7 flat duplicates) are the wrong tier. Codex reads
  `.agent/**` through root `AGENTS.md` and receives only marked thin workflow
  dispatchers under `workflow-prompts/` for persistent visible commands.
- `.agent/adapters/*.md`, `scripts/SCRIPTS.md` — must state the single-source
  contract once implemented.

## Do Not Do

- Do not archive/delete the existing `~/.codex/skills/` or `~/.claude/skills/`
  BALAI copies until the 47 Codex workflow `.pre-balai-sync.bak` files are diffed
  (some forks may be load-bearing) and the Codex (a)/(b) mechanics question is
  answered.
- Do not rely on a user-global BALAI **body** in any new work. A managed
  `workflow-prompts/` dispatcher may resolve the active project's exact source.

## Revisit When

- Codex gains an official, confirmed project-local skill or command discovery
  surface that can replace the global dispatcher index.
- If mandatory bootstrapping ever becomes impractical (e.g. many un-bootstrapped
  projects in play), the "no fallback" consequence must be re-weighed.
