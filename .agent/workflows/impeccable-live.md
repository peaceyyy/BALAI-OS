---
description: Browser-based single-element visual iteration with variants and explicit accept/discard
---

# /impeccable-live - Browser Visual Iteration

---

## description: Browser-based single-element visual iteration with variants and explicit accept/discard

> **Purpose**: Iterate on one real UI element in browser context.
> **Source Inspiration**: Impeccable `/impeccable live`.
> **Status**: Experimental adapter workflow. Requires browser/dev-server support.

## When to Use

- User wants to visually iterate on a real element.
- Element is already implemented with real content.
- The question is local to one hero, card, pricing tier, form section, etc.
- The user wants variants to compare before accepting any source change.

Do not use for:

- New greenfield features. Use `/impeccable-craft`.
- Whole-page redesigns. Use `/impeccable-impeccable` or a focused refine workflow.
- Half-written UI, placeholder copy, or default unstyled elements.

## Workflow

### Execution Boundary

Confirm explicit approval for browser automation before using the browser;
availability of browser tools or annotations is not approval. Prepare setup or
source edits for human review, then stop. After any code change, verification
requires "Human review approved; run verification"; browser/E2E execution also
requires separate explicit approval. If execution is not approved, work from
user-supplied annotations/screenshots or explain the pending setup.

### Step 1: Check Requirements

Confirm:

- Dev server URL.
- Browser tool availability.
- Target element/page.
- `docs/PRODUCT.md` and `docs/DESIGN.md` availability when brand fit matters.
- Source file can be mapped from rendered element.

If source maps to generated/build output, do not write there. Route changes to
true source or stop.

### Step 2: Pick Element

For element-attached feedback or a requested annotation toolbar, selectively
read `.agent/protocols/references/jmo/agentation/guide.md` — Benji Taylor,
[benjitaylor/agentation](https://github.com/benjitaylor/agentation), imported via
[23jmo/jmo-skills](https://github.com/23jmo/jmo-skills). Agentation is an optional
input method inside this workflow, not another design workflow. Ask for
manual-copy versus live MCP mode when unclear, and use an existing connection
if present. Installing the toolbar/MCP is not required for ordinary visual
iteration and must not happen silently. Prepare missing integration for review
before executing setup. The reference's PolyForm Shield license remains intact.

Use browser inspection or user-provided target to identify one element.

Accept intent from:

- Freeform comment.
- Action chip style: bolder, quieter, distill, polish, typeset, colorize, layout,
  animate, delight, overdrive.
- User annotations, screenshots, or described strokes if available.

### Step 3: Generate Three Variants

Produce three genuinely different design archetypes, not three color riffs.

Each variant must:

- Respect `docs/PRODUCT.md` voice.
- Respect `docs/DESIGN.md` visual system unless user asks to explore outside it.
- Keep real content and context.
- Be production-quality enough to compare.

### Step 4: Present And Compare

Show:

- Variant A/B/C names.
- What changed.
- Trade-offs.
- Screenshots if browser tooling is available.

The user may:

- Accept one.
- Reject all.
- Ask for another round.

### Step 5: Write Only On Explicit Accept

Do not write source until the user accepts a variant.

If accepted:

1. Patch true source.
2. Present files for human review and stop; accepting the design variant does
   not authorize execution of the resulting code.
3. Verify rendered output only after human review and separate browser approval.
4. Report the accepted variant, files changed, and pending/performed checks.

If all discarded, leave original source unchanged.

## Output Format

```markdown
## Impeccable Live Report

**URL**: [dev server]
**Element**: [target]
**Intent**: [comment/chip]

### Variants

- A: [archetype/trade-off]
- B: [archetype/trade-off]
- C: [archetype/trade-off]

### Decision

- Accepted: A/B/C / None
```

## Related

- `/impeccable-craft` - Use for new features.
- `/impeccable-polish` - Use for final small fixes.
- `/prototype` - Use when exploring before source should change.
