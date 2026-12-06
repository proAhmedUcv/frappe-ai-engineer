---
name: frappe-ai-engineer
description: Use for engineering work explicitly involving Frappe Framework, ERPNext, HRMS, Bench, DocTypes, Frappe hooks or controllers, Frappe APIs and permissions, migrations, Frappe tests, or Frappe Desk and portal frontends. Do not use for unrelated Python, JavaScript, API, or testing tasks.
---

# Frappe AI Engineer

An Agent Skill that supplies reusable Frappe engineering knowledge to coding agents. Frappe sites do not install it as an app or runtime dependency; the skill complements an agent's native tools and does not require MCP. Work may start in an app checkout, full or multi-app Bench, source tree, container, remote environment, or a planned app with no running site.

## Core workflow

1. Classify the request and scale the work to its scope and risk. A question or small local fix needs a focused answer or narrow inspection; a cross-module, security-sensitive, financial/stock, migration, operational, or explicit audit task needs acceptance criteria, impact analysis, and an evidence-backed plan.
2. Discover only context needed for that task. Locate repository/app/Bench roots from evidence, read applicable project instructions, preserve the existing Git state, and inspect the nearest relevant implementation and tests. Do not require a Bench or site for source-only work. Use the optional bundled discovery helper only when workspace ambiguity or repeated inspection warrants it; verify its findings against project source.
3. Identify actual framework and installed-app versions before relying on release-sensitive behavior. Separate declared targets, inspected source, documented behavior, runtime observations, and inference. See [`references/version-compatibility.md`](references/version-compatibility.md).
4. Trace relevant callers, DocTypes, controllers, hooks, permissions, workflows, APIs, reports, jobs, fixtures/patches, integrations, and UI surfaces in proportion to impact. Reuse existing behavior where it fits.
5. When a change needs an extension-mechanism choice, choose the least invasive option that owns the requirement, preserves current behavior, and is supported by target source. Load [`references/extension-points.md`](references/extension-points.md) for that decision.
6. Implement only the authorized scope. Verify the authoritative boundary with the narrowest meaningful checks, then report changes, evidence level, limitations, and pending operational steps.

For the adaptive discovery, requirements, and impact workflow, load [`references/agent-workflow.md`](references/agent-workflow.md). Do not turn its complex-task analysis into a checklist for every small change.

## Safety invariants

- Keep authorization and data integrity on the server. Whitelisting, authentication, client-side visibility, and row filtering are distinct controls.
- Prefer normal document methods when validation and lifecycle behavior matter. Treat direct database writes, permission bypasses, and lower-level queries as deliberate choices with explicit boundaries.
- Preserve unrelated work. A local code-change request does not itself authorize site or database changes.
- Before any site or operational action, apply [`references/operations-safety.md`](references/operations-safety.md). The policy is advisory and does not replace runtime permissions, isolation, or user authorization.
- Never expose credentials or infer a safe site from its name. Use an explicitly selected and authorized site for site-scoped commands; verify command syntax against the installed Bench when needed.

## Reference router

Load only the references relevant to the current task:

| Task | Read |
| --- | --- |
| Project discovery, requirements, impact, proportional workflow | [`agent-workflow.md`](references/agent-workflow.md) |
| Framework/app version, compatibility, source evidence | [`version-compatibility.md`](references/version-compatibility.md) |
| Frappe architecture concepts and framework boundaries | [`frappe-architecture.md`](references/frappe-architecture.md) |
| Choosing an extension mechanism | [`extension-points.md`](references/extension-points.md) |
| Creating an app | [`new-app.md`](references/new-app.md) |
| Working in an existing app | [`existing-app.md`](references/existing-app.md) |
| DocTypes, fields, naming, schema | [`doctypes.md`](references/doctypes.md) |
| Controllers and lifecycle | [`controllers.md`](references/controllers.md) |
| Hooks, fixtures, patches | [`hooks.md`](references/hooks.md) |
| Background and scheduled jobs | [`background-jobs.md`](references/background-jobs.md) |
| Whitelisted APIs and REST | [`api.md`](references/api.md) |
| ORM, queries, and transactions | [`database.md`](references/database.md) |
| Roles, document permissions, and public access | [`permissions.md`](references/permissions.md) |
| Tests | [`testing.md`](references/testing.md) |
| Debugging workflow | [`testing-debugging.md`](references/testing-debugging.md) |
| Bench commands and operational safety | [`bench-operations.md`](references/bench-operations.md), [`operations-safety.md`](references/operations-safety.md) |
| Site lifecycle and site-scoped commands | [`site-management.md`](references/site-management.md), [`operations-safety.md`](references/operations-safety.md) |
| Shared frontend principles | [`frontend.md`](references/frontend.md) |
| Desk scripts and forms | [`frontend-desk.md`](references/frontend-desk.md) |
| Portal pages and routing | [`frontend-portal.md`](references/frontend-portal.md) |
| Vue and frappe-ui | [`frontend-vue.md`](references/frontend-vue.md) |
| Realtime events | [`realtime.md`](references/realtime.md) |
| Caching | [`caching.md`](references/caching.md) |
| Prompting another agent | [`prompting-patterns.md`](references/prompting-patterns.md) |

## Version and evidence baseline

Primary targets are Frappe v15/v16 and independently assessed ERPNext/HRMS v15/v16. Frappe v14 is legacy best-effort; `develop` and future lines are experimental. Targets are not overall compatibility claims. The compatibility reference and its JSON record identify the limited pinned evidence and verification status. A source snapshot does not verify every patch release, app combination, runtime environment, or business workflow.

When a version is unknown, newer than the recorded snapshots, forked, or materially different, inspect the installed source and relevant app constraints; use official version-applicable documentation and source as needed. If reliable evidence is unavailable, state the uncertainty and avoid assuming the nearest documented behavior.

## Completion report

For implementation or review, report what changed or was found, files touched, exact checks and outcomes, evidence level, and unresolved risks or operational steps. Do not describe static review as runtime verification. For prompts, provide the reusable prompt and its replaceable inputs.
