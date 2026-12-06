---
name: frappe-ai-engineer
description: Use when building, extending, debugging, reviewing, or planning Frappe Framework, ERPNext, or HRMS applications; when working with Bench, DocTypes, controllers, hooks, APIs, permissions, migrations, tests, or Frappe frontends; or when an agent needs project-aware Frappe engineering guidance.
---

# Frappe AI Engineer

An Agent Skill that supplies reusable Frappe engineering knowledge to coding agents. Frappe sites do not install it as an app or runtime dependency; the skill complements an agent's native tools and does not require MCP. Work may start in an app checkout, full or multi-app Bench, source tree, container, remote environment, or a planned app with no running site.

## Core workflow

1. Classify the request and scale the work to its scope and risk. A question or small local fix needs a focused answer or narrow inspection; a cross-module, security-sensitive, financial/stock, migration, operational, or explicit audit task needs acceptance criteria, impact analysis, and an evidence-backed plan.
2. Discover only context needed for that task. Locate repository/app/Bench roots from evidence, read applicable project instructions, preserve the existing Git state, and inspect the nearest relevant implementation and tests. Do not require a Bench or site for source-only work.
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
| Selecting configuration, metadata, hooks, controller or UI extension | [`extension-points.md`](references/extension-points.md) |
| New app/site or existing app | [`new-app.md`](references/new-app.md), [`existing-app.md`](references/existing-app.md) |
| DocTypes, fields, naming, schema | [`doctypes.md`](references/doctypes.md) |
| Controllers and lifecycle | [`controllers.md`](references/controllers.md) |
| Hooks, fixtures, patches, scheduled work | [`hooks.md`](references/hooks.md), [`background-jobs.md`](references/background-jobs.md) |
| APIs, ORM, transactions, permissions | [`api.md`](references/api.md), [`database.md`](references/database.md), [`permissions.md`](references/permissions.md) |
| Tests, debugging, Bench or site operations | [`testing.md`](references/testing.md), [`testing-debugging.md`](references/testing-debugging.md), [`bench-operations.md`](references/bench-operations.md), [`site-management.md`](references/site-management.md) |
| Desk, portal, Vue, realtime, cache | [`frontend.md`](references/frontend.md), then its relevant frontend reference; [`realtime.md`](references/realtime.md); [`caching.md`](references/caching.md) |
| Prompting another agent | [`prompting-patterns.md`](references/prompting-patterns.md) |

## Version and evidence baseline

Primary targets are Frappe v15/v16 and independently assessed ERPNext/HRMS v15/v16. Frappe v14 is legacy best-effort; `develop` and future lines are experimental. Targets are not overall compatibility claims. The compatibility reference and its JSON record identify the limited pinned evidence and verification status. A source snapshot does not verify every patch release, app combination, runtime environment, or business workflow.

When a version is unknown, newer than the recorded snapshots, forked, or materially different, inspect the installed source and relevant app constraints; use official version-applicable documentation and source as needed. If reliable evidence is unavailable, state the uncertainty and avoid assuming the nearest documented behavior.

## Completion report

For implementation or review, report what changed or was found, files touched, exact checks and outcomes, evidence level, and unresolved risks or operational steps. Do not describe static review as runtime verification. For prompts, provide the reusable prompt and its replaceable inputs.
