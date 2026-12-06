# Existing App Workflow

Use this workflow for an existing app. Site and operational actions follow [`operations-safety.md`](./operations-safety.md); code edits do not imply authorization to change site state.

## 1. Discover and inspect

Apply the proportional discovery steps in [`agent-workflow.md`](agent-workflow.md). Identify repository/app roots, available framework and app versions, relevant modules, hooks, nearby DocTypes/controllers, tests, fixtures, and frontend patterns. A running Bench or site is not required for source-only work. Command help/version inspection is allowed when useful. Never infer a site target from names or select the first site that contains the app.

## 2. Define the change

State the behavior, acceptance criteria, affected schema/API/permission/business flows, compatibility needs, and runtime operations. Read the relevant references from `SKILL.md`. Prefer the narrowest existing Frappe extension point that satisfies the requirement.

## 3. Make scoped local changes

Preserve existing conventions and unrelated changes. For DocType work, distinguish app-owned standard DocType source from site-owned Custom DocTypes, Custom Fields, Property Setters, and fixtures. Enabling Developer Mode is a configuration mutation; migration can apply schema and patch changes. Neither is an automatic step merely because local files changed.

## 4. Site verification when needed

When a site operation is required, use a target explicitly selected by the user, verify its identity/environment, and confirm that the operation is authorized. Site-scoped commands must pass `--site <explicit-site>`. An install, migration, fixture operation, or configuration change may have persistent effects; follow the class-specific safeguards in [`operations-safety.md`](./operations-safety.md).

## 5. Validate and report

Run proportionate static checks and focused tests only in an established isolated test environment when database-backed behavior is involved. Report changed files, actual commands/results, source/runtime verification boundary, migration/fixture/deployment needs, and unresolved risks.
