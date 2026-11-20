---
name: brand-identity
description: Use when managing brand consistency, defining design tokens, enforcing tech stack rules, or establishing voice/tone guidelines.
---

# Brand Identity (Protocol)

> **Paths**: references to `.agent/**` are relative to the **workspace root**, not
> to this file. `scripts/sync_skills.py` mirrors this skill into `.claude/skills/`
> without rewriting links, so no single `../` chain resolves in both trees.

## When to use this skill

- User asks for "brand guidelines"
- User mentions "consistency" or "tone"
- Triggered by context requiring brand alignment

## Core Protocols

- **Governance (load first)**: [design-governance](../design-governance/SKILL.md)
  — decision hierarchy and quality floor. Project brand and approved briefs
  outrank persona preferences.
- Sparks Design System & Doctrine: `.agent/personas/sparks_design_system.md`
  — the **opt-in** personal dialect, not a project-wide default.

## Workflow

1.  **Check Guidelines**: Review `.agent/personas/sparks_design_system.md` for "Safe Zones" and "Novelty Rules".
2.  **Verify Assets**: Ensure colors match the "Cosmic System" (neutral grays, cosmic blue accents).
3.  **Enforce Voice**: Ensure communication is "Calm, welcoming, quietly confident".
4.  **Reject Novelty**: If a design choice is purely ornamental, flag it.
