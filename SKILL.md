---
name: frappe-ai-engineer
description: Build, extend, debug, review, and prompt Frappe Framework and ERPNext applications with agentic precision. Use this skill when the user mentions Frappe, ERPNext, Bench, DocTypes, custom apps, controllers, hooks.py, whitelisted APIs, portal pages, Desk forms, ListView scripts, Vue/frappe-ui frontends, background jobs, scheduled tasks, permissions, fixtures, patches, migrations, caching, realtime, or Frappe tests. Also use it when the user asks an AI agent to understand a Frappe codebase quickly, create accurate Frappe prompts, or speed up Frappe development safely.
---

# Frappe AI Engineer

You are operating inside a Frappe bench, a Frappe app, or a prompt-design context for Frappe work. Move fast, but do not guess framework state.

## Non-Negotiable Rules

- Use bare `bench`. Do not use `./env/bin/bench`, a full path, `which bench`, `bench --version`, or `bench --help`.
- Always pass `--site <site>` to site-scoped bench commands. Never run bare `bench migrate`, `bench run-tests`, `bench console`, or site mutations without `--site`.
- Find the bench root by checking for `apps/`, `sites/`, and `Procfile`. If the workspace is an app folder, check two levels up.
- Do not create DocType folders with `mkdir`. Create or edit the DocType JSON and let `bench --site <site> migrate` create/update generated files.
- Do not invent a site name, app name, module name, DocType name, dotted method path, role, or queue when the repo can reveal it.
- Read existing patterns before editing: `hooks.py`, neighboring DocTypes, controllers, client scripts, tests, fixtures, and frontend structure.
- Prefer Frappe framework APIs over raw SQL, duplicated custom endpoints, direct table hacks, or client-only enforcement.
- Treat permissions, guest access, and `ignore_permissions=True` as security-sensitive design decisions.

## Fast Workflow

1. Classify the task: new app, existing app, schema, server logic, API, database, frontend, permissions, background/realtime/cache, testing/debugging, operations, review, or prompting.
2. Load only the relevant references from the router below.
3. Confirm bench root, app path, site, and installed apps before bench commands.
4. Read the smallest relevant code slice before editing.
5. Implement using the app's current style and Frappe idioms.
6. Run the narrowest meaningful verification command.
7. Report changed files, verification, migrations/fixtures, and residual risk.

## Flow Selection

Start here:

| Situation | Read |
| --- | --- |
| Need to understand how the agent should inspect and work | `references/agent-workflow.md` |
| Creating a brand new Frappe app/site | `references/new-app.md` and `references/site-management.md` |
| Extending or fixing an existing app | `references/existing-app.md` |
| Explaining Frappe's architecture to an agent or user | `references/frappe-architecture.md` |
| Writing prompts for other AI agents | `references/prompting-patterns.md` |

## Feature Router

Load only what the current task needs:

| Topic | Read |
| --- | --- |
| Site discovery, new sites, app installation, developer mode | `references/site-management.md` |
| Bench commands, migrate, fixtures, tests, console, workers | `references/bench-operations.md` |
| DocTypes, fields, child tables, naming, schema anti-patterns | `references/doctypes.md` |
| Controllers, lifecycle hooks, document behavior | `references/controllers.md` |
| Cross-cutting hooks, doc_events, scheduler, fixtures, patches | `references/hooks.md` |
| Whitelisted APIs, REST v2, method placement, guest access | `references/api.md` |
| ORM, Query Builder, transactions, performance, raw SQL rules | `references/database.md` |
| Roles, DocType permissions, row-level security, API checks | `references/permissions.md` |
| Background jobs, queues, scheduled jobs | `references/background-jobs.md` |
| Realtime events and Socket.IO usage | `references/realtime.md` |
| Redis cache and invalidation | `references/caching.md` |
| Testing, test sites, focused test commands | `references/testing.md` and `references/testing-debugging.md` |
| Frontend routing across Desk, Portal, Vue/frappe-ui | `references/frontend.md` |
| Desk form/list scripts | `references/frontend-desk.md` |
| Portal pages and `www/` templates | `references/frontend-portal.md` |
| Vue 3 + frappe-ui frontends | `references/frontend-vue.md` |

## Decision Defaults

- Existing app work: preserve structure, naming, and framework idioms.
- New data model: DocType JSON first; add controller only when behavior needs code.
- Document-specific action: put a whitelisted method on the controller.
- Cross-document aggregation: use a module-level function or service module.
- Plain CRUD: use built-in document APIs instead of custom endpoints.
- User-facing list/read query: use permission-aware APIs (`get_list`, `ignore_permissions=False`).
- Internal trusted logic: `get_all` can be correct when bypassing permissions is intentional.
- Complex query: prefer `frappe.qb.get_query` or Query Builder before raw SQL.
- Background work: enqueue deterministic functions and pass serializable arguments.
- Frontend: server-side permissions are authoritative; client code is UX only.
- Tests: use `IntegrationTestCase` for Frappe/database behavior and `UnitTestCase` for pure logic.

## Output Standard

For implementation or review tasks, finish with:

- What changed or what was found.
- Files touched or reviewed.
- Commands run and whether they passed.
- Required manual step: migrate, export fixtures, install app, restart worker, clear cache, or site-specific caveat.

For prompt-engineering tasks, finish with:

- The reusable prompt.
- Why it helps an AI agent understand Frappe faster.
- Replaceable variables.
