# Discovery interview reference

Adapted from **Johnathan Mo**, [23jmo/jmo-skills](https://github.com/23jmo/jmo-skills).
MIT; see `LICENSE`. This is supporting reference material, not a separate skill
or command. `.agent/workflows/impeccable-shape.md` owns UI/design discovery and
takes precedence over this guide. `.agent/workflows/clarify.md` can reuse these
question techniques for explicitly requested technical specifications.

Read existing project context first. Ask about consequential gaps in behavior,
technical boundaries, UI, failure cases, constraints, and tradeoffs. Avoid asking
the user to repeat decisions already present in the project.

Use the current agent's native question tool or chat. Ask one to three useful
questions at a time and recommend an option where evidence supports one.
Continue until the requested specification has enough agreed detail; do not
continue indefinitely or turn a small blocker into a full project interview.

Use the owning workflow's output and stopping rules. Shape produces its existing
design brief under `docs/briefs/`, not an additional specification. Ordinary
clarification can stay in chat; only an explicitly requested technical spec
uses the project's established specification location (in this repository,
`docs/specs/<topic>-spec.md`). Do not introduce `.plans/` or duplicate an existing
brief/spec. State remaining unknowns instead of inventing agreement. Discovery
does not authorize implementation, delegation, or execution.
