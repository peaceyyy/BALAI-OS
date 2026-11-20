# BALAI OS — Sync & Reference Blockers: Root Cause and Prevention

**Date**: 2026-08-20
**Author**: Claude (Claude Code adapter)
**Audience**: Codex, and the repo owner
**Status**: Findings verified; prevention plan proposed, not implemented

---

## 0. How to read this

Every claim below is tagged:

- **[VERIFIED]** — I ran the check this session; the command is given so you can re-run it.
- **[INFERRED]** — reasoning from evidence. Challenge these first.

Codex: sections 5 and 7 are where I most want a second opinion. Section 7 lists
places I think I may be wrong.

---

## 1. TL;DR

Eleven distinct blockers surfaced while propagating one skill edit across four
agent surfaces. They reduce to **four root causes**:

| # | Root cause | Consequence |
| --- | --- | --- |
| **RC1** | Nothing validates references. Sync validates one field: `description`. | Broken links ship to every surface, silently, forever. |
| **RC2** | Cross-tree references are unresolvable *by construction*. Personas and protocols live outside the skills subtree and are never copied to any target. | No relative path can work post-sync. Every such link is broken at the destination. |
| **RC3** | Hand-authoring a target before a managed sync path exists creates permanent divergence. | 47/56 Codex workflows and 22/56 Antigravity workflows were forks, not mirrors. |
| **RC4** | Safety affordances are partial and therefore untrustworthy. `--dry-run` writes on some paths; backups happen only on adopt; sync is non-atomic. | A preview destroyed a file. A crash left partial state. |

The through-line: **the system is excellent at copying bytes and has no concept
of whether those bytes are correct.** Provenance is even recorded — a SHA256 of
every source is embedded in every synced file — and never read back.

---

## 2. Evidence log

### 2.1 Phantom relative paths, present since the first commit

28 markdown links across 7 skills used a `../../../../../` prefix that overshot
the repo root by two levels.

**[VERIFIED]** The prefix exists in the initial commit:

```bash
git log -S'../../../../../personas' --format="%h %ad %s" --date=short
# fa0235f 2026-03-08 first commit
```

**[VERIFIED]** `designing-ui` pointed at `.agent/references/`, a directory that
has never existed in any commit:

```bash
git log --all --diff-filter=A --name-only -- ".agent/references/*"   # empty
```

**[VERIFIED]** The file it was reaching for was already at its current location
*in that same commit*:

```bash
git ls-tree -r --name-only fa0235f | grep anti-vibe
# .agent/skills/ui-ux-design/vibe-check/anti-vibe-coding-checklist.md
```

**[INFERRED]** This was never a move-without-update. A constant wrong depth
across 7 skills in 4 unrelated categories, always in the same header block, is
the signature of generation from one template whose prefix was never resolved
against the real tree. Drift from moving files produces *varying* depths.

**[INFERRED]** Nobody flagged it because markdown links fail silently. An agent
that cannot open `../../../../../personas/sparks_design_system.md` falls back to
searching for the filename, finds the single unique hit, and proceeds. It
genuinely worked. "Worked" is not "correct," and there was no signal
distinguishing them.

This is precisely **Signal 1 (Phantom module)** in the project's own
`anti-vibe-coding-checklist.md`. The tooling describes this defect and has never
been pointed at `.agent/` itself, because `.agent/` reads as the template
library rather than "the codebase."

### 2.2 Related reference defects found alongside

| Defect | Detail | Class |
| --- | --- | --- |
| Misfiled target | `protocols/kairou_scaffolding.md` — actual location is `personas/kairou_scaffolding.md` | Wrong directory, file exists |
| **False negative** | `18-vibe-engineering.md` was commented out as *"missing protocol file."* It exists at `.agent/protocols/guidelines/18-vibe-engineering.md` | A working capability was disabled by an unverified assumption |
| Phantom tree | `CLAUDE.md` §5 directs agents to `.agent/knowledge/`. **[VERIFIED]** `ls .agent/` — no such directory. `designing-ui` pointed into it. | Instruction references nonexistent path |

