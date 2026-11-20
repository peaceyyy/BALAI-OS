# Handoff: Codex sync alignment

**Date**: 2026-08-17
**Workspace**: `C:\Users\Peace\Documents\vscode\Personal Projects\Project Workflows`
**Next Focus**: Finish bringing Codex under managed sync, then resolve the duplicate `~/.codex/prompts/` tree.

## Current State

Session evaluated five external repos for BALAI OS fit, adopted two of them as
*criteria and tooling* (not dependencies), and then fixed the sync gap that made
Codex the only second-class target.

Codex previously received **6 of 56** workflows via a hard-coded pilot allow-list.
Everything else had been ported into Codex by hand, leaving 46 unmanaged copies
drifting behind the portable source. The allow-list has been removed; Codex now
discovers workflows from disk like the Claude Code and Antigravity targets do.

**The adoption run has not been executed yet.** Until it is, those 46 workflows
are reported as `⚠️ Preserved manually authored skill` and remain stale.

## Decisions Made

- **markitdown adopted** as a CLI invoked through `uvx`, not as an MCP server —
  the CLI is portable across Claude Code, Codex, and Antigravity with zero
  per-assistant configuration; an MCP server would need config in each.
- **aislop rejected as a dependency.** Its taxonomy (narrative comments,
  swallowed errors, stubs, oversized functions) was harvested as *criteria* into
  the vibe-check checklist. Its auto-fix and post-edit hooks conflict with
  `global_instructions.md` §7.
- **hindsight rejected** — Postgres + LLM service + vector memory is the wrong
  shape for a file-based, git-tracked, multi-agent-portable memory model. Its
  "Reflect" operation is worth stealing as a future workflow; the infrastructure
  is not.
- **`vibe-check` added to `CODEX_UI_SKILLS`** to replace an unmanaged hand-copy.
- **Codex workflow pilot retired** in favour of disk discovery.
- **`--include-impeccable` removed outright**, not shimmed — the twelve
  Impeccable workflows are now included by default, so the flag gated nothing.
  Consumers updated per `global_instructions.md` §6 (no backwards compatibility).
- **`vibe-check/SKILL.md` deliberately left untouched** so the Vibe Report format
  and `/vibe-check` behaviour are unchanged.

## Files And Artifacts

- `.agent/workflows/ingest.md` — added Step 2B (binary document conversion via
  markitdown), source-routing table, and a Tooling section. Raw conversions land
  in `docs/references/raw/`.
- `.agent/skills/ui-ux-design/vibe-check/anti-vibe-coding-checklist.md` — 719 →
  795 lines. Concrete detection criteria added to §2.5 and Signals 1–4, plus a
  false-positive discipline section and a Provenance block.
- `scripts/sync_workflows.py` — `discover_workflow_names()` replaces
  `CODEX_WORKFLOW_PILOT`; `CODEX_IMPECCABLE_WORKFLOWS` and `--include-impeccable`
  removed; `vibe-check` added to `CODEX_UI_SKILLS`.
- `.agent/adapters/codex.md` — Managed Workflow Sync section rewritten with the
  rationale for retiring the pilot.
- `scripts/SCRIPTS.md` — Codex section corrected; `--include-ui-skills` and
  `--adopt-codex` documented for the first time.

## Verification

- Ran: `python scripts/sync_workflows.py --codex --include-ui-skills --dry-run`
  → `4 workflows (6 unchanged, 46 manually protected)`, totalling all 56. Arg
  plumbing confirmed intact after the `--include-impeccable` removal.
- Ran: repo-wide grep for `include_impeccable` / `CODEX_WORKFLOW_PILOT` → no
  dangling references.
- Ran: `uvx markitdown --help` → resolves cold in ~4s, `-o` flag confirmed.
- Already done by user: `--codex --include-ui-skills --adopt-codex`, confirmed by
  UI skills reporting `3 unchanged, 0 manually protected`.
- Still needed: the workflow adoption run (see First Move). No tests, builds, or
  linting were run — `global_instructions.md` §7 applies.

## Open Questions

- **Does Codex actually read `~/.codex/prompts/`?** It holds 34 `.prompt.md`
  files (`ingest.prompt.md`, `vibe-check.prompt.md`, `ui-audit.prompt.md`, …) in
  Copilot export format. Nothing in any sync script writes there. After the
  adoption run the same workflows exist in two Codex locations in two formats,
  only one managed. If the runtime honours `prompts/`, that is a live source of
  contradictory instructions; if not, it is dead weight to delete. **This is the
  main question for Codex to answer** — it can inspect its own runtime behaviour
  in a way this session could not.
- The Vibe Report field in `vibe-check/SKILL.md` is still labelled
  `**Phantom Deps**`, but Signal 1 now also covers phantom modules, phantom
  symbols, and signature mismatches. Widening it to `Phantom Refs` was deferred
  as an upstream change.
- Whether to add a `sync_all.py` wrapper — propagation currently takes five
  invocations across four scripts, which is how the existing drift accumulated.

## Suggested BALAI Workflows

- `/capture-decision` — the pilot retirement and the markitdown-over-MCP choice
  are both worth an ADR.
- `/research-loop` — if the `.codex/prompts/` finding turns into a broader
  adapter-model change.

## Risks

- `--adopt-codex` **replaces** hand-authored targets. Each is copied to a backup
  path first, but any Codex-specific tuning in those 46 files must be recovered
  from the backup rather than assumed preserved.
- Antigravity and Copilot carry independent accumulated drift — a bare
  `sync_workflows.py --dry-run` showed 41 of 56 workflows would change. That
  predates this session.
- Antigravity reads skills live from the project's `.agent/` tree rather than a
  copy, so it needs no skill sync. Do not "fix" this by adding a copy target —
  the reference model is why the vibe-check change reached it for free.

## First Move For Next Agent

Run the adoption, which also closes the `/ingest` gap in the same pass:

```bash
python scripts/sync_workflows.py --codex --include-ui-skills --adopt-codex
```

Then answer the `~/.codex/prompts/` question above before anything else touches
Codex configuration.
