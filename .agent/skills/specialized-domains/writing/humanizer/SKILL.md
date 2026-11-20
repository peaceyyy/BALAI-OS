---
name: humanizer
description: Improves text that sounds AI-generated or overly generic while preserving meaning, evidence, formatting, and the author's voice. Use when the user asks to humanize, de-AI, naturalize, or make prose sound less formulaic.
---

# Humanizer

Use this as a tool-neutral writing-editing skill. It does not require a
particular runtime, model, connector, or file-editing tool.

## Preserve First

- Keep the original claims, caveats, citations, links, numbers, equations, and
  required formatting unless the user asks to change them.
- Match the author's supplied writing sample when one exists. Do not replace a
  plain voice with a more polished but less personal one.
- Treat domain terminology as intentional. Simplify inflated phrasing, not
  necessary technical precision.
- Do not promise to evade AI detection. The goal is clearer, more natural
  writing that remains truthful and attributable.

## Process

1. Read the whole passage and identify its purpose, audience, and tone.
2. If the user supplies a voice sample, note its sentence rhythm, vocabulary,
   transitions, punctuation, and level of directness.
3. Flag only patterns that make this specific passage flatter, more inflated,
   less precise, or less human. Do not mechanically remove every pattern.
4. Rewrite each affected sentence while preserving its concrete content.
5. Compare the result with the source for lost facts, altered confidence, or
   changes to citations and formatting.

## Patterns To Improve

Look for these patterns when they are actually weakening the text:

- Inflated claims about significance, legacy, transformation, or broad trends.
- Promotional wording, vague praise, unsupported superlatives, or weasel words.
- Surface-level analysis that substitutes a present-participle explanation for
  a concrete mechanism or example.
- Repeated stock vocabulary such as `delve`, `landscape`, `tapestry`,
  `multifaceted`, `robust`, `seamless`, or `underscores`.
- Formulaic contrast frames such as `not merely X, but Y`, especially when the
  contrast adds no information.
- Synonym cycling for the same noun, forced three-part lists, false ranges, or
  hedged generalities.
- Excessive passive voice, subjectless fragments, em dashes, bold emphasis,
  vertical micro-headings, title-case headings, emojis, and decorative quotes.
- Meta commentary about collaboration, knowledge cutoffs, or the writing task
  when it distracts from the user's actual content.
- Generic conclusions, motivational punchlines, or announcements of what the
  text is about to do.

## What To Keep

Do not flag these merely because they can occur in generated prose:

- A precise technical term, a necessary caveat, a legitimate passive sentence,
  or a short transition that improves comprehension.
- A list whose items are genuinely distinct.
- A heading or emphasis that serves an established document style.
- Personal quirks, regional phrasing, directness, or an informal register when
  they belong to the author.

## Output

For a short request, provide the revised text directly. For longer or
high-stakes text, use this compact structure:

```markdown
## Editing Notes

- [Only the patterns that materially affected the passage]

## Revised Text

[Full revision]
```

If a voice sample is missing but voice matching matters, ask for one before
performing a strong stylistic rewrite.

## Attribution

This portable adaptation was derived from the MIT-licensed `humanizer` skill
by Siqi Chen. See `LICENSE` in this directory.
