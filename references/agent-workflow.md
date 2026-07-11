# Agent Workflow

## Purpose

This reference tells an AI coding agent how to work in Frappe without wasting time or damaging project state.

## Discovery Checklist

Run these checks from the workspace:

```bash
ls apps/ sites/ Procfile
```

If that fails because the workspace is inside an app:

```bash
ls ../../apps/ ../../sites/ ../../Procfile
```

Then inspect:

```bash
ls apps/
ls sites/
ls apps/<app>/<app>/
sed -n '1,220p' apps/<app>/<app>/hooks.py
```

Use `sites/common_site_config.json` and site folders to infer likely sites, then confirm with:

```bash
bench --site <site> list-apps
```

Do not stop at file names. Before editing, inspect the nearest working example:

```bash
sed -n '1,220p' apps/<app>/<app>/hooks.py
find apps/<app>/<app> -maxdepth 4 -name '*.json' -o -name '*.py' -o -name '*.js'
```

## Existing App Discipline

- Read the nearest matching DocType, controller, hook, page, or test before editing.
- Match naming style, import style, and module boundaries.
- Keep custom logic near the document it belongs to.
- Do not create a new app unless the user explicitly requested a new app.
- Do not move files or restructure modules unless the requested change requires it.

## Risk Checks Before Editing

Ask:

- Does this change affect a DocType schema?
- Does it need `bench --site <site> migrate`?
- Does it need fixture export?
- Does it bypass permissions?
- Does it run inside a request, background job, patch, or scheduled task?
- Does it modify submitted documents?
- Does it need a test site?

## Placement Decision Tree

Use this to decide where code belongs:

| Requirement | Best location |
| --- | --- |
| Validate or derive fields on one DocType | DocType controller |
| Add a button/action for one document | Whitelisted controller method plus client script |
| React to another app's DocType event | `hooks.py` `doc_events` handler |
| Scheduled recurring logic | Scheduler hook plus background-safe function |
| Long-running user action | `frappe.enqueue` and progress/realtime event if useful |
| Plain CRUD from external client | Built-in REST document API |
| Aggregated dashboard data | Module-level whitelisted method or service function |
| Portal data | `www/<page>.py` context with permission-aware queries |
| Desk form UX | DocType `.js`; never security-only logic |
| Reusable pure calculation | Utility module plus `UnitTestCase` |

## Site And State Rules

- If multiple sites exist, inspect `sites/` and confirm the app is installed with `bench --site <site> list-apps`.
- If changing DocType JSON, migration is part of the change.
- If changing fixtures, export and inspect the generated fixture diff.
- If changing hooks, workers or scheduler may need restart in real deployments.
- If changing cache behavior, define invalidation, not only the cache key.
- If changing realtime behavior, define the event name, room/user scope, and payload shape.

## Implementation Loop

1. Make the smallest coherent change.
2. Run formatter or tests only if the project already uses them or the change justifies them.
3. For schema changes, run `bench --site <site> migrate`.
4. For tests, prefer the narrowest command first.
5. If a command fails, read the traceback and fix the first real cause, not the last symptom.

## Review Stance

When reviewing Frappe code, prioritize:

- Permission leaks in APIs, reports, queries, and portal pages.
- Hooks that run too often or recursively save documents.
- `frappe.db.set_value` used where validation should run.
- Raw SQL that Query Builder can express.
- Missing migrations after DocType changes.
- Guest endpoints returning private fields.
- Tests running on a development site instead of a test site.

## Final Response Checklist

Report:

- Bench root and site used, if commands were run.
- Files changed.
- Migrations, fixtures, cache clear, worker restart, or build steps needed.
- Verification commands and result.
- Risks not verified because they need real site data, credentials, or production services.
