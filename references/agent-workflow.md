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
