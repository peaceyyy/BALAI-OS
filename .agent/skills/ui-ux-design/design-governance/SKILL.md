---
name: design-governance
description: Establish human-centered, project-specific direction for web and UI work. Use before planning, building, reviewing, or changing visual interfaces; when a project brief, brand system, personal design preference, motion choice, or AI-slop signal could affect a design decision.
---

# Design Governance

Make visual decisions intentional, legible, and specific to the product. This
skill supplies a quality floor and a decision hierarchy; it does not impose one
visual style.

## Apply The Decision Hierarchy

Resolve conflict in this order:

1. Accessibility, safety, legal requirements, and the product's actual task.
2. Explicit stakeholder direction, established brand, and existing product UI.
3. An approved feature brief or project design system.
4. General usability and quality principles.
5. Opted-in persona or personal preferences.
6. Model defaults. Never use these as a reason for a choice.

If the first three sources are absent or conflict, run `/impeccable-shape` or
ask the smallest useful design question before implementation.

## Preserve Human Intent

State the product-specific character before choosing styling: what users should
notice, feel, understand, or trust. Let color, typography, layout, assets, and
motion support that character rather than substitute for it.

Personal expression is valid when it serves this direction. A persona's palette,
type taste, or interaction style is an available input, not an inherited
default. Record any meaningful choice in the project brief or design system.

## Use Slop Signals As Questions

Read [slop-posture.md](references/slop-posture.md) for the full posture. Treat
detector findings as one of three outcomes:

- **Correct** an accessibility, usability, performance, or implementation
  defect.
- **Question** an unearned generic convention and either replace it or give it
  a project-specific rationale.
- **Keep intentionally** when the pattern supports the brief and remains
  usable, coherent, and distinctive.

Do not claim a surface is "human-made" from style alone. Aim for a design whose
intent, personality, and decisions are evident rather than template-driven.

## Make Tactility Useful

Use motion to communicate state, causality, affordance, or consequence. A
short, subtle shake can be useful when a user attempts an invalid or blocked
action, such as dismissing unsaved input. It must be paired with clear visual or
text feedback, remain optional under `prefers-reduced-motion`, and never be the
only indication of an error.

Avoid continuous attention-seeking motion, decorative pulses for static status,
and generic bounce or elastic easing. Use transform and opacity where possible
to avoid layout jank.

## Report The Decision

Before implementation or in a review, state:

```markdown
## Design Direction

**Authority**: [project source that governs]
**Human Character**: [specific intended quality]
**Personal Preferences**: [opted in / muted / not applicable]
**Slop Signals**: [none / corrected / intentional exception with reason]
**Motion Intent**: [state or feedback it communicates]
```
