---
description: Clarify software requests when the user asks to clarify or when a critical implementation ambiguity, contradiction, or hidden scope would change the work
---

# /clarify - Software Clarification Interview

---

## description: Clarify software requests when the user asks to clarify or when a critical implementation ambiguity, contradiction, or hidden scope would change the work

> **Purpose**: Clarify before implementation when the user asks for clarification or when a software request cannot be safely executed without resolving a critical product, design, architecture, API, schema, or integration question.
> **Scope**: Coding, product, design, architecture, planning, and software workflow decisions. Not for general writing or ordinary explanation requests.
> **Invocation**: Start when the user says `/clarify` or asks to clarify an implementation request. Also start automatically when a software request has a material ambiguity, contradiction, or unapproved hidden scope that would change the implementation boundary. (For upfront architectural/technical decision elicitation using MCQs and open-ended questions, use `/interview` instead).

## When to Use

- The user explicitly invokes `/clarify`.
- The user asks to clarify an existing software, product, design, architecture, planning, or implementation request.
- A feature request has a blocking ambiguity that would materially change implementation.
- A request conflicts with existing specs, architecture, code contracts, API shapes, database schemas, design system rules, or prior decisions.
- A change appears to require extra components, migrations, API updates, data transformations, or cross-language contract work that the user did not explicitly approve.
- A frontend/backend boundary is unclear, especially across TypeScript, Python, Flask, API clients, serializers, validators, and database models.

Do not use this workflow merely because the user asks to clarify an explanation, rewrite, or general question. In those cases, answer directly. For upfront decision interviews during planning, use `/interview`. Do not interrupt an implementation request for minor details that can be safely inferred from established project patterns; use this workflow only when the missing decision would materially change behavior, scope, data, interfaces, or user expectations.

## Workflow

### Specification & Decision Interviews

For upfront architectural, technical, and contextual decision-making before or during planning, invoke `/interview` (`.agent/workflows/interview.md`), which specializes in MCQ technical decision gates and open-ended context gathering. For visual/UI discovery, hand that part to `/impeccable-shape` and reuse its brief instead of interviewing twice. Keep ordinary blocker resolution in `/clarify` small and focused on unblocking the active implementation. In this repository, explicitly requested technical specifications belong under `docs/specs/`; do not create `.plans/`.

### Step 1: Freeze Implementation

Stop coding, editing, and implementation attempts until the blocking issue is resolved.

Continue read-only investigation when it helps form better questions:

- Inspect relevant code, specs, docs, schemas, API contracts, and design files.
- Check local documentation before asking the user to restate information that already exists.
- Use authoritative external documentation when current standards, library behavior, or UX/system design best practices materially affect the recommendation.

### Step 2: Identify The Blocker

State the contradiction or unknown precisely:

- **Explicit conflict**: two sources disagree, such as a spec versus an existing component API.
- **Implicit conflict**: code paths transform or consume data in incompatible ways, even if no document says so.
- **Hidden scope**: the requested change requires modifying additional systems, such as migrations, backend endpoints, generated clients, tests, state management, or design tokens.
- **Product/design fork**: multiple valid experiences exist and choosing one changes user expectations.

Name where the conflict appears: file, component, endpoint, schema, workflow, design rule, or previous user instruction.

### Step 3: Recommend A Compromise

Before asking, provide the best available recommendation based on:

- Existing codebase patterns.
- Product intent and previous user preferences.
- API, schema, or type-system constraints.
- UX, accessibility, and system design best practices.
- Maintenance cost and blast radius.

If more research would clearly improve the recommendation, do that research before presenting options.

### Step 4: Ask 1-3 High-Value Questions

Ask only blocking questions. Prefer this shape:

```markdown
I found a blocking mismatch:

**Where**: [file/spec/API/schema/component]
**Problem**: [specific contradiction or hidden scope]
**Recommendation**: [best compromise and why]

Questions:
1. [decision question with 2-3 concrete options]
2. [decision question if needed]
3. [decision question if needed]
```

Do not ask broad discovery questions. Do not quiz the user. Offer concrete options and make the default recommendation clear.

### Step 5: Resume With The Decision

After the user answers:

- Restate the chosen direction briefly.
- List any assumptions that remain.
- Resume implementation only inside the approved boundary.
- If the resolution is a major system or architecture decision, record a compact note in the relevant plan, spec, ADR, or task summary when appropriate.

## Output Format

Use chat by default. Do not create an artifact unless the decision is architectural, system-level, or the user asks for one.

For normal use:

```markdown
I found a blocking mismatch:

**Where**: [location]
**Problem**: [issue]
**Recommendation**: [recommended resolution]

Questions:
1. [question]
```

For major decisions:

```markdown
## Clarified Direction

**Blocker**: [problem]
**Decision**: [chosen direction]
**Reason**: [why]
**Boundary**: [what will and will not change]
**Follow-Up**: [docs/spec/ADR update if needed]
```

## Related

- `/plan` - Use for broader upfront project planning.
- `/review-plan` - Use to review a plan or spec before implementation.
- `/impeccable-shape` - Use for design brief discovery before UI work.
