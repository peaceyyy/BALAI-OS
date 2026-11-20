---
name: vibe-check
description: Audit UI/UX against the Anti-Vibe Coding Checklist to ensure modern aesthetics and best practices.
metadata:
  author: user
  version: "1.0.0"
  argument-hint: "file-or-pattern"
---

# Vibe Check

Review UI/UX code against the **Anti-Vibe Coding Checklist** to ensure modern aesthetics and best practices.

## How It Works

1.  **Read Context**: Analyze the provided files (or the entire active UI context if none provided).
2.  **Load Rules**: Read `anti-vibe-coding-checklist.md` located in this skill directory.
3.  **Establish Authority**: Identify what governs this UI before judging it — design
    system, project brief, established product UI, or an opted-in personal dialect.
    See [design-governance](../design-governance/SKILL.md). A *declared* choice is
    authorship, not slop; do not report the design system as the defect.
4.  **Audit**: Compare the implementation against the "Anti-Patterns" and "Fixes" in the checklist.
    - **Technical**: Libraries vs. Custom, Clean Patterns.
    - **Design**: Consistency, Hierarchy, Spacing, Tokens.
    - **UX**: Feedback, Onboarding, Accessibility, Mobile.
    - **Content & Launch** (§6): Copy specificity, real social proof, live links,
      working controls, per-route metadata, no placeholder strings.
    - **Slop Signals**: Phantom deps, clone clusters, over-abstraction, AI tells.
5.  **Report**: Generate a "Vibe Report".

> **Posture**: Flag and explain. Never silently change. Human decides.
>
> **Separate the two kinds of finding.** Verifiable defects (dead links, missing
> meta tags, phantom imports, contrast failures, unfinished stubs) are stated as
> fact and reported per instance. Stylistic judgments (visual cluster, naming
> rhythm, over-abstraction) need a threshold — 3+ occurrences or 2+ independent
> indicators — and stay out of Major Vibe Killers.

## Usage

**Arguments**: `files` (optional) - The specific files or directories to audit. If empty, the agent should ask or infer based on open files.

## Vibe Report Format

Generate the output in the following format:

```markdown
# 🌊 Vibe Check Report

**Vibe Score**: [1-100] / 100
**Verdict**: [Passed / Needs Polish / Critical Fail]

## 🚫 Major Vibe Killers

(List top 3 critical issues that ruin the feel)

- [ ] **Issue**: [Description]
  - **Fix**: [Specific recommendation]

## 🎨 Design & Aesthetics

- **Color/Theme**: [Comments on consistency, tokens]
- **Typography**: [Comments on hierarchy, readability]
- **Spacing/Layout**: [Comments on breathing room, grid]

## 🧠 UX & Polish

- **Feedback**: [Interactive states, loading, errors]
- **Mobile**: [Responsiveness check]

## 🤖 AI Slop Signals

(Structural patterns that signal uncurated AI generation — your call on each)

- **Phantom Deps**: [Any imports not in the manifest, or "None found"]
- **Clone Clusters**: [Repeated logic blocks, or "None found"]
- **Over-Abstraction**: [Single-use utils/wrappers, or "None found"]
- **AI Tell**: [Robotic naming or structural predictability, or "None found"]

## 📝 Content & Launch Hygiene

(Verifiable — report every instance with file:line)

- **Copy**: [Hero/section headers that fail the swap test, or "Specific"]
- **Social Proof**: [Fabricated testimonials/logos/stats, or "None found"]
- **Dead Ends**: [, inert controls, orphan CTAs, missing routes, or "All live"]
- **Metadata**: [Missing title / description / OG image / favicon per route, or "Complete"]
- **Placeholder Strings**: [Lorem, TODO, example.com, stale year, or "Clean"]

## ✨ Quick Wins

(Low effort, high impact changes)

1. ...
2. ...
```

## Resources

- [Anti-Vibe Coding Checklist](./anti-vibe-coding-checklist.md)
