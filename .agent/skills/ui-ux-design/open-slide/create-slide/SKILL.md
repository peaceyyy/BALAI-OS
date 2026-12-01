---
name: create-slide
description: Create, draft, author, or generate new React slide decks in an open-slide workspace. Triggers on "/create-slide", "make slides about X", "make a deck about X", "create a presentation", or adding content under slides/.
---

# Create a slide in open-slide

Adapted from **Yiwei Ho**, [open-slide/open-slide](https://github.com/open-slide/open-slide). MIT; see `LICENSE`.

## BALAI integration

Load `.agent/skills/ui-ux-design/design-governance/SKILL.md` before proposing visual directions or writing slide code. Follow the project's decision hierarchy: explicit user/brand direction or a selected `themes/` bundle outranks persona defaults.

This skill owns the **workflow** for drafting a new deck. The technical reference — file contract, 1920×1080 canvas, type scale, palette, layout, assets — lives in `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`. Read that skill before writing code.

**Workspace Preflight**: Check whether the current workspace is initialized for `open-slide` (look for `slides/`, `open-slide.config.ts`, or `@open-slide/core` in `package.json`). If not initialized, stop and guide the user to initialize an open-slide workspace (or run `/open-slide`):
```bash
npx @open-slide/cli init my-deck
cd my-deck
npm run dev
```
Do not run terminal commands autonomously unless bypass mode is active.

You only write files under `slides/<id>/`. Never modify `package.json`, `open-slide.config.ts`, or existing slides.

## Step 1 — Pick a theme

List files under `themes/` (if the directory exists). If any theme markdown files exist (anything other than `README.md`), use your native question tool (`ask_question` / `AskUserQuestion`) or chat to offer each theme id as an option plus a final **"no theme — design from scratch"** option. (With 4+ themes, offer the 3 most topic-relevant plus "no theme".)

- If the user picks a theme: read `themes/<id>.md` end-to-end. The theme's palette, typography, layout, and Title/Footer components are now authoritative — copy them directly into the slide. If the theme declares a webfont import, load it per `.agent/skills/ui-ux-design/open-slide/slide-authoring/references/webfonts.md` (module-level, slide-keyed injection) — don't let the slide silently fall back to system fonts. **Also set `theme: '<theme-id>'` on the `meta` export in `index.tsx`** (e.g. `export const meta: SlideMeta = { title: '…', createdAt: '…', theme: '<theme-id>' };`) so the slide back-links to the theme. In Step 2, skip the **aesthetic direction** question (the theme already commits to one direction); you still need the topic itself, so confirm it before moving on. Page count and text density are independent of theme — ask those normally. For motion, if the theme's Motion section commits to a philosophy, present it as the "(Recommended)" option and reuse the theme's paste-ready keyframes; the user can still override.
- If the user picks "no theme", or `themes/` contains no theme markdown files: proceed to Step 2 unchanged.

If you skip the aesthetic question because a theme was picked, restate the theme name in Step 2 so the user can correct course before you start writing.

## Step 2 — Clarify requirements (MUST ask before writing code)

**Before writing any code, lock in the four key style decisions below via your native question tool (`ask_question` / `AskUserQuestion`) or chat.** They shape every downstream choice (layout, type scale, asset needs, motion code), so locking them in up front avoids rework. Only skip a question when it's already unambiguously answered — by the user's original message, or by a theme picked in Step 1 (a theme settles aesthetic direction, so ask only the remaining three) — and if you skip, restate your assumption so they can correct it.

**Topic comes first.** A meaningful aesthetic recommendation requires knowing what the deck is about. If the user's initial request is thin ("make me a deck", "draft some slides"), ask first to gather topic, audience, and any draft outline. Skip this only if the topic is already clear from the user's message — in which case restate your reading of the topic in the next call so they can correct course.

Then ask these four in a single multi-question call:

1. **Aesthetic direction** — propose 3 visual directions tailored to *this* topic. Do **not** pull from a fixed preset list. Each option must combine a vibe word + a concrete visual cue (palette, typography, motif) so the user can picture it; bare labels like "minimal" or "corporate" alone are too vague. The three options should feel meaningfully different from each other — not three flavors of the same idea.

   How options should shift with topic:
   - *"Intro to Rust for backend engineers"* → **rust-orange technical editorial** (warm rust/charcoal, mono headings, code-grid layout) · **blueprint dev-doc** (cyan grid on near-black, monospace, schematic feel) · **brutalist terminal** (lime-on-black, ASCII rules, no-nonsense)
   - *"Q2 product roadmap for stakeholders"* → **calm corporate clean** (off-white, single accent, generous whitespace) · **confident editorial** (large display serif, tight grid, one bold accent) · **data-forward dashboard** (charts as hero, muted neutrals + status colors)
   - *"Kindergarten parent night"* → **playful crayon** (paper texture, hand-drawn accents, primary colors) · **soft pastel storybook** (peach/mint, rounded type, illustrated icons) · **warm photo-led** (full-bleed kid photos, simple captions)

   Mark the option that best fits the topic and audience as "(Recommended)" so the user has a sensible default.

2. **Page count** — rough length. Offer brackets: 3–5 (short), 6–10 (standard), 11–20 (deep dive).
3. **Text density per page** — how much copy lives on each page? Offer: minimal (one line / big number), light (heading + 2–3 bullets), standard (heading + 4–5 bullets or short paragraph), dense (multi-column / detailed). This directly drives type scale and layout.
4. **Motion** — does the user want CSS/React animations and transitions, or a fully static deck? Offer: static (no motion), subtle (fades / entrance only), rich (keyframes, staggered reveals, looping visuals). If animated, plan around the framework primitives first — `<Steps>`/`<Step>` for staged reveals, `SlideTransition` for page changes, morph for shared-element continuity (see `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md`) — plus CSS `@keyframes` / inline `style` + `useEffect` for in-page motion; no extra libraries.

After those four, ask follow-ups **only if still unclear**: brand colors, required assets. Don't pad the conversation with questions already answered.

## Step 3 — Pick a slide id

Use **kebab-case**, short, descriptive. Examples: `rust-intro`, `q2-roadmap`, `team-offsite-2026`. Check `slides/` to avoid collisions.

## Step 4 — Plan the structure

Sketch the slide as a list of page roles before writing code. Common page types:

| Role             | Purpose                                       |
| ---------------- | --------------------------------------------- |
| Cover            | Title + subtitle, strong visual               |
| Agenda           | What's coming (3–5 items)                     |
| Section divider  | Big label between chapters                    |
| Content          | Heading + 2–5 bullets OR heading + one visual |
| Big number       | One statistic the size of the canvas          |
| Quote            | Pull-quote with attribution                   |
| Comparison       | Two-column before/after or A vs B             |
| Closing          | CTA, thanks, contact                          |

**Rule of thumb**: one idea per page. If you're tempted to put two, split them.

If the deck topic naturally calls for specific real images the user must supply (product screenshots, team photos, customer dashboards), plan where those go and use `<ImagePlaceholder>` from `@open-slide/core` — see `.agent/skills/ui-ux-design/open-slide/slide-authoring/references/assets.md`. Default is **no placeholders**: only insert one when a real image is genuinely required.

## Step 5 — Commit to a visual direction

Pick one coherent palette / type scale / aesthetic and hold it across every page. The full set of constraints (palette structure, type scale, padding, aesthetic options) lives in `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md` — apply it, and state your **Design Direction** summary per `.agent/skills/ui-ux-design/design-governance/SKILL.md`.

**Default: declare a top-level `export const design: DesignSystem = { … }`** at the top of `index.tsx` (after imports) using the chosen palette / type scale, and reference the values via `var(--osd-X)` from inline styles. This keeps the slide tweakable from the Design panel after generation, which is what the user almost always wants. Only skip the `design` const for a one-off slide whose palette is intentionally locked and not meant to be re-themed — in that case, fall back to the local `palette` constants pattern. Read `.agent/skills/ui-ux-design/open-slide/slide-authoring/references/design-system.md` for the format and available tokens.

Consult `.agent/skills/ui-ux-design/frontend-design/SKILL.md` for deeper aesthetic guidance when the user wants something bold.

## Step 6 — Write `slides/<id>/index.tsx`

Read `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md` before writing — it covers the file contract, canvas rules, type scale, spacing, and asset imports, and it includes a starter template you can copy. Don't duplicate that knowledge here; use it.

If the user asked for a speech script / speaker notes (in the initial request or at any point after), write it into the slide's `export const notes` array — the framework's built-in speaker-notes feature, shown in the presenter view. Never deliver a script as a markdown or text file.

## Step 7 — Self-review & Human Review Gate

Run the static checklist in `.agent/skills/ui-ux-design/open-slide/slide-authoring/SKILL.md` ("Self-review before finishing") covering structural correctness, vertical budget math (≤ 1080px), layout discipline, and asset existence.

Under BALAI's Human Review Workflow:
- **Stop after writing `slides/<id>/index.tsx` and present the created file for human review.**
- Do not automatically run build checks or browser preview screenshots until the user gives explicit approval ("Human review approved; run verification", plus separate approval for browser previewing).

## Step 8 — Hand off to the user

Tell the user:

- The slide id and file path you created (`slides/<id>/index.tsx`).
- That the dev server will hot-reload — they can open `http://localhost:5173/s/<id>` (or refresh the home page).
- If you wrote speaker notes: that they live in the slide's `notes` export and show up in the viewer's notes drawer and the presenter view in present mode.
- If dev isn't running: instruct them to run the project's `dev` script from the project root with its package manager (`npm run dev`, `pnpm dev`, etc.).
- Offer optional visual preview verification once human review is approved.
