# Prompting Patterns For Frappe Agents

Use these prompts to help any AI coding agent understand Frappe faster and produce safer code.

## Universal Frappe Agent Prompt

```text
You are working in a Frappe Framework repository/bench. Inspect repository structure and existing instructions first. Read-only version and command inspection (including --version/help or executable paths) is permitted when useful.

Before editing, identify the app, version-sensitive impact, relevant module, and existing patterns. Use only an explicitly selected and authorized site for site operations. Follow references/operations-safety.md.

For DocTypes, distinguish standard source metadata from site-owned Custom DocTypes, Custom Fields, Property Setters, and fixtures. Migration synchronizes site state and may run patches; it does not create standard source scaffolding and is not automatic.

Use Frappe APIs idiomatically: controllers for document behavior, hooks for cross-app events, built-in REST for CRUD, whitelisted methods with explicit authorization, get_list for user-facing permission-aware queries, and Query Builder only after checking target-version security semantics. Use the installed version's test base classes and a verified isolated test site.

Finish with changed files, verification commands, and any migration or fixture steps.
```

## High-Precision Context Block

Paste this before a complex request:

```text
Frappe rules for this task:
- Check installed Bench help/source; use an explicit site target for site-scoped commands.
- Follow operations-safety.md; do not infer a safe site from its name.
- Read hooks.py and nearby DocType/controller/client/test files before editing.
- Put document-specific behavior in the controller.
- Put cross-app event handling in hooks.py.
- Use built-in REST APIs for CRUD.
- Use @frappe.whitelist only for business actions, aggregations, integrations, or UI-specific data.
- Use get_list for user-facing row-permission-aware data; `get_doc`, get_value, get_all, and Query Builder paths require their own authorization/field-scope review.
- Prefer Query Builder before raw SQL.
- Treat allow_guest=True, ignore_permissions=True, and public portal pages as security-sensitive.
- Use version-appropriate test bases and verify database-test isolation; per-test rollback is not guaranteed.
```

## Existing App Feature Prompt

```text
Add this feature to the existing Frappe app: <feature>.

Read the current app structure, version, hooks.py, the relevant DocType/controller/client script, and nearby tests before editing. Preserve existing conventions. For schema work, identify metadata ownership and state the migration/fixture steps; execute them only when authorized for an explicitly selected site. Add or update focused tests when behavior changes.
```

## DocType Prompt

```text
Create or modify DocTypes for: <business model>.

Model the data with proper fieldtypes, Link fields, child tables where needed, naming rules, and role permissions. Do not add system fields such as owner, creation, modified, modified_by, docstatus, or name. Put business invariants in the controller, not only in client scripts. Distinguish standard DocType source, custom metadata, and fixtures; migration requires explicit target and authorization.
```

## API Prompt

```text
Add an API for: <use case>.

Use built-in Frappe document APIs for CRUD. Only create @frappe.whitelist methods for business actions, aggregations, or UI-specific data. Whitelisting does not grant document/row/field access. Put document-specific actions on the DocType controller, validate and authorize inputs, constrain HTTP methods, and expose guest data only under an explicit server-side public policy.
```

## Debugging Prompt

```text
Debug this Frappe error: <traceback or symptom>.

Reproduce the smallest failing path in an authorized environment, read the first real traceback cause, identify request/test/migration/patch/job context, and check app installation, permissions, schema, and hooks. Determine whether a migration is required and obtain authorization before running it. Rerun only within the established scope.
```

## Review Prompt

```text
Review this Frappe change for correctness.

Prioritize permission leaks, unsafe guest APIs, unreviewed lower-level database writes, recursive controller saves, incorrect lifecycle/schema assumptions, missing tests, and queries without explicit authorization. Give findings with file and line references first.
```

## Portal Page Prompt

```text
Build or modify this Frappe portal page: <page>.

Use www/<page>.py for context and www/<page>.html for the Jinja template. Query only fields needed by the page. Use permission-aware queries unless the page is public by design. Keep server-side access checks authoritative; client-side hiding is not security.
```

## Permission-Sensitive Prompt

```text
Implement this permission-sensitive Frappe behavior: <behavior>.

Identify the roles, DocTypes, row-level constraints, and API/report/portal surfaces affected. Distinguish controller has_permission overrides from permission hooks and inspect target-version composition semantics. Use DocType permissions, row filtering, explicit API authorization, and field/publication checks as appropriate. Do not rely on client-side hiding. Add allowed/denied cases in an isolated test environment.
```

## Background Job Prompt

```text
Add background processing for: <job>.

Use frappe.enqueue for long-running work. Pass serializable arguments, define the queue, timeout, idempotency behavior, and failure handling. If users need progress, publish realtime events with a documented event name and scoped room/user. Add tests around the function logic separately from the queue runner.
```

## Migration And Fixture Prompt

```text
Make this metadata/schema change: <change>.

Update the appropriate standard DocType source, Custom Fields, Property Setters, fixtures, or patches using target-version conventions. Explain migration/fixture effects and required authorization. Do not run site operations without an explicit authorized target. Inspect generated diffs; do not treat export/import as read-only.
```

## Review Checklist Prompt

```text
Review this Frappe repository as an agent skill user.

Check whether the implementation follows Frappe conventions for DocTypes, controllers, hooks, APIs, database queries, permissions, background jobs, frontend surfaces, tests, and bench commands. Prioritize bugs and security risks over style. Give findings first with file/line references, then verification gaps.
```
