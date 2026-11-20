---
name: briefing-live-database-schemas
description: Briefs itself on the current live schema before proposing SQL changes. Use when a request involves Supabase, PostgreSQL, MySQL, SQL Server, a database backend, an SQL query that changes data or schema, migrations, RPCs, RLS, grants, triggers, or database debugging where live state may differ from local files.
---

# Live Database Schema Briefing

## Purpose

Treat repository SQL, migrations, generated types, and documentation as evidence of the intended database state. They do not prove the currently deployed database state.

Use this workflow automatically whenever SQL could alter schema, data, permissions, policies, functions, triggers, or storage-related database configuration.

## 1. Classify access

- If a live database tool/MCP is available and authorized, inspect the affected objects with read-only operations before planning a modification.
- If no live connection is available, do not infer the live state. Inspect the relevant local context, then give the user focused, read-only introspection SQL to run in the correct database console and ask them to paste the output.
- Never request credentials, secret keys, or a full database dump. Ask only for the smallest object-level evidence needed.

## 2. Build the current-state briefing

Before supplying modifying SQL, establish and report:

- the intended database/project/environment, if known;
- the requested outcome and affected objects;
- the live object facts observed (with their source), separated from local repository evidence;
- dependent tables, functions/RPC signatures, constraints, indexes, triggers, RLS policies, grants, and calling code that could be affected;
- any mismatch, missing object, or uncertainty that prevents a safe change.

For Supabase/Postgres, preflight queries should target the specific schema objects and may inspect `information_schema`, `pg_catalog`, `pg_policies`, `pg_trigger`, and routine metadata as relevant. Include storage objects or Auth dependencies only when the requested change touches them.

## 3. Preflight gate

When live state has not been inspected:

1. Provide a compact, copyable **read-only preflight** query or query set.
2. State what each result will confirm.
3. Stop before drafting executable modifying SQL.
4. Resume only after the live output is available, or after the user explicitly chooses to proceed despite the uncertainty.

Read-only preflight is not optional merely because a local migration or an older schema export exists.

## 4. Reconcile and plan

Compare the live evidence with the local code and SQL artifacts.

- If they agree, explain the confirmed baseline in plain language.
- If they differ, identify the exact drift and its impact. Do not paper over it with generic `IF EXISTS` or broad `CASCADE` clauses.
- If a business rule is unresolved, ask for a decision before choosing a destructive or irreversible interpretation.

## 5. Supply the change only after the gate

Once the baseline is confirmed, provide:

- the smallest tailored SQL change, clearly labeled as modifying;
- transaction boundaries and preconditions where the database supports them;
- expected effects, security implications, and rollback/recovery notes when material;
- a narrow postflight **read-only** verification query;
- application-layer follow-ups, such as regenerated types or service/RPC call changes, if applicable.

Never claim a backend change is deployed or verified unless that was observed through an authorized live connection or confirmed by the user with postflight output.

## Response shape

Use this order:

1. **Current-state briefing** — observed live facts versus local evidence.
2. **Read-only preflight** — only if live facts are missing.
3. **Drift assessment and decision needed** — only when applicable.
4. **Modification SQL** — only after the preflight gate.
5. **Postflight verification** — always paired with modifying SQL.
