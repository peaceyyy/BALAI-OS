# Proven pattern: safely pruning BALAI-managed skills from a global agent dir

**Learned**: 2026-08-20, pruning `~/.claude/skills/` under the portable-first decision.
**Applies to**: any destructive cleanup of a synced skill tree — `~/.claude/skills/`,
`~/.codex/skills/`, or a project `.claude/skills/`.
**For Codex**: read the "Codex is the inverse case" section — your rule is NOT the
Claude Code rule, and applying the wrong one deletes or preserves the exact wrong set.

---

## The task shape

Remove sync-managed BALAI content from a global agent skill dir while preserving
genuinely personal skills. Sounds like "grep the marker, delete the marked."
It is not, for two reasons that each bit me.

---

## The method that worked

1. **Classify by ROOT, not by leaf.** A managed skill is a *directory*. Decide
   removal at the skill-root level, then remove the whole root (its nested files
   go with it). Never decide per-`SKILL.md`.

2. **Build an explicit, printed plan before deleting.** My ad-hoc shell loops gave
   two different counts on the same tree (`68/3`, then `119/13`) because they
   walked to different depths and had subshell-scoping quirks. For a destructive
   op, generate a full REMOVE / PRESERVE / REVIEW listing, read it, *then* act.
   A count you can't reconcile is a count you can't trust.

3. **Back up first, to a sibling path.** `copytree` the whole dir to
   `<dir>.pre-<op>-<timestamp>.bak` *outside* the dir being scanned (so the backup
   isn't itself re-scanned). Then remove. Fully reversible by restoring the tree.

4. **Prove it by reconciliation.** After: `removed_roots` should account for
   `marked + nested-unmarked` SKILL.md, and `preserved + removed == backup total`.
   When the numbers reconcile, the classification was sound. Mine:
   73 removed roots = 119 marked + 13 nested-unmarked = 132 BALAI SKILL.md,
   + 3 personal = 135 = backup total. Match = safe.

---

## Trap 1 — the marker lives only on the ROOT SKILL.md

The sync stamps `<!-- Managed by BALAI ... sync. -->` into a skill's **top-level**
`SKILL.md` only. Nested sub-skills (e.g. `game-development/pc-games/SKILL.md`) are
copied verbatim as *managed files*, so they carry **no marker** and read as
"unmarked" — but they are BALAI content.

Consequence: a naive "delete marked / keep unmarked" pass **keeps nested BALAI
sub-skills** (misses them) and, if inverted, **deletes personal skills**. The fix
is the **ancestor check**: a `SKILL.md` is personal only if it is unmarked AND no
ancestor directory has a marked `SKILL.md`. Nested-unmarked-under-a-marked-root =
BALAI, remove with the root.

---

## Trap 2 / Codex is the INVERSE case — unmarked ≠ personal

In `~/.claude/skills/`, "unmarked" cleanly meant "personal" (only 3 such:
`code-research`, `explore`, `feature-research`). **This does not hold for Codex.**

Measured state of `~/.codex/skills/` on 2026-08-20:
- **3** Codex-marked `SKILL.md` (the `--include-ui-skills` export).
- **141** UNMARKED `SKILL.md` — and the overwhelming majority are **stale
  hand-copied BALAI forks** (`core-engineering/*`, `brand-identity`, …), NOT
  personal skills. They were hand-ported before any `--codex` sync existed, so no
  marker was ever written.

If Codex applies the Claude Code rule ("preserve all unmarked"), it preserves 141
stale forks and prunes 3 — the exact opposite of the goal.

**Codex's correct classification rule** — the marker is insufficient; cross-check
the portable source:

| SKILL.md is… | …and a matching path exists in `.agent/skills/`? | Verdict |
| --- | --- | --- |
| marked (`Managed by BALAI Codex skill sync`) | — | BALAI → remove |
| unmarked | **yes** (same relative path under `.agent/skills/`) | stale BALAI hand-copy → **back up, then remove** |
| unmarked | **no** | genuine personal / Codex-native → **preserve** |

**Hard guardrails for Codex:**
- **Never touch `~/.codex/skills/.system/*`** — those are Codex-internal
  (`skill-creator`, `plugin-creator`, `review-agent`, …), not BALAI.
- Preserve confirmed-personal (no portable source): e.g. `academic-research-suite`,
  `analyzing-videos`, `code-research`, `humanizer`, and anything else with no
  `.agent/skills/` counterpart. **Verify each, don't assume from this list.**
- The 7 flat duplicates (`designing-ui/`, `brand-identity/`, …) that shadow a
  nested managed path are stale BALAI hand-copies → remove after backup. The
  `--prune-codex-flat` flag already handles these specifically.
- Diff the 47 workflow `.pre-balai-sync.bak` files *before* removing any workflow
  copy — some forks may be load-bearing (this is Plan Task 6).

---

## One-line summary

Classify skills by **root + ancestor**, back up to a **sibling** first, and prove
the prune by **reconciliation** — and remember the marker means different things in
different trees: in `~/.claude/` unmarked = personal, in `~/.codex/` unmarked is
usually a stale BALAI fork, distinguished only by cross-checking `.agent/skills/`.
