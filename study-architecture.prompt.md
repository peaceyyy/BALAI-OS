---
name: studyArchitecture
description: Deconstruct a codebase's backend architecture and design decisions from first principles for interviews
argument-hint: [optional specific component, module, or focus area]
---

# Study Architecture & Backend Design Decisions

I need to deeply and intuitively understand the architecture, engineering mechanics, design patterns, and tradeoffs of this codebase for a technical interview and system design defense. Some parts of this codebase may have been built quickly or "vibe-coded," so I need to unpack the decisions behind them and formalize why they work.

Please inspect this codebase (read-only) and walk me through it in **Arc / First-Principles mode** (clear mental models + exact code trace, no "magic").

> **Learner Style Note**: Check `.agent/protocols/references/learning_profile.md` if available to see how I like concepts explained. Use familiar cross-domain analogies (e.g., Gaming/PUBG, Chess, Cubing, everyday physical intuition) to anchor abstract ideas before breaking them down into structural logic and code.

## 1. End-to-End Pipeline & Data Flow
- Trace the exact **offline data/indexing/seeding flow** (how reference data is created, ingested, and persisted) vs. the **online request/query flow** (what happens from the incoming user request to the final response).
- Reference the exact file paths, functions, entrypoints, and data schemas at every step.

## 2. Architectural Decision Audit ("Why was it built this way?")
- Identify the key technical choices made in this backend (storage engines, databases, libraries, concurrency mechanisms, caching layers).
- Contrast each choice against standard industry defaults (e.g., Why in-memory vs. relational SQL? Why this specific library or data structure?).
- If a pattern emerged organically from vibe-coding, formalize it with its proper engineering terminology and trade-off profile.

## 3. Concept Deconstruction & The "Glass Box" (Analogy Anchor)
- Anchor any non-obvious algorithms, math, data structures, or AI/ML components to intuitive metaphors (e.g., gaming mechanics, physical tools, everyday systems).
- Answer the fundamental "Why raw data fails" question (e.g., Why not just compare raw values/strings/pixels? What does the transformation accomplish?).
- Explain the mechanics visually (directions, knobs, hierarchies) rather than just dumping formulas.

## 4. Scaling Analysis & Failure Mode Audit (System Design)
- Where does this system break in the real world? (Edge cases, race conditions, memory leaks, threshold brittleness, cold starts).
- Analyze scaling limits: What happens at 10x, 100x, and 10,000x catalog/request volume? What is the exact tipping point where the current design must be re-architected?

## 5. Interactive One-by-One Coaching (Crucial)
- Do NOT dump all technical concepts into a single overwhelming wall of text.
- Present the core concepts **one at a time**:
  1. Lay out the high-level roadmap.
  2. Explain Concept 1 with an analogy, the code snippet, and the tradeoff.
  3. End with **one intuitive checkpoint question** to test my mental model.
  4. Wait for my answer before advancing to the next concept.

## 6. Interview Stress-Test
- Conclude with **3 to 5 senior-level interview questions** targeting the specific code and architecture of this project (covering math/mechanics, concurrency/data integrity, threshold tuning, and system design scaling).
- Wait for my answers before grading and providing feedback.