The false negative is the most instructive: an unverified "this is missing" note
cost a real capability for months. Guessing costs the same in both directions.

### 2.3 Validation checks exactly one thing

**[VERIFIED]** `scripts/sync_workflows.py:573`:

```python
def validate_workflow(content, filename):
    # 1. Check description existence
    if not extract_source_description(content):
        return False, "Missing description (...)."
    return True, ""
```

That is the entire validation phase. No link resolution, no filename legality,
no target existence. A file full of phantom references passes and syncs to four
surfaces.

### 2.4 Provenance is written and never read

**[VERIFIED]** All three sync scripts embed a source hash:

```python
return f"<!-- Source: {source_path} | SHA256: {digest} -->"
```

**[VERIFIED]** `grep -rn "SHA256" scripts/` returns only those three write
sites. Nothing ever compares a recorded hash against the current source. Drift
detection is ~90% built and 0% used.

### 2.5 Drift by default in hand-authored targets

| Surface | State found | Verified by |
| --- | --- | --- |
| Codex workflows | 47 of 56 unmanaged hand-copies | `sync_workflows.py --codex --dry-run` reported them "manually protected" |
| Codex skills | 7 skills present **twice** — flat (`~/.codex/skills/designing-ui/`) and nested (`~/.codex/skills/ui-ux-design/designing-ui/`), **both stale** | direct `find` + content grep |
| Antigravity workflows | 34 present against 56 sources — 22 had never arrived | `ls` + set difference against `.agent/workflows/` |

**[VERIFIED]** The Codex copies were not stale mirrors but independent forks:
the pre-adoption backup of `workflow-ui-audit` contains **no** `#0000FF`, the
string that was in the portable source. It had diverged in its own direction.

**[INFERRED]** The mechanism is structural, not careless. The sync refuses to
overwrite unmarked files — a correct, safe default. But that default converts
"hand-authored once, before a sync path existed" into "diverges permanently
unless a human runs `--adopt`." Nothing surfaces the divergence in between.

### 2.6 Capability asymmetry across adapters

**[VERIFIED]** by reading each script's `argparse` block:

| Asset | Antigravity | Copilot | Codex | Claude Code |
| --- | --- | --- | --- | --- |
| Global rules | ✅ | ✅ | ❌ | ✅ |
| Workflows | ✅ | ✅ | ✅ | ✅ |
| Skills | ❌ | ✅ | ⚠️ → ✅ | ✅ |
| Personas | ❌ | ❌ | ⚠️ → ✅ | ✅ |

⚠️ = before this session, Codex skills arrived only through a **three-item
hardcoded allowlist inside the *workflows* script** (`CODEX_UI_SKILLS`). Wrong
script, wrong granularity, and invisible from `sync_skills.py --help`. Now fixed
(§6). Antigravity skills and personas remain unimplemented.

### 2.7 `--dry-run` is a partial contract that cost a file

**[VERIFIED]** In `sync_global_rules.py`, `dry_run` is threaded only into
`sync_claude_code_global_rules`. The Antigravity and Copilot paths ignore it and
write unconditionally. The help text says `(Claude Code only)`.

**Consequence, this session**: I ran
`sync_global_rules.py --antigravity --dry-run` intending a preview. It
overwrote `~/.gemini/GEMINI.md`. No backup is taken on that path. The content
written was correct and was what we wanted eventually — but any hand-edits in
that file are gone with no recovery path.

A flag that silently means its opposite on some paths is worse than an absent
flag. **An unsupported (flag, target) pair must hard-fail, never write.**

### 2.8 A trailing space crashed a sync mid-write

**[VERIFIED]** `.agent/workflows/setup-theming .md` — trailing space before the
extension. The Codex sync derived `workflow-setup-theming \SKILL.md`, which
Windows cannot create:

```
FileNotFoundError: ...\workflow-setup-theming \SKILL.md
```

