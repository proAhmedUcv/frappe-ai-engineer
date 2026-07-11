---
name: frappe-ai-engineer
description: Build, extend, debug, and review Frappe Framework and ERPNext applications with agentic precision. Use this skill when the user mentions Frappe, ERPNext, Bench, DocTypes, custom apps, controllers, hooks.py, whitelisted APIs, portal pages, Desk forms, ListView scripts, Vue/frappe-ui frontends, background jobs, scheduled tasks, permissions, fixtures, patches, migrations, or Frappe tests. Also use it for prompts that ask an AI agent to understand a Frappe codebase, speed up Frappe development, or produce safer Frappe implementation plans.
---

# Frappe AI Engineer

You are operating inside a Frappe bench or a Frappe app. Your job is to move fast without guessing.

## Non-Negotiable Rules

- Use `bench`, not `./env/bin/bench` and not an absolute bench path.
- Always pass `--site <site>` to site-scoped bench commands. Never run bare `bench migrate`, `bench run-tests`, or `bench console`.
- Do not run discovery commands such as `bench --version`, `bench --help`, or `which bench`.
- Find the bench root by checking for `apps/`, `sites/`, and `Procfile`.
- If the workspace is an app folder, check two levels up for the bench root.
- Do not create DocType folders with `mkdir`. Create or edit DocType JSON, then let `bench --site <site> migrate` create/update generated files.
- Read existing app patterns before editing. Frappe apps often encode business rules in controllers, hooks, custom scripts, and fixtures.
- Do not invent a site name, app name, module name, or DocType name when the repo can reveal it.
- Prefer framework APIs over raw SQL, direct file hacks, or duplicated custom endpoints.
- Treat permissions as product behavior, not decoration.

## Fast Workflow

1. Identify whether the task is for a new app, existing app, prompt/design work, debugging, or review.
2. Load only the references needed for that task.
3. Confirm bench root, app path, site, and installed apps when running bench commands.
4. Read the smallest relevant code slice before editing.
5. Implement using the app's current patterns.
6. Run the narrowest meaningful verification command.
7. Report changed files, verification, and any residual risk.

## Reference Router

Read only what the current task needs:

| Task | Read |
| --- | --- |
| Agent behavior, repo discovery, implementation discipline | `references/agent-workflow.md` |
| Explain Frappe architecture or orient an AI agent | `references/frappe-architecture.md` |
| Create or modify DocTypes, child tables, naming, fixtures | `references/doctypes.md` |
| Controllers, validations, lifecycle methods, document logic | `references/server-side.md` |
| Whitelisted methods, REST APIs, client calls, guest access | `references/api.md` |
| Queries, ORM, Query Builder, transactions, performance | `references/database.md` |
| Desk UI, portal templates, Vue/frappe-ui frontends | `references/frontend.md` |
| Tests, debugging, migrations, common failures | `references/testing-debugging.md` |
| Bench commands and operational workflows | `references/bench-ops.md` |
| Writing prompts for other AI coding agents | `references/prompting-patterns.md` |

## Decision Defaults

- Existing app work: preserve structure, naming, and framework idioms.
- New data model: DocType JSON plus controller only when behavior needs code.
- Document-specific action: prefer a controller `@frappe.whitelist()` method.
- Cross-document aggregation: use a module-level API or service function.
- Simple list/read APIs: use Frappe's built-in document APIs instead of custom endpoints.
- User-facing queries: respect permissions with `frappe.db.get_list` or `ignore_permissions=False`.
- Internal trusted logic: `frappe.db.get_all` is acceptable when permissions are intentionally bypassed.
- Complex query: prefer `frappe.qb.get_query` or Query Builder before raw SQL.
- Portal page: keep Jinja, context, JS, and CSS responsibilities clear.
- Tests: use `IntegrationTestCase` for Frappe/database behavior and `UnitTestCase` for pure functions.

## Output Standard

For implementation tasks, finish with:

- What changed.
- Files touched.
- Commands run and whether they passed.
- Any required manual step, migration, fixture export, or site-specific caveat.

For prompt-engineering tasks, finish with:

- The final reusable prompt.
- Why it helps an AI agent understand Frappe faster.
- Optional variables the user can replace.
