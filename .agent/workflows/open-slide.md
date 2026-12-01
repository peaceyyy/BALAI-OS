---
description: Initialize an open-slide presentation workspace or route to /create-slide, /apply-comments, and /create-theme
---

# /open-slide - Agent-Native React Slide Framework Suite

---

## description: Initialize an open-slide presentation workspace or route to /create-slide, /apply-comments, and /create-theme

> **Purpose**: Scaffold a new `open-slide` presentation workspace or route slide-authoring, comment-processing, deictic cursor resolution, and theme-creation tasks to the canonical BALAI open-slide skills.
> **Source Inspiration**: Yiwei Ho's [open-slide/open-slide](https://github.com/open-slide/open-slide).
> **Persona**: **Sparks (Designer)** governed by `.agent/skills/ui-ux-design/design-governance/SKILL.md`.

## Available Suite Commands & Skills

| Command / Skill | Canonical Skill Path | Purpose |
| --- | --- | --- |
| `/create-slide` | `.agent/skills/ui-ux-design/open-slide/create-slide/SKILL.md` | Draft a new presentation deck under `slides/<id>/index.tsx` after clarifying theme, aesthetic direction, page count, text density, and motion |
| `/apply-comments` | `.agent/skills/ui-ux-design/open-slide/apply-comments/SKILL.md` | Batch-process in-source `@slide-comment` inspector annotations in reverse line order and remove resolved markers |
| `/create-theme` | `.agent/skills/ui-ux-design/open-slide/create-theme/SKILL.md` | Create or extract a reusable theme bundle (`themes/<id>.md` + `themes/<id>.demo.tsx`) |
| `slide-authoring` | `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md` | Technical reference for the 1920×1080 canvas, vertical budget math, `DesignSystem` tokens, speaker `notes`, `<Steps>`, `SlideTransition`, and `MorphElement` |
| `current-slide` | `.agent/skills/ui-ux-design/open-slide/current-slide/SKILL.md` | Resolve deictic references ("this slide", "this heading") from `node_modules/.open-slide/current.json` |

## Workflow

### Mode 1: Workspace Initialization (`init`)

If the current directory is not yet an `open-slide` workspace (no `slides/` directory or `@open-slide/core` in `package.json`), or if the user asks to set up / initialize a new `open-slide` project:

1. **Ask or confirm the deck workspace name** (e.g., `my-deck` or current folder).
2. **Present the operator commands** (per BALAI's terminal constraint, ask the user to run the initialization command unless bypass mode is active):

   ```bash
   npx @open-slide/cli init my-deck
   cd my-deck
   npm run dev
   ```

3. **Optional BALAI Bootstrap**: If they want full BALAI OS project bridges (`AGENTS.md`, `CLAUDE.md`, `.claude/skills/`) inside the newly created `my-deck` folder, also provide:

   ```bash
   python boot_agent.py "path/to/my-deck"
   ```

4. Wait for the user to confirm initialization before proceeding to `/create-slide` or `/create-theme`.

### Mode 2: Route to Authoring, Comments, or Themes

If the workspace already contains `slides/` or `@open-slide/core`:

- **Drafting a new slide deck**: Load `.agent/skills/ui-ux-design/open-slide/create-slide/SKILL.md` and `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`.
- **Editing "this page" or "this element"**: Load `.agent/skills/ui-ux-design/open-slide/current-slide/SKILL.md` first to read `node_modules/.open-slide/current.json`, then consult `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`.
- **Applying inspector `@slide-comment` markers**: Load `.agent/skills/ui-ux-design/open-slide/apply-comments/SKILL.md` and `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`.
- **Creating or extracting a theme**: Load `.agent/skills/ui-ux-design/open-slide/create-theme/SKILL.md` and `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`.