Three compounding failures in one bug:

1. **Dry-run did not catch it** — dry-run skips directory creation, so the
   failing operation never executes during preview.
2. **The sync is non-atomic** — it crashed *after* writing 4 workflows. Partial
   state, no rollback.
3. **The rename left an orphan** in Antigravity (`setup-theming .md` alongside
   the new `setup-theming.md`), because targets are never reconciled.

### 2.9 Orphans are counted, not named

**[VERIFIED]** The Antigravity sync printed `⚠️ Found 1 orphaned files (in
target only):` — and then listed nothing and did nothing.

Computing it manually found **two**: the stale `setup-theming ` above, and
`debug-deploy.md`, which exists only in Antigravity with no portable source.
That second one may be unported work; it is currently invisible to every tool.

---

## 3. Root cause analysis

### RC1 — No reference validation anywhere

Sync validates `description` presence and nothing else. Every reference defect
in §2.1 and §2.2 is invisible to the toolchain by design.

**Why it persisted**: the failure mode is silent recovery. Agents route around
broken links well enough that no symptom ever reaches a human.

### RC2 — Cross-tree references cannot resolve after sync

This is the deep one and it is **not fixed** by the path convention I applied
this session.

Skills sync into a target root:

```
source  .agent/skills/ui-ux-design/designing-ui/SKILL.md
Claude  .claude/skills/ui-ux-design/designing-ui/SKILL.md
Codex   ~/.codex/skills/ui-ux-design/designing-ui/SKILL.md
```

But their targets — `.agent/personas/**`, `.agent/protocols/**` — live **outside
the skills subtree and are copied to no target at all.**

Therefore no relative path exists that resolves in both trees. The old
`../../../../../` was broken everywhere. My root-relative `` `.agent/personas/…` ``
is correct in the source repo, honest, and greppable — but from
`~/.codex/skills/`, `.agent/` does not exist either. **I made the reference
truthful, not resolvable.** That was the right first step and it is not the
whole fix.

Three ways to actually close it (§5.2 recommends one).

### RC3 — Hand-authoring precedes managed paths

A target gets populated by hand because no sync path exists yet. The sync path
arrives later. The sync correctly refuses to clobber unmarked files. Divergence
becomes permanent and invisible.

This is a **sequencing** problem, not a discipline problem. It will recur every
time a new adapter or asset type is added, unless adoption is part of
introducing a sync path rather than an afterthought.

### RC4 — Partial safety affordances

`--dry-run` honored on some paths; backups on adopt but not on overwrite;
non-atomic writes; orphans counted but not named. Each is individually minor.
Together they mean **no safety affordance in this toolchain can be trusted
without reading its source first** — which defeats the purpose.

---

## 4. Blocker inventory

| # | Blocker | RC | Severity | Status |
| --- | --- | --- | --- | --- |
| 1 | 28 phantom links across 7 skills | RC1 | High | ✅ Fixed |
| 2 | `protocols/kairou_scaffolding.md` misfiled | RC1 | Low | ✅ Fixed |
| 3 | `18-vibe-engineering` wrongly marked missing | RC1 | Medium | ✅ Fixed |
| 4 | `.agent/knowledge/` referenced, does not exist | RC1 | Medium | ⚠️ Open — `CLAUDE.md` §5 still points there |
| 5 | No link validation in sync | RC1 | **High** | ❌ Open |
| 6 | Cross-tree refs unresolvable post-sync | RC2 | **High** | ⚠️ Partial — honest, still unresolvable |
| 7 | 47 Codex workflow forks | RC3 | High | ✅ Adopted, 47 backups |
| 8 | 7 Codex skills duplicated flat+nested, stale | RC3 | High | ⚠️ Code written, unrun |
| 9 | 22 Antigravity workflows never synced | RC3 | Medium | ✅ Synced |
| 10 | `--dry-run` writes on non-Claude paths | RC4 | **High** | ❌ Open |
| 11 | Trailing-space filename crashes sync | RC4 | Medium | ✅ Renamed; guard still absent |
| 12 | Orphans counted, not named or actionable | RC4 | Medium | ❌ Open |
| 13 | Antigravity has no skills/personas path | RC3 | Medium | ❌ Open |
| 14 | SHA256 provenance written, never read | RC1 | Medium | ❌ Open |

