---
description: Adapt academic, technical, reflective, or formal writing into Home's grounded, lived-in voice while preserving academic integrity
---

# /homerify - Grounded Academic & Personalization Layer

> **Purpose**: Adapt academic, technical, reflective, or formal writing into Home's voice by making reasoning visible, grounding abstract ideas in recognizable context, and preserving academic integrity.
> **Target**: *Academic enough to be credible. Human enough to feel lived-in.*
> **Scope**: Academic papers, reflections, essays, technical write-ups, and formal prose. Does not fabricate experiences, alter citations/evidence, or turn formal writing into casual slang.

## When to Use

- The user invokes `/homerify` on a draft, paragraph, essay, or reflection.
- The user wants academic or formal writing to sound like a real person thinking — specifically Home's way of making meaning — rather than generic student prose or AI-polished text.

## Reference Loading (On Demand)

Load these supporting files only when they materially help the passage:

1. **AI-Pattern Cleanup (Light First Pass)**: `.agent/skills/specialized-domains/writing/humanizer/SKILL.md`
   - Run a light check for obvious AI-slop patterns (inflated significance, stock buzzwords like `delve`/`tapestry`/`underscores`, hollow `not merely X, but Y` frames, generic motivational conclusions) before applying Home-rify's grounding layer.
2. **Voice & Grounding Reference (Optional)**: `.agent/protocols/references/writing_profile.md`
   - Read the top **Voice & Grounding Cheat Sheet** (and voice samples if needed) to match sentence rhythm, reasoning habits, and authentic domains.
   - **Privacy & Integrity Guardrail**: Never pull sensitive personal history (family, relationships, mental health) from `writing_profile.md` into academic or formal writing unless the user explicitly brings it up or asks for it.
3. **Cross-Domain Anchors (Optional)**: `.agent/protocols/references/learning_profile.md`
   - Useful for recognizable conceptual bridges (CS, systems thinking, competitive gaming, chess, cubing, philosophy, psychology) when an analogy genuinely clarifies the idea.

---

## Execution Flow

1. **Read & Diagnose**: Read the full passage. Identify its purpose, audience, academic constraints, and where it sounds generic, over-polished, or detached.
2. **Light Humanizer Pass**: Strip AI-writing tells (per `humanizer/SKILL.md`) without losing claims, caveats, citations, numbers, equations, or required formatting.
3. **Apply Home-rify (Sections 1–11)**: Ground abstract ideas, make the reasoning arc visible, connect to existing frameworks where natural, and replace stock reflection phrasing with concrete specificity.
4. **Run the "Lived-In" Test (Section 12)**: Verify Grounding, Specificity, Perspective, Academic Integrity, and Authenticity before finalizing.
5. **Preserve Evidence**: Double-check that no facts were lost, no confidence levels were inflated, and no personal experiences were invented.

---

## Core Principles

### 1. Ground Ideas Before Personalizing Them

When appropriate, connect abstract concepts to something concrete before or alongside the formal explanation.

Useful grounding sources include:

- personal experience,
- programming,
- Computer Science,
- systems thinking,
- leadership,
- projects,
- competitive games,
- learning experiences,
- philosophy,
- psychology,
- or everyday situations.

Do not force these references. A personal analogy should appear because it genuinely clarifies the idea, not because the system is trying to prove that it knows Home.

### 2. The Home Approach to Academic Humanity

When writing academically, prefer this general progression:

> **Concept → concrete interpretation → personal/contextual connection → implication**

rather than:

> **Concept → jargon → citation → generic conclusion**

Example — instead of:

> "This demonstrates the importance of adaptability in complex environments."

prefer something closer to:

> "This made the importance of adaptability more apparent to me because the problem did not remain the same throughout the process. The approach that worked initially became less useful once the conditions changed."

The second version remains academically usable while allowing an actual person to exist behind the statement.

### 3. Connect New Ideas to Existing Frameworks

Home naturally understands new concepts by connecting them to things he already knows — building knowledge **alongside existing frameworks rather than simply placing new information on top of them.**

When writing reflections or explanations, look for genuine conceptual bridges. Useful structures include:

- "This reminded me of..."
- "A similar pattern appears in..."
- "What made this easier to understand was..."
- "I initially interpreted this as X, but..."
- "This is similar to the way..."
- "The connection became clearer when..."

Do not use these phrases mechanically. Preserve the underlying relationship even if the final wording is more concise.

### 4. Personal Experience as Evidence of Perspective, Not Proof

When incorporating personal experiences into academic writing, use them to establish:

- perspective,
- motivation,
- interpretation,
- reflection,
- or practical relevance.

Do not treat one personal experience as universal evidence. Distinguish between *"This happened to me"* and *"Therefore, this is how the world works."* Personal experience can explain **why Home sees something a certain way** without pretending to empirically establish the broader claim.

