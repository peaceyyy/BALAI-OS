---
description: Coding documentation ingestion into references for agent knowledge
---

# /ingest — Ingest external documentation

---

## description: Documentation ingestion into references

> **Purpose**: Load external docs using web_search to context and store inside root docs references
> **Skill**: Document Processor (System)

**Project Workflows output convention**: Store ingested, generated, or project-specific references under `docs/references/`. Do not append project-facing reference material to `.agent/` or `.codex/`; those folders are template/instruction infrastructure.

## When to Use

- "Go over the codebase and retrieve relevant docs of the tech stack used"
- "Learn this library"
- "Update knowledge about [Framework]"
- "Read this documentation URL"

## Workflow

### Step 1: Define Source & Context

**Input**:

- URL (Docs Site)
- Markdown / plain text (Local File)
- **Binary document** (PDF, DOCX, PPTX, XLSX, EPub, image, audio) — see Step 2B
- GitHub Repo (README.md)
- **Implicit Strategy**: If no language or framework is explicitly specified, the agent MUST first identify the target tech stack.

**Source routing**:

| Source is… | Go to |
| --- | --- |
| A URL or docs site | Step 2A |
| A binary document | Step 2B |
| Already plain text / Markdown | Step 3 |

**Action (Implicit Mode)**:

1. **Analyze Codebase**: Inspect configuration files (`package.json`, `requirements.txt`, `go.mod`, etc.) or read source code to determine the primary framework/library.
2. **Check Specifications**: Review project specs or architecture docs if available.
3. **Web Search**: Use `web_search` to find the official documentation URL for the identified technology.

### Step 2A: Site Map & Structure Discovery (web sources)

**Goal**: Optimize ingestion by leveraging the documentation's native structure.

**Action**:

1. **Find Site Map**: Attempt to locate `/sitemap.xml` or a "table of contents" page to understand the documentation hierarchy.
2. **Smart Traversal**: Many documentation sites (Docusaurus, GitBook, etc.) are structured for easy parsing. Look for "Introduction", "Core Concepts", and "API Reference".
3. **Target Relevant Sections**: Prioritize sections relevant to the current task or codebase context (e.g., if working on auth, focus on "Authentication" sections).

### Step 2B: Document Conversion (binary sources)

**Goal**: Turn a binary document into Markdown the agent can read, cite, and diff — without depending on any single assistant's native file-reading ability.

**Tool**: [`markitdown`](https://github.com/microsoft/markitdown) (MIT, Microsoft). Converts PDF, DOCX, PPTX, XLSX, EPub, HTML, CSV/JSON/XML, images (EXIF + OCR), and audio (transcription) into structure-preserving Markdown.

**Why a CLI and not an agent-native reader**: the conversion must produce the same artifact whether the session is running in Claude Code, Codex, or Antigravity. A committed Markdown file is portable, greppable, and reviewable in a diff; an in-context PDF read is none of those.

**Action**:

1. **Convert to a raw artifact** — preserve the full conversion before summarizing:

   ```bash
   uvx --from "markitdown[all]" markitdown "<source-file>" -o "docs/references/raw/<slug>.md"
   ```

   - `uvx` runs it on demand and caches it; no install or virtualenv is required.
   - The `[all]` extra pulls the PDF/Office/OCR converters. Plain `uvx markitdown` is lighter but only handles text-ish formats (HTML, CSV, JSON, XML).
   - Reading from stdin works too; pass `-x <ext>` as an extension hint when the source has no filename.

2. **Sanity-check the conversion before trusting it.** Confirm headings, tables, and code blocks survived. Scanned PDFs, multi-column layouts, and slide decks degrade the most — if the output is garbled, say so and stop rather than synthesizing from a bad extraction.

3. **Proceed to Step 3** using the raw Markdown as the source. Keep the raw file: it is the citable ground truth behind the synthesized reference, per the "never guess" principle.

> **Scope note**: convert only what was asked for. Do not walk a directory of documents and bulk-convert on your own initiative.

### Step 3: Read & Process

**Tool**: `read_url_content` (web), the Step 2B raw Markdown (binary sources), or `view_file` (local text).
**Action**: Extract key concepts, API signatures, and usage examples.

### Step 4: Synthesis (Minimize Tokens)

**Format**: `llms.txt` Standard or concise Markdown.

- Remove fluff (marketing text, navigation, comments).
- Keep code blocks & strict API definitions.
- Summarize concepts.

### Step 5: Update Knowledge Base

1.  **Append** to `docs/references/llms.txt` (or create a specific topic file).
2.  **Link** in `docs/references/code-documentation/`.

---

## Output

- `docs/references/llms.txt` updated.
- `docs/references/code-documentation/**.md`.
- `docs/references/raw/**.md` — full conversions of binary sources (Step 2B only).

## Tooling

| Need | Tool | Setup |
| --- | --- | --- |
| Web docs | `web_search` / `read_url_content` | none (agent-native) |
| Binary documents | `markitdown` via `uvx` | none; requires `uv` on PATH |

If `uv` is unavailable in a given environment, fall back to `pipx run --spec "markitdown[all]" markitdown` or a project-local `pip install "markitdown[all]"`. Do not install it globally without asking.