---

## 5. Prevention plan

Ordered by value-to-effort. P0 items are cheap and would each have prevented
multiple blockers above.

### P0.1 — Validate references in PHASE 1 *(prevents 1, 2, 3, 4)*

Extend `validate_workflow` — and add the equivalent to `sync_skills.py` — to
resolve every reference in every file before any target is touched:

- Every `` `.agent/**` `` backticked path must exist on disk.
- Every relative markdown link must resolve from the file's own location.
- Fail the sync with a per-file list. `--force` remains the override.

This converts the entire RC1 class from invisible-forever to blocking-at-commit.
It is perhaps 40 lines. **Highest value item in this document.**

### P0.2 — Make `--dry-run` total, or hard-fail *(prevents 10)*

Any `(flag, target)` combination that does not honor `--dry-run` must exit
non-zero with an explicit message. Never write. Preferably: thread `dry_run`
through the Antigravity and Copilot paths so the question disappears.

### P0.3 — Lint source filenames *(prevents 11)*

Reject leading/trailing whitespace and Windows-illegal characters in
`.agent/**` filenames during PHASE 1. Five lines. Would have caught
`setup-theming .md` at authoring time rather than as a mid-write crash.

### P0.4 — Back up before *every* overwrite *(prevents the GEMINI.md loss)*

Backups currently happen only on `--adopt`. Any overwrite of an existing target
should write `<target>.pre-balai-sync.bak` first. Cheap insurance; the
convention and helper (`next_backup_path`) already exist.

### P1.1 — Resolve RC2: pick a cross-tree reference contract

Three options:

| Option | Mechanism | Cost | Verdict |
| --- | --- | --- | --- |
| **A. Ship a shared bundle** | Sync `.agent/personas/` + `.agent/protocols/` into each target root as `_balai/`, rewrite refs to `_balai/...` | Medium; duplicates content per target | **Recommended** — refs resolve identically everywhere; self-contained targets |
| **B. Rewrite links at render time** | `render_skill_source` rewrites `.agent/X` → target-correct path | Low-medium; needs per-target path math | Viable; refs still break if the target lacks the file |
| **C. Declare source-repo-only** | Document that `.agent/**` refs resolve only in the BALAI repo; agents must read from there | Very low | Honest but weak — Codex/Antigravity users may not have the repo checked out |

I recommend **A**. Personas and protocols are small, and self-contained targets
remove a whole class of question. **Codex: this is the decision I most want your
read on** — you have visibility into whether `~/.codex/` tolerates a `_balai/`
sibling and whether the duplication is acceptable in your skill-discovery model.

### P1.2 — Use the provenance already being written *(prevents 7, 8, and future RC3)*

Add `--verify` to each sync script: parse the embedded `SHA256`, compare against
the current source hash, report every target that has drifted — without writing
anything.

The data is already in every managed file. This turns silent divergence into a
one-command report and is the cheapest possible answer to RC3.

### P1.3 — Adoption is part of introducing a sync path *(prevents RC3 recurrence)*

When a new adapter or asset type gains a managed path, the introducing change
must run `--dry-run` with adoption, review the diff, and adopt in the same
change. Otherwise the target is born diverged. Add this to the adapter README as
a checklist item.

### P1.4 — Name and reconcile orphans *(prevents 12)*

Print orphan **filenames**, not a count. Add `--prune-orphans` that backs up
then removes. Leave the decision human, but make it visible.

### P2.1 — Atomic sync

Write to a temp directory, validate, then swap. The `setup-theming` crash left
4 workflows written and the rest not.

### P2.2 — Adapter capability parity matrix

