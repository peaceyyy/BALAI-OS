# JMO references assimilated into BALAI and Impeccable

Updated 2026-11-04. Canonical import and Impeccable consolidation are complete;
human review, command publishing, runtime verification, and consumer-project
sync remain pending. No tests, builds, linting, type checks, browser automation,
development servers, Agentation runtime, or secondary agents were run.

## Installed source and ownership

All six sources came from [23jmo/jmo-skills](https://github.com/23jmo/jmo-skills/tree/6082bf2c472857d6cfda48995ab985b69345aac6/skills).
Only `animate`, `ste`, and `codex` remain skills under `.agent/skills/jmo/`.
Interview, better-ui, and Agentation now live under
`.agent/protocols/references/jmo/`, with their guides, supporting files, and
licenses. Their skill entrypoints and the imported Better UI picker metadata
were removed. They are supporting material, not separate discoverable skills.
The pinned import revision is `6082bf2c472857d6cfda48995ab985b69345aac6`.
Attribution and adaptation details are in `.agent/skills/jmo/SOURCE.md`.

`.agent/` remains the only full BALAI source. No global skill bodies, Claude
marketplace plugins, duplicate Supabase connections, Neon/Stripe connections,
or consumer-project copies were installed. Existing unrelated worktree changes
were preserved.

## How to use the integration

Impeccable owns the design workflow, scope, output, and decisions. Project
requirements and design-governance still apply above it. Imported recipes are
loaded only when relevant; their preferred values never override the approved
Impeccable direction or existing design tokens. Do not run a second discovery,
polish report, or annotation workflow for the same task.

These named workflows can be requested in chat by asking the agent to use the
BALAI workflow; they do not require a visible command picker entry.

| Request | Canonical entrypoint | Relationship to existing BALAI tools |
| --- | --- | --- |
| Use BALAI `/impeccable-shape` to interview me about this feature | `.agent/workflows/impeccable-shape.md` | Uses Johnathan Mo's question techniques selectively, then produces the existing design brief |
| Use BALAI `/impeccable-polish` on this component | `.agent/workflows/impeccable-polish.md` | Uses Jakub Krehel's better-ui recipes for relevant surface/icon/motion details within one polish pass |
| Use BALAI `/impeccable-live` with Agentation feedback on this card | `.agent/workflows/impeccable-live.md` | Uses Benji Taylor's Agentation as an optional annotation source; preserves variant acceptance |
| Use BALAI `/animate` for this transition | `.agent/workflows/animate.md` | Focused motion implementation beneath Impeccable direction and project tokens |
| Use BALAI `/ste` to explain this | `.agent/workflows/ste.md` | Plain technical English; `/learn` keeps its teaching role |
| Use BALAI `/codex` for a read-only independent review of these files | `.agent/workflows/codex.md` | Explicit scoped handoff; ordinary work already in Codex stays in the current session |

`/better-ui` and `/agentation` no longer have standalone workflows.
`/codex-handoff` was renamed to `/codex`. No standalone imported interview
skill remains. The pre-existing `/interview` alias still routes to `/clarify`
for technical clarification; UI discovery uses Shape and reuses its brief.

For a full UI feature, `/impeccable-craft` coordinates discovery and build;
specialist references are pulled in only when the current task needs them.
It does not automatically run all six sources as sequential passes.

For future confusing technical explanations, the agent may load the STE skill
directly. Existing global communication rules and learning workflows remain
the authority; they were not replaced with a second writing system.

## Publish command discovery after review

The existing builder creates only thin pointers in the user's configured Codex
skill directory. It reads all canonical workflow files; it may update other
managed pointers and prune its own stale managed entries. It preserves
unmarked/manual entries, which may prevent a managed command from appearing.
Review any such collision before changing an existing personal skill.

After reviewing these instruction changes, authorize publishing separately from
verification, or run the following yourself from the BALAI repository:

```powershell
python .\scripts\build_codex_dispatchers.py . --dry-run
python .\scripts\build_codex_dispatchers.py .
```

These commands have not been run for this integration. They use the established
BALAI global dispatcher root, not a new skill-body export. New pointers should
be available on the next turn; restart Codex if discovery has not refreshed.
Shape is the UI interview route; existing clarification handles technical
blockers. The next approved builder run publishes only the three retained
new workflow pointers (`animate`, `ste`, `codex`) alongside existing workflows.
It can remove obsolete pointers only if they are recorded in its manifest and
carry its managed marker. Manually installed global copies are not deleted.

[Official skill documentation](https://learn.chatgpt.com/docs/build-skills)
also supports repository-local discovery under `.agents/skills`. This change
preserves BALAI's existing global pointer builder instead of introducing a
second discovery mechanism. Do not install the same skill bodies again with
`npx skills add` or a Claude marketplace plugin on top of this integration.

## Other agents and consuming projects

Antigravity and other agents reading the shared `.agent/` tree use the same
canonical workflows. Existing boot/sync tooling can carry the new files into
selected consumer projects after approval. Updating this source repository
does not update existing project copies automatically. Do not rerun bootstrap
against an existing customized project without reviewing its overwrite scope.

Claude Code's existing skill-sync tooling can export the three remaining skills
when explicitly requested. The assimilated reference directories travel with
the complete `.agent/` tree, not as three extra skills. Previously exported
global skill bodies, if any, require separately scoped cleanup; no global
directories were changed by this consolidation. Publishing is deferred and can
touch skills beyond this group. Do not also install the JMO Claude plugin,
which would create competing copies.

## Agentation and external services

Choose a target compatible app and manual-copy versus live MCP mode first.
Then prepare the app's dependency, development-only toolbar, and any MCP
configuration for review. Installing the guidance here does not enable either
mode. Keep browser and server endpoints consistent for live mode, and only
claim a working connection after an approved exact-annotation round trip.

Agentation's bundled material uses PolyForm Shield 1.0.0; the other imported
skills use their included MIT licenses. The repository's optional Supabase,
Neon, and Stripe Claude plugins are not skills and are outside this setup.

## Human review and remaining verification

Review the three remaining skill routes; the Shape, Polish, and Live reference
integration; the supporting Craft/general/critique/extract review gates; the
clarification and Sparks routing updates; the moved reference guides and their
licenses; and source attribution. No verification has been performed after
consolidation. Global publishing and consumer-project sync remain pending.

Required instruction before running verification:

> Human review approved; run verification.

Suggested approved scope: portable source-reference validation and instruction
review for routing, approval-gate preservation, license coverage, and missing
optional dependencies. Any behavior test that launches another agent requires
an explicit scoped request. Browser automation and E2E require separate approval.
Publishing pointers and copying to consumer projects are setup mutations, not
implied by a request for verification; authorize their intended scope as well.
