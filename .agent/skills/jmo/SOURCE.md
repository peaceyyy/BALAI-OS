# JMO skills in BALAI OS

Imported 2026-11-04 from [23jmo/jmo-skills](https://github.com/23jmo/jmo-skills)
at commit `6082bf2c472857d6cfda48995ab985b69345aac6` using Codex's skill-installer.
All six skill directories and their supporting files were initially imported.
The same-day consolidation retains only `animate`, `ste`, and `codex` as
standalone skills. Interview, better-ui, and Agentation are assimilated reference
material under `.agent/protocols/references/jmo/`, with no `SKILL.md` entrypoints
or separate imported workflow commands. No bundled application, MCP server,
external account, or CLI was installed or launched.

The remaining `SKILL.md` entrypoints and assimilated guides are BALAI
adaptations, not unchanged upstream copies.
Supporting UI/motion references, recipes, and upstream licenses remain imported
material. Update deliberately from a pinned revision and reapply the adaptation;
do not overwrite these entrypoints with a blind upstream sync.

| Location | Creator / source | License | BALAI owner / adaptation |
| --- | --- | --- | --- |
| `.agent/protocols/references/jmo/interview/` | Johnathan Mo, [23jmo/jmo-skills](https://github.com/23jmo/jmo-skills) | MIT | Impeccable Shape discovery; technical clarification reuses the same question techniques |
| `ste/` | Johnathan Mo | MIT | Existing communication policy and teaching boundaries |
| `codex/` | Johnathan Mo | MIT | `/codex`; explicit handoff authorization, Windows guidance, no recursive handoff or automatic checks |
| `.agent/protocols/references/jmo/better-ui/` | Jakub Krehel, [jakubkrehel/skills](https://github.com/jakubkrehel/skills), via JMO | MIT | Impeccable Polish; selectively loaded surface/icon/motion recipes, no separate verdict |
| `animate/` | Emil Kowalski, [emilkowalski/skills](https://github.com/emilkowalski/skills), via JMO | MIT | `/animate`; Impeccable direction and project tokens take precedence |
| `.agent/protocols/references/jmo/agentation/` | Benji Taylor, [benjitaylor/agentation](https://github.com/benjitaylor/agentation), via JMO | PolyForm Shield 1.0.0 | Optional feedback setup within Impeccable Live, preserving design acceptance and execution gates |

Each directory includes its applicable `LICENSE`. The root `LICENSE` covers
Johnathan Mo's material only. `UPSTREAM.json` preserves JMO's pinned revisions
for third-party material; it does not identify the BALAI adaptation revision.

Related skills named in upstream text, including `review-animations`,
`pick-ui-library`, and the `better-*` siblings, are not bundled. Use BALAI's
existing applicable guidance or explicitly select additional dependencies.

Full reusable content stays here under `.agent/`. Workflow entrypoints route
to it; any Codex discovery exports must contain pointers only. Impeccable owns
the design process, output format, and decisions. Imported references supplement
it only when relevant and never override project governance or explicit user
direction. Attribution appears at each reference-loading site.
