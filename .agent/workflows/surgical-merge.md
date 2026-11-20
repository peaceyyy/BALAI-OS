---
description: Perform surgical full-stack branch reconciliation auditing product intent, interactive UI/UX semantics, data contracts, and architectural health across two divergent branches beyond mechanical git diffs
---

# /surgical-merge — Full-Stack Surgical Branch Reconciliation

---

## description: Perform surgical full-stack branch reconciliation auditing product intent, interactive UI/UX semantics, data contracts, and architectural health across two divergent branches beyond mechanical git diffs

> **Purpose**: Reconcile two divergent branches or worktrees at the product, system, and user experience level. Transcends mechanical line-by-line `git diff` merges to prevent silent semantic clobbers, dead prototype code, orphaned assets, and UX regressions.
> **Scope**: Full-stack software systems (Frontend/UX, Backend/APIs, Database/Content/State, and Repository/Environment).
> **Invocation**: Start when the user types `/surgical-merge`, `/reconcile`, or asks to merge or reconcile two branches from a feature/UX perspective.

---

## When to Use

- Merging a feature worktree or long-running branch back into `main` (or between two divergent branches).
- When a mechanical `git merge` would succeed with no git conflicts but risks introducing subtle UX contradictions, dead components, or unlinked assets.
- When two branches have evolved different user flows (e.g., button actions, navigation models, layouts) that require intentional human choices.
- When one branch added assets or prototype components that need auditing for whether to **Integrate**, **Omit**, or **Build on top**.

---

## The Four-Quadrant Audit Framework

During reconciliation, evaluate every divergence through four distinct architectural lenses:

```mermaid
flowchart TD
    subgraph Quadrants ["Four-Quadrant Full-Stack Audit"]
        Q1["1. Frontend & UX Semantics<br>• Interactive contradictions (label vs action)<br>• Component lifecycle & dead prototypes<br>• Design tokens, responsive reflow, motion safety"]
        Q2["2. Backend & API Contracts<br>• Route handler signatures & parameters<br>• Payload validation (Zod, Pydantic)<br>• Middleware, auth, and HTTP status codes"]
        Q3["3. Data, Content & State Pipelines<br>• DB migrations & schema normalization<br>• Static collections & frontmatter metadata<br>• Orphaned media assets & store hydration"]
        Q4["4. Repository & Environment Boundaries<br>• Manifest pins (package.json / lockfiles)<br>• Environment configs (.env.example)<br>• Architectural documentation (README.md)"]
    end
```

---

## Workflow Steps

### Step 1: Dual-Branch State & Boundary Mapping

1. **Identify Targets**:
   - Determine **Branch A** (Target / Baseline, e.g., `main`) and **Branch B** (Incoming / Feature, e.g., `codex/feature-branch`).
   - If worktrees are in use, identify the exact paths of both working directories.
2. **Inspect Repository State**:
   - Inspect recent commit logs and uncommitted working-tree modifications on both branches.
   - Verify lockfiles, package version pins, and directory boundaries.
   - Do **NOT** run blind checkout, hard reset, or destructive git merge commands.

### Step 2: Full-Stack Semantic Audit

Systematically examine modified and added files across both checkouts under the Four Quadrants:

1. **Frontend / UX Semantics**:
   - Do button or link labels match their actual functional behavior? (e.g., Does a button labeled "View" actually preview in a browser tab, or does it trigger an unintended file download?).
   - Are there dormant, deprecated, or superseded components left in the component tree?
   - Do interactive states respect accessibility guardrails (`aria-*` states, `prefers-reduced-motion`)?
2. **Backend & API Contracts**:
   - Have route parameters, request payloads, or response bodies changed?
   - Are client-side fetching calls aligned with server-side schemas?
3. **Data, Content & State**:
   - Were new media files, thumbnails, or icons added to asset folders? Are they properly wired into markdown frontmatter or database seeds, or are they orphaned?
   - Do collection sorting algorithms (`prepareProjectRecords`) properly reflect new metadata fields?
4. **Repository & Environment Boundaries**:
   - Was repository-level documentation (`README.md`) preserved, updated, or deleted?
   - Are required environment variables documented in `.env.example`?