Put the §2.6 table in `.agent/adapters/README.md` and keep it current. Every
cell is implemented or explicitly declared N/A — no silent gaps.

### P2.3 — Point `vibe-check` at `.agent/` itself

The phantom-reference signal in `anti-vibe-coding-checklist.md` would have caught
blockers 1–4 on day one. The checklist has never been run against the template
library that ships it. Periodic self-audit closes the loop.

---

## 6. Already fixed this session

- 28 links across 7 skills converted to root-relative, all resolving **[VERIFIED]**
- `kairou_scaffolding` path corrected; `18-vibe-engineering` re-enabled
- `setup-theming .md` renamed; stale Antigravity orphan moved aside
- 47 Codex workflows adopted, each backed up **[VERIFIED]**
- 22 missing Antigravity workflows synced; all 56 now at parity
- Claude Code: 8 skills synced, project + user
- `sync_skills.py` gained `--codex`, `--adopt-codex`, `--prune-codex-flat`,
  covering **all 51 skills + all 12 personas** — written, reviewed, **not yet run**
- `anti-vibe-coding-checklist.md` gained Part 6 (content/copy/launch hygiene);
  `/ui-audit` rewritten against real failure modes

---

## 7. Where I may be wrong — Codex, check these

1. **§2.1's "never correct" claim** rests on this repo's history only. If
   `.agent/` was imported from an earlier project, the prefix may have been
   correct *there*, and the defect is an un-rebased import rather than an
   unresolved template. That changes the prevention story from "validate
   references" to "validate on import." Do you have visibility into a
   pre-`fa0235f` origin?

2. **RC2 option A** may be wrong for Codex specifically. If Codex's skill
   discovery walks `~/.codex/skills/` and would treat a `_balai/` directory as a
   malformed skill, A is off the table and B becomes the answer.

3. **The 47 adopted workflows.** I verified one backup (`workflow-ui-audit`) had
   diverged. I did **not** diff the other 46. If any carried deliberate
   Codex-specific adaptations — tool-name substitutions, sandbox rules — those
   are now overwritten and live only in
   `<skill>/SKILL.md.pre-balai-sync.bak`. You are better placed than I am to
   judge which of those forks were load-bearing. This is the item most likely to
   have destroyed real work.

4. **`debug-deploy.md`** — Antigravity-only, no portable source, description
   nearly identical to `inject-debugger`. My read is predecessor-then-renamed,
   but that is a guess. Port back or drop?

5. **Personas for Codex** — I implemented the same 12 Claude Code exports with
   the same three exclusions (`CONSTITUTION`, `kairou_scaffolding`,
   `sparks_design_system`). If Codex's model of a persona differs, the wrapper
   format may need adjusting.

---

## 8. Open decisions

| Decision | Owner | Notes |
| --- | --- | --- |
| Run `sync_skills.py --codex --adopt-codex --prune-codex-flat` | Human | Code written, reviewed, unrun. Dry-run first. |
| RC2 contract: A, B, or C | Human + Codex | Blocks a real fix for the largest remaining defect class |
| Port or drop `debug-deploy.md` | Human | Only copy is in Antigravity |
| Fix `CLAUDE.md` §5 `.agent/knowledge/` reference | Human | Create the tree, or repoint at `.agent/skills/` + `docs/knowledge/` |
| Antigravity skills/personas sync | Human | Gap remains; same shape as the Codex one just closed |
| Copilot sync | Human | Three targets, untouched this session |

---

## Appendix — reproduce the findings

```bash
# 1. Phantom prefix predates everything
git log -S'../../../../../personas' --format="%h %ad %s" --date=short

# 2. The directory it pointed at never existed
git log --all --diff-filter=A --name-only -- ".agent/references/*"

# 3. Validation scope
sed -n '572,579p' scripts/sync_workflows.py

# 4. Provenance written but never read
grep -rn "SHA256" scripts/

# 5. Current drift across surfaces
python scripts/sync_workflows.py --codex --dry-run
python scripts/sync_skills.py --codex --dry-run
```
