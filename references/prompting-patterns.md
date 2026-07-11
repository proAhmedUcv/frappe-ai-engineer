# Prompting Patterns For Frappe Agents

Use these prompts to help any AI coding agent understand Frappe faster and produce safer code.

## Universal Frappe Agent Prompt

```text
You are working in a Frappe Framework bench. First identify the bench root by checking for apps/, sites/, and Procfile. If the workspace is inside an app, check ../../apps, ../../sites, and ../../Procfile. Do not run bench discovery commands such as bench --version or which bench.

Before editing, identify the app, site, installed apps, relevant module, and existing patterns. Always pass --site <site> to bench commands. Never run bare bench migrate or bench run-tests.

For DocType changes, edit DocType JSON and let bench --site <site> migrate update generated files. Do not mkdir DocType folders manually.

Use Frappe APIs idiomatically: controllers for document behavior, hooks for cross-app events, built-in REST for CRUD, whitelisted methods for business actions, get_list for user-facing permission-aware queries, Query Builder for complex queries, and IntegrationTestCase for database-backed tests.

Finish with changed files, verification commands, and any migration or fixture steps.
```

## Existing App Feature Prompt

```text
Add this feature to the existing Frappe app: <feature>.

Read the current app structure, hooks.py, the relevant DocType/controller/client script, and nearby tests before editing. Preserve existing conventions. If the feature touches schema, update DocType JSON and run bench --site <site> migrate. Add or update focused tests when behavior changes.
```

## DocType Prompt

```text
Create or modify DocTypes for: <business model>.

Model the data with proper fieldtypes, Link fields, child tables where needed, naming rules, and role permissions. Do not add system fields such as owner, creation, modified, modified_by, docstatus, or name. Put business invariants in the controller, not only in client scripts. Run bench --site <site> migrate after schema changes.
```

## API Prompt

```text
Add an API for: <use case>.

Use built-in Frappe document APIs for CRUD. Only create @frappe.whitelist methods for business actions, aggregations, or UI-specific data. Put document-specific actions on the DocType controller. Add type hints, explicit HTTP methods, permission checks, and avoid allow_guest unless the data is truly public.
```

## Debugging Prompt

```text
Debug this Frappe error: <traceback or symptom>.

Reproduce the smallest failing path, read the first real traceback cause, determine whether the context is request, test, migration, patch, or background job, and check app installation, site, permissions, schema migration, and controller hooks. Fix the root cause and rerun the same command.
```

## Review Prompt

```text
Review this Frappe change for correctness.

Prioritize permission leaks, unsafe guest APIs, raw SQL where Query Builder works, set_value bypassing validations, recursive controller saves, missing migrate after DocType JSON changes, missing tests for behavior, and queries that ignore permissions in user-facing paths. Give findings with file and line references first.
```

## Portal Page Prompt

```text
Build or modify this Frappe portal page: <page>.

Use www/<page>.py for context and www/<page>.html for the Jinja template. Query only fields needed by the page. Use permission-aware queries unless the page is public by design. Keep server-side access checks authoritative; client-side hiding is not security.
```
