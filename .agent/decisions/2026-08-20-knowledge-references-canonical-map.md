# Decision: Canonical knowledge / references map

**Date**: 2026-08-20
**Status**: Active
**Scope**: project, domain, tooling
**Source**: conversation 2026-08-20 (arose from removing the phantom `.agent/knowledge/*` references)

## Decision

BALAI stores durable written context along **two axes** — *reference vs.
experience* and *template vs. project* — with one canonical location each. The
`.agent/knowledge/*` tree is **abolished**; it never existed on disk and its
function is covered below.

| | **References** (authored docs: how a lib/repo/domain works) | **Knowledge** (learned/experiential: what worked or failed here) |
| --- | --- | --- |
| **Project** (this repo, generated) | `docs/references/` — incl. `code-documentation/`, `domain-glossary/`, `llms.txt` | `docs/knowledge/` — incl. `proven-patterns/`, `anti-patterns/`, `failure-modes/` |
| **Template** (shipped with BALAI, reusable) | `.agent/protocols/references/` — incl. `code-documentation/` | `.agent/skills/` (patterns are encoded as skills; there is **no** `.agent/knowledge/*`) |

**`docs/knowledge/` is the strict, single home for project-specific *learned*
knowledge going forward.** Authored reference material stays in
`docs/references/`; the two are not interchangeable.

Coding-language and repo-convention docs are **references**, not knowledge:
project copies in `docs/references/code-documentation/`, template fallback in
`.agent/protocols/references/code-documentation/` (this fallback exists on disk).

## Why

- Reference (authored: "how this library/repo is meant to be used") and
  experience (learned: "what we proved works/fails here") are genuinely
  different and are consumed at different times; collapsing them loses signal.
- `.agent/knowledge/*` was a template-tier memory path that never existed. A prior
  edit already redirected its consumers to `docs/`; this record finishes and
  fixes that so it stops resurfacing as a phantom.
- Template vs. project must be explicit so an agent knows what is reusable
  doctrine (`.agent/**`) vs. what is this-repo's accumulated record (`docs/**`).
- Fixes RC1-class drift: the system previously named 3+ overlapping
  knowledge/reference locations, none authoritative.

## Applies To

- `.agent/global_instructions.md` §Knowledge Retrieval / §Technical Documentation
  (and its generated `CLAUDE.md` / `~/.claude/BALAI.md`).
- `.agent/workflows/validate.md` — learned lessons → `docs/knowledge/`.
- `.agent/skills/meta-agent-tools/planning-project/SKILL.md` and
  `reasoning-complex-logic/SKILL.md` — the NOTE comments redirecting off the old
  `.agent/knowledge/*` path; they may now cite this record instead.
- The `sync_global_rules.py` reference validator, which flags any surviving
  `.agent/knowledge/*` string.

## Do Not Do

- Do not recreate `.agent/knowledge/*` or write to it.
- Do not put **learned** lessons/patterns/failure-notes in `.agent/skills/`,
  `docs/references/`, or `.codex/` — they belong in `docs/knowledge/`.
- Do not put **authored** reference docs (library usage, coding conventions,
  glossary) in `docs/knowledge/` — they belong in `docs/references/`.
- Do not treat `docs/knowledge/` and `docs/references/` as interchangeable.

## Revisit When

- A genuine need arises for **template-level learned memory** (reusable across
  projects, not encodable as a skill). If so, define its home explicitly under
  `.agent/protocols/references/` (or a newly named tree) — never by reviving
  `.agent/knowledge/*`.
