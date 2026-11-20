# Agentation visual feedback setup reference

Adapted from **Benji Taylor**, [benjitaylor/agentation](https://github.com/benjitaylor/agentation),
via [23jmo/jmo-skills](https://github.com/23jmo/jmo-skills). Distributed under
the included PolyForm Shield 1.0.0 `LICENSE`.

Used by `.agent/workflows/impeccable-live.md` when element annotations or live
feedback are requested. This is an optional setup reference, not a separately
discoverable skill or command. Impeccable owns the design decision, variant
selection, and acceptance process. Agentation supplies feedback; it never
authorizes a source change or replaces explicit variant acceptance.

## BALAI integration and execution boundaries

This is project-specific setup guidance. Keeping this reference in BALAI does not
install the application package, register MCP, launch a server, or establish
live feedback. Work in an explicitly selected compatible app, not the BALAI
workflow repository merely because the reference lives here.

Load `.agent/skills/ui-ux-design/design-governance/SKILL.md` for UI changes.
Inspect the app and establish manual-copy versus live-MCP mode before setup.
Use the active runtime's native MCP configuration; do not run Claude-specific
commands inside Codex. Confirm current package documentation when implementing
the app integration, and preserve the existing lockfile and client boundaries.

Prepare dependency/configuration/source edits for review. After those edits,
stop and present the files. Do not install application dependencies, start
services, run diagnostics, or exercise annotations until the user authorizes
the corresponding execution. "Human review approved; run verification" opens
the verification gate; browser automation/E2E still needs separate approval.
Only execute each step below within that authorization. Otherwise report
"setup prepared; connection not verified" and the remaining manual checks.

The bundled Agentation skill is under its included PolyForm Shield 1.0.0
license, not the repository's MIT license. Preserve that license when copying.

Set up the toolbar and, when requested, connect it to the user's coding agent.
A visible toolbar and a healthy MCP server do not prove that browser feedback
reaches the agent. Verify that final step before calling setup complete.

## Steps

1. **Inspect the project**
   - Read the project's instructions and detect its package manager.
   - Look for `agentation` and an existing `<Agentation>` mount before installing.
   - If already mounted, inspect its `endpoint` and current MCP setup. Do not
     exit just because the component exists, and do not add a duplicate mount.
   - Install `agentation` if missing, using the existing lockfile's package manager.

2. **Choose the connection mode from the request**
   - For MCP or live agent feedback, use the same HTTP server URL as the agent.
     The default local server is `http://localhost:4747`; preserve an existing
     custom port or proxy URL. Never assume the browser and agent use the same
     machine when the project is remote.
   - For manual copy/paste only, omit `endpoint` and explain that feedback remains
     in this browser. Do not silently enable a server connection.
   - If the intended mode is unclear, ask one brief question while inspecting
     the existing project. Keep working on independent setup checks.

3. **Add or update the component**

   For a Next.js App Router project, render in the root layout's body after
   children. For Pages Router, render after `Component` in `pages/_app`.
   Preserve any existing callbacks and options.

   ```tsx
   import { Agentation } from "agentation";

   // Use the actual server URL selected above for MCP sync:
   {process.env.NODE_ENV === "development" && (
     <Agentation endpoint="http://localhost:4747" />
   )}
   ```

   The package provides its own client boundary. Keep the application's root
   layout server-rendered unless the project has another reason to change it.

4. **Configure the agent when MCP was requested**
   - Use the project's existing MCP client and configuration conventions.
   - The launch command must include the `server` subcommand:
     `npx -y agentation-mcp server`.
   - For supported agents, `npx add-mcp "npx -y agentation-mcp server"` is one
     setup option. For Claude Code, use
     `claude mcp add agentation -- npx -y agentation-mcp server` or the init wizard.
   - Apply the same custom port to the server command and component endpoint.
   - Restart or reconnect the agent when its configuration requires it. Do not
     create a second HTTP server on a port already owned by the working server.

5. **Verify the complete connection only after approval**
   - Run `npx agentation-mcp doctor` for service diagnostics. For a custom URL,
     use `doctor --http-url <url>` when supported by the installed version.
   - Open the app and create one clearly identified test annotation through the
     toolbar. Read it with `agentation_get_all_pending` or session-scoped tools.
   - Check the exact test comment and page, not just a nonzero count or health
     response. Leave unrelated annotations alone.
   - If annotations are empty, check the component endpoint, browser network
     failures/CORS, and whether the agent and browser point to the same server.
   - If browser or MCP tools are unavailable, say exactly which part remains
     unverified and give the user this final check. Do not claim live sync works.

## Notes

- The development guard prevents the toolbar from appearing in production.
- Agentation requires React 18 or newer.
- Installing the toolbar does not install, configure or connect an MCP server.
- Manual copy mode is supported and does not need a running server.
