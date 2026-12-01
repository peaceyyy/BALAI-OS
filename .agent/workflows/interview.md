---
description: Elicit architectural, technical, and contextual decisions using MCQ options with rationales and open-ended questions
---

# /interview - Technical & Architectural Decision Interview

---

## description: Elicit architectural, technical, and contextual decisions using MCQ options with rationales and open-ended questions

> **Purpose**: Gather high-signal technical and architectural decisions before or during planning. Classifies questions into bounded technical choices (Multiple-Choice Questions with candidate rationales and Kairou's lean) and unbounded contextual choices (open-ended questions with sample answers).
> **Role**: Kairou (The Architect)
> **Relevant Protocol**: `.agent/protocols/guidelines/21-decision-elicitation.md`
> **Reference Guide**: `.agent/protocols/references/jmo/interview/guide.md`
> **Annotation System**: Optimized for Antigravity's artifact alert annotations (`> [!IMPORTANT]`, `> [!NOTE]`, etc.) and native `ask_question` tool.

---

## When to Use

- The user explicitly invokes `/interview`.
- Preparing an `implementation_plan.md`, `project_specification.md`, or architecture proposal where critical technical forks exist (database, auth, rendering model, caching, API contracts, state management).
- The user requests an interview to resolve technical direction, architecture, or design decisions before coding.
- An implementation plan has pending architectural decisions that need to be presented to the user as structured choices.

*(For resolving an active code-level blocker, contradiction, or hidden scope discovered during coding, use `/clarify` instead).*

---

## Core Question Classification

Every question asked during `/interview` must be strictly classified:

### 1. Technical Decisions (MCQ Format)

Use when the technical problem space is **bounded** with known architectural options (e.g. SQLite vs PostgreSQL, JWT vs Session Cookie, TanStack Query vs SWR, Client vs Server Components).

**Formatting Rules:**
- Present **2 to 4 viable candidates**. Never present 5+ options.
- For each option, provide a **1-sentence rationale** explaining *why it is a viable candidate* (its trade-off profile and strength). Do not use this space to bash other options.
- **Mandatory Kairou's Lean**: State your specific architectural recommendation and why. Never hedge with "it depends"—take a reasoned technical stance.

**Artifact Annotation Format:**

```markdown
> [!IMPORTANT]
> **[Decision Label]** — *Choose one. Your selection gates downstream implementation.*
>
> - A) **[Option 1]** — [1-sentence rationale: why this is an option]
> - B) **[Option 2]** — [1-sentence rationale: why this is an option]
> - C) **[Option 3]** — [1-sentence rationale: why this is an option]
>
> 💡 *Kairou's lean: Option [X] — [specific architectural reason].*
```

### 2. Contextual / Experiential Questions (Open-Ended Format)

Use when the question depends on **user experience, domain knowledge, team conventions, external infra, or business priorities** that cannot be inferred from code.

**Formatting Rules:**
- Provide clear **1–2 sentence framing** explaining exactly what context is needed and what it impacts.
- **Mandatory Example Answers**: Always provide 2–3 sample answers so the user immediately understands the level of granularity expected.

**Artifact Annotation Format:**

```markdown
> [!NOTE]
> **[Decision Label]** — *Your experience and context shape this decision.*
>
> [1–2 sentence framing: what context is needed and how will it be used?]
>
> ❓ *Example answers: "[Sample Answer A]" / "[Sample Answer B]" / "I have no preference"*
```

---

## Workflow Steps

### Step 1: Scan Existing Context & Codebase
1. Read relevant project files: specifications, current code, schemas, and architecture documents.
2. Filter out questions that can already be answered from the codebase or documentation. **Never ask the user to re-state what is already documented.**
3. Isolate the truly blocking architectural and contextual forks.

### Step 2: Formulate Decision Battery
1. Categorize each fork as either **Technical (MCQ)** or **Contextual (Open-Ended)**.
2. Draft the options, rationales, leans, and example answers following the classification rules above.
3. Keep the battery focused: ask **1 to 3 questions at a time** when interacting in chat, or embed up to 3 decision blocks per phase when generating a plan artifact.

### Step 3: Present Questions
Deliver questions based on invocation context:
- **In Chat (Interactive Session)**: Use Antigravity's native `ask_question` tool for MCQs when available, or formatted markdown blocks.
- **In Artifacts (`implementation_plan.md` / `project_specification.md`)**: Embed the decision blocks **inline**, immediately above the specific tasks that depend on them.
  - Set artifact header:
    ```markdown
    > [!WARNING]
    > **Plan Status: PENDING DECISIONS** — [N] questions require your input before implementation begins.
    ```

### Step 4: Capture & Synthesize Decisions
1. Once the user selects options or provides context, record the decisions explicitly.
2. If updating an artifact, update the status header:
    ```markdown
    > [!TIP]
    > **Plan Status: READY** — All architectural decisions resolved. Ready for implementation.
    ```
3. Record high-stakes decisions in the project specification or ADR (`docs/decisions/`) as appropriate.
4. Proceed to `/plan` finalization or prompt the user for approval to proceed.

---

## Related Workflows

- `/plan` — Kairou project planning mode (embeds these decision blocks).
- `/clarify` — Resolves blocking code contradictions, schema mismatches, or hidden scope during implementation.
- `/grill-plan` — Stress-tests and interrogates an existing plan one question at a time.
- `/impeccable-shape` — Discovery brief for visual/UI design (use for UI discovery rather than `/interview`).
