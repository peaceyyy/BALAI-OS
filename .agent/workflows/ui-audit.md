---
description: Perform a vibe check on UI/UX code against anti-patterns
---

# /ui-audit — Anti-Vibe Coding Checklist Audit

> **Skill**: [vibe-check](../skills/ui-ux-design/vibe-check/SKILL.md) (report format and audit posture)
> **Governance**: [design-governance](../skills/ui-ux-design/design-governance/SKILL.md) (decision hierarchy)
> **Knowledge**: [anti-vibe-coding-checklist.md](../skills/ui-ux-design/vibe-check/anti-vibe-coding-checklist.md)

## When to Use

- "Check this UI for bad vibe"
- "Audit the design implementation"
- "Is this page aesthetic?"

Use `/vibe` instead for fast iteration. This workflow is the strict pass.

## Workflow

### Step 1: Establish The Authority

Before judging anything, find out what governs this UI. Read
[design-governance](../skills/ui-ux-design/design-governance/SKILL.md) and apply
its decision hierarchy.

Look for, in order: an existing design system or token file, a project brief or
`docs/DESIGN.md`, established product UI, and finally any opted-in personal
dialect (e.g. [sparks_design_system.md](../personas/sparks_design_system.md)).

**This step is not optional.** A palette or type choice that matches a slop
pattern is not a finding if the project *declared* it. Without this step the
audit reports the design system as the defect.

If no authority exists at all, say so as the first finding — an undeclared design
is the root cause of most of what follows.

### Step 2: Load The Checklist

**Read**: `.agent/skills/ui-ux-design/vibe-check/anti-vibe-coding-checklist.md`

Audit against all six parts plus the slop signals — not just the visual ones:

| Pass | Source | Looking for |
| --- | --- | --- |
| Design language | §2.2, §2.3 | Token usage vs. hardcoded values, spacing off the scale, missing type ramp, flat hierarchy |
| Template clone | §2.5 | The detection cluster — flag at **3+ co-occurring**, never on one |
| UX & feedback | §3.3, §3.4, §3.5 | Missing loading/empty/error states, contrast below 4.5:1, keyboard traps, touch targets under 44px, mobile collapse |
| Interaction | §3.6 | Scroll-jacking, head fakes, functionality hidden behind hover, layout-shifting hovers |
| Content & launch | **§6** | Swap-test copy, fabricated proof, `href="#"`, inert controls, missing title/meta/OG/favicon, placeholder strings |
| Slop signals | §"AI Slop Signals" | Phantom refs, clone clusters, over-abstraction, AI tells, unfinished work |

### Step 3: Apply The Thresholds

The checklist's three rules govern this report, not just the slop section:

1. **Threshold over instance.** One match is noise. Report a stylistic signal at
   3+ occurrences, or 2+ independent indicators pointing the same way.
2. **Intent beats pattern.** A declared choice is authorship. Do not flag it.
3. **Confidence is part of the finding.** Separate the two kinds:
   - **Verifiable** — broken links, missing meta tags, phantom imports, contrast
     failures, unfinished stubs. State as fact, report every instance.
   - **Judgment** — visual cluster, naming rhythm, over-abstraction. Mark as
     such and keep it out of Major Vibe Killers.

If a signal would produce more than ~5 findings, report it once with a count.

### Step 4: Report

Emit the Vibe Report using the format in
[vibe-check/SKILL.md](../skills/ui-ux-design/vibe-check/SKILL.md), written to
`docs/reports/`. Every finding carries a file:line and a specific fix.

**Posture: flag and explain. Never silently change. Human decides.**

Example findings, correctly separated:

```markdown
## 🚫 Major Vibe Killers

- [ ] **Dead footer social links**: `Footer.tsx:34-41` — all four icons use `href="#"`.
  - **Fix**: Point each at the real account or delete the icon. Verifiable, 4 instances.

- [ ] **No loading state on the primary action**: `CheckoutButton.tsx:22` — async
      submit with no pending state; the button is re-clickable mid-request.
  - **Fix**: Disable + swap label to a spinner while `isSubmitting`.

## 🎨 Design & Aesthetics

- **Color/Theme**: `Card.tsx` hardcodes `#8b5cf6` in three places while
  `--color-secondary` already holds it. Not a palette complaint — the token
  exists and is declared in `docs/DESIGN.md`; the issue is bypassing it.
- **Spacing/Layout**: `margin: 17px` at `Card.tsx:12` is off the 8pt scale
  (judgment: 1 instance, below threshold — noted, not flagged).
```

Do not report `#0000FF` or `Times New Roman`-class strawmen. Real 2025-era
failures are token bypass, radius entropy, missing states, dead controls, and
absent metadata.

## Pass Criteria

- [ ] Governing authority identified and stated
- [ ] All values trace to design tokens; no hardcoded one-offs
- [ ] Spacing on a single 4pt or 8pt scale
- [ ] Type ramp defined and followed; hierarchy readable
- [ ] Every UI state handled (empty, loading, error, success, disabled)
- [ ] Contrast ≥ 4.5:1; keyboard reachable; focus visible
- [ ] Fewer than 3 template-clone indicators co-occurring
- [ ] §6 clean: live links, real proof, per-route metadata, no placeholder strings
- [ ] No phantom refs and no unfinished work in paths that read as complete

---

## Related

- `/design` — to fix the issues found.
- `/vibe` — to iterate quickly.
- `/impeccable-critique` — for a read-only design critique with persona lenses.