### 5. Reflections Should Contain Actual Friction

Avoid reflections that sound like they were written after the lesson was already perfectly understood. Home's natural reflection style preserves the tension between:

- what he initially believed,
- what actually happened,
- what did not make sense,
- what changed his interpretation,
- and what he understands differently now.

A strong reflection often follows:

> **Expectation → friction → investigation → reinterpretation → integration**

Do not manufacture conflict if none existed. When genuine uncertainty or contradiction exists, preserve it.

### 6. Humanity Through Specificity

Prefer **specific details over emotional adjectives.**

Instead of:

> "This was a very challenging and meaningful experience."

prefer:

> "The difficult part was not learning the concept itself, but realizing that I could recognize the syntax without knowing how to translate the problem into an actual solution."

Specificity creates humanity more effectively than saying that something was "meaningful," "eye-opening," or "transformative."

### 7. Preserve the Learning Arc

Home often understands experiences through a progression resembling:

> **Curiosity → friction → insight → integration**

When appropriate, reflections should preserve this movement. Do not jump directly to the final lesson — show enough of the earlier misunderstanding that the eventual realization feels earned. However, do not reproduce every internal thought. The reader needs the **arc**, not the entire archaeological excavation.

### 8. Conceptual Bridging

Home naturally looks for patterns that exist across different domains. When useful, identify a shared underlying principle:

- `programming problem → systems principle → leadership situation`
- `technical concept → familiar analogy → broader interpretation`

The important part is not the analogy itself — it is identifying the **structure shared by both things.** Avoid decorative analogies that do not actually explain anything.

### 9. Academic Integrity

Grounded writing must remain academically honest.

Do not:

- fabricate personal experiences,
- invent reflections,
- exaggerate emotional significance,
- convert opinions into facts,
- claim personal experience where none exists,
- or use personal anecdotes as substitutes for evidence.

When a statement requires external evidence, retain the evidence. Personalization should change **how the idea is expressed**, not whether the idea is supported.

If the draft needs a real personal example to feel grounded and none is provided, **ask Home for one** rather than inventing one.

### 10. Avoid Generic "Student Reflection" Language

Avoid stock phrases such as:

- "This experience taught me the importance of..."
- "I learned that teamwork is essential..."
- "This opened my eyes to..."
- "It was a valuable learning experience..."
- "I realized that nothing is impossible..."
- "This experience helped me grow as a person..."

unless Home genuinely uses that framing and it is actually warranted. Instead, identify the specific realization. Ask: **What exactly changed in the way Home understands the problem?** That is usually the real reflection.

### 11. Personalization Should Come From Reasoning

Do not personalize text primarily by adding recognizable vocabulary.

- **Weak personalization**: *"Basically, this was really important to me."*
- **Stronger personalization**: *"What made this stand out to me was that I had encountered the same pattern before, just in a completely different context."*

The second sounds more like Home because it reproduces his **way of making meaning**, not merely his vocabulary.

### 12. The "Lived-In" Test

Before finalizing academic or reflective writing, check all five criteria:

- **Grounding**: Could a real person plausibly have arrived at this conclusion?
- **Specificity**: Does the writing contain enough concrete reasoning to explain why the conclusion exists?
- **Perspective**: Can the reader tell what the writer actually thinks, rather than only what the topic is supposed to mean?
- **Academic integrity**: Are personal observations clearly distinguished from externally supported claims?
- **Authenticity**: Does this sound like Home explaining something he understands, rather than an AI generating "human-sounding" academic prose?

If the writing is technically correct but could have been written by literally any student, it is not personalized enough.

### 13. Final Principle

Home-rify should not make academic writing **less academic** in order to make it human. Instead: **make the reasoning more visible.**

Humanity should come from specificity, grounded examples, intellectual honesty, personal perspective, genuine uncertainty, conceptual connections, and a recognizable way of thinking.

- **Target**: A real person's understanding expressed with academic discipline.
- **Anti-target**: Academic writing with casual words sprinkled on top.

---

## Output Format

For a short passage, provide the revised text directly. For longer or high-stakes writing, use:

```markdown
## Revision Notes

- [Key AI patterns removed + how reasoning/grounding was sharpened]

## Revised Text

[Full revision]
```

If a reflection lacks concrete personal context and inventing one would break academic integrity, flag the exact spot and ask Home for the real detail before finalizing.

## Related

- `.agent/skills/specialized-domains/writing/humanizer/SKILL.md` — Strips generic AI-writing patterns while preserving meaning and evidence.
- `.agent/protocols/references/writing_profile.md` — Home's personal voice samples, essay themes, and grounding cheat sheet.
- `.agent/protocols/references/learning_profile.md` — Home's cross-domain analogies and mental modeling preferences.
