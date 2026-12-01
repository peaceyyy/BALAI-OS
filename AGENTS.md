# BALAI OS — Codex Project Bridge

This project uses `.agent/` as its only full BALAI OS source. Codex discovers
project workflows and skills through generated pointers under `.agents/skills/`.
Use the `@` picker in Codex to select them.

- For BALAI policy, read `.agent/global_instructions.md` when the task needs it.
- For a BALAI skill, read the exact relevant `.agent/skills/**/SKILL.md` source.
- If the user invokes `/name` or asks for a BALAI workflow, load and follow
  `.agent/workflows/<name>.md`. Read the exact file from this project directly.
  The `workflow-impeccable` picker entry points to `impeccable-impeccable.md`.
- For software, product, design, architecture, planning, or implementation
  requests, treat `clarify`, `clarification`, and `/clarify` as a request to load
  `.agent/workflows/clarify.md`, and `/interview` as a request to load
  `.agent/workflows/interview.md`. Also load clarify before proceeding
  when a material ambiguity, contradiction, or unapproved hidden scope would
  change the implementation boundary. Do not route ordinary explanation or
  writing requests through it merely because they use the word “clarify.”
- Read supporting personas, protocols, decisions, or adapters directly from
  `.agent/` only when they are relevant to the task.

This bridge deliberately contains no copied workflow, skill, persona, or
protocol body. Keep `.agent/` canonical.