> [!CAUTION]
> **Hard Conflict Blocker ("Stop There and Then"):**  
> If an incompatible database schema migration, colliding database column definition, or irreconcilable breaking API route collision is discovered between the two branches:  
> **HALT IMMEDIATELY.** Do not attempt automated resolution, heuristic adapters, or guessing. Issue a prominent blocker alert in chat, state the exact files and conflicting definitions, and await explicit human instructions before proceeding.

### Step 3: Compile the Decision Matrix Artifact

Compile the findings into a canonical report saved to root `docs/reports/reconciliation-<branchA>-<branchB>.md` (or `docs/audits/`).

Structure every discrepancy using three standard reconciliation options:
- **Integrate**: Combine and harmonize the best aspects of both branches.
- **Omit**: Safely prune dead code, unused prototype files, or obsolete configurations.
- **Build on top**: Refine and elevate the divergent implementation to meet production standards.
- **Architectural Recommendation**: Provide a clear, opinionated recommendation with engineering and user-experience justification.

#### Standard Matrix Format

| # | Domain | Feature / Discrepancy | Branch A (`main`) | Branch B (`feature`) | Conflict / Risk | Options | Recommendation |
|---|---|---|---|---|---|---|---|
| **1** | Frontend | Hero Résumé UX | Single link ("View Résumé") forcing download | Dual action: View in tab ↗ + Download PDF ↓ | Semantic mismatch on main | (A) Keep main<br>(B) Adopt dual action | **Option B**: Recruiter-friendly in-tab viewing with download fallback. |
| **2** | Content | Thumbnail Wiring | Asset added to disk, unlinked in markdown | No asset on disk | Orphaned image asset | (A) Discard image<br>(B) Wire in frontmatter | **Option B**: Rich preview and automatic promotion in sorting pipeline. |
| **3** | Component | Hero Component | `FeaturedFocus` active, `FeaturedProjects` dead | Both files present | Dead code & obsolete types | (A) Keep dormant<br>(B) Omit dead component | **Option B**: Clean code hygiene and eliminates type warnings. |

### Step 4: Interactive Decision Gate (The Interview)

Do **NOT** proceed to edit code automatically after presenting the matrix.

Engage the user using the IDE's interactive interview / question mechanism (such as the native `ask_question` tool or structured interactive questions):
- Walk through each numbered difference.
- Allow the user to select options (e.g., `Diff 1: Option B`, `Diff 2: Option B`, `Diff 3: Option B`).
- Accept custom user refinements or overrides.

### Step 5: Surgical Implementation

Once all decisions are finalized by the user:
1. Apply targeted code, content, and asset updates to the canonical destination files.
2. Synchronize schemas, type definitions, and frontmatter contracts so they remain strictly coherent.
3. If an item was designated **Omit**:
   - If the environment permits file deletion, remove the file.
   - If autonomous terminal execution is restricted, replace the dead component with an explicit deprecation stub and provide the user with the exact one-line command to delete the file permanently.

### Step 6: Human Review Gate

Adhere strictly to the BALAI OS Human Review Protocol:
1. **Stop and Present**: List all modified files with clickable links and a bulleted summary of applied changes.
2. **No Automatic Verification**: Treat implementation as complete for this stage. Do **NOT** automatically execute unit tests, builds, linters, dev servers, or browser checks.
3. **Await Verification Approval**: Wait for the explicit instruction:
   > *"Human review approved; run verification"*

---

## Common Pitfalls & Guardrails

- ❌ **The Blind Git Merge**: Running `git merge` simply because git reports no merge conflicts. Git only checks text overlap; it is blind to broken UI semantics, dead components, and unlinked assets.
- ❌ **Silent Schema Clobbering**: Merging two migrations without validating column type or enum compatibility.
- ❌ **Auto-Pilot Verification**: Running test suites or dev servers immediately after surgical edits without first presenting modified files for human inspection.
- ❌ **Orphaned Asset Accumulation**: Merging image or font files into the codebase without verifying they are actively imported or rendered anywhere.

