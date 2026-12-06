# Adaptive Engineering Workflow

Use this reference to choose a proportionate path through unfamiliar Frappe projects. Keep the task's requested scope and authorization in view. Apply [`operations-safety.md`](operations-safety.md) before operational actions.

## Scale the workflow to the request

| Request type | Proportionate path |
| --- | --- |
| Technical question or explanation | Answer directly from relevant source/docs; inspect the project only when its version or local behavior changes the answer. State evidence and uncertainty. |
| Small UI/content change or narrow bug | Read repository instructions and Git state, inspect the relevant component/function plus its nearest test or caller, make the focused edit, and run the narrow check that can catch the likely regression. |
| Existing feature change or new app feature | Define the expected behavior and acceptance checks, inspect its owner and nearby patterns, trace directly affected callers and contracts, choose an extension point, implement, and verify. |
| New application | Confirm app purpose, dependencies, naming and deployment context. Create only the requested source until site creation/install/migration is explicitly in scope. |
| Cross-module, security-sensitive, financial/stock, HR, or integration change | Write concise acceptance criteria and non-goals; map affected records, lifecycle, permissions, workflows, APIs, reports, transactions, retries, UI, and migration/fixture effects; resolve business decisions before coding where they change behavior. |
| Migration, site operation, production change, or explicit audit | Establish exact target, environment, preconditions, expected effects, authorization, and recovery/verification path. Separate review/planning from execution. Follow the canonical operation classes. |

A full requirements document, repository-wide scan, design checkpoint, or formal gap analysis is for complex or explicitly requested work. Small tasks use the smallest sufficient inspection and verification.

## Discover the project without assuming its shape

Start from the current directory and find relevant repository instructions and state. Use structure and tracked files as evidence; do not assume the current directory is a Bench or that every Frappe project has a local site.

```bash
pwd
git rev-parse --show-toplevel
git status --short --branch
```

Then follow the context that exists:

For a large or ambiguous workspace, the optional `scripts/discover_project.py` helper can summarize bounded source and Git evidence as JSON. Resolve it inside the installed skill package, not the target project. Skip it for simple tasks, and use normal repository tools if it is unavailable. It never establishes site installation or runtime versions; verify findings against the actual project. Site directory names are omitted unless the task explicitly calls for them and the helper is run with `--include-site-identifiers`; this still reads no configuration values. The maintainer-only `scripts/validate_skill.py` is not part of normal Frappe task workflows.

- **App repository:** inspect app metadata and conventions, `hooks.py`, modules, DocType source/controllers, exported Custom Fields and Property Setters, fixtures, patches, workflows, tests, frontend entry points, and development-tool manifests as relevant. Source-only work can proceed without a Bench.
- **Full or multi-app Bench:** identify its root from `apps/`, `sites/`, and Bench files; inspect relevant app source checkouts, revisions, and dependency declarations. Query installed apps only for a site the user selected and authorized; otherwise site membership remains unknown.
- **Standalone Frappe source:** inspect the target source revision and tests; distinguish framework development from custom-app integration.
- **Container, managed, or remote environment:** use only accessible manifests, image/build metadata, and authorized runtime reports. Treat inaccessible host or site details as unknown.
- **Newly planned app:** clarify intended app boundaries and dependencies; do not fabricate an existing repository, site, or installed app.

Read the nearest `AGENTS.md` or equivalent and preserve staged, unstaged, and untracked work. Inspect only relevant paths first; expand the scan when dependencies show that more surfaces are affected. Never print site configuration values, credentials, API keys, or environment secrets. Do not select or probe sites by directory name. Site inspection is optional and requires an explicitly selected, authorized target under [`operations-safety.md`](operations-safety.md).

## Establish version and evidence

Identify Frappe and each relevant app independently. Use runtime-reported versions only when the target environment is authorized and accessible; use pinned source revisions or package metadata for source-only work. A declared dependency is a constraint, not proof of the version running on a site. A branch label such as `version-16` is not an exact source revision.

For a version-sensitive decision, record the evidence level: official documented contract, source-inspected behavior with tag/commit and file, runtime observation with environment, or inference. Check app constraints and source separately for ERPNext and HRMS. Unknown, newer, forked, or mixed-version environments route to local source inspection; if evidence is inaccessible, qualify or defer the claim. Do not require network access when local source and project conventions answer the question. See [`version-compatibility.md`](version-compatibility.md).

## Define requirements and impact

For small work, state the expected result in one sentence and identify the narrowest observable check. For larger work, make explicit:

- Current behavior and desired behavior.
- Acceptance criteria, non-goals, and user/data constraints.
- Affected DocTypes and relationships, controllers/lifecycle, hooks, permissions/workflows, APIs and callers, reports/queries, background jobs, integrations, UI, fixtures/patches, and supported versions—as applicable.
- Existing implementation to reuse, assumptions that need validation, unresolved business decisions, and likely compatibility or migration consequences.

Trace the surfaces that can actually reach the changed behavior; do not require exhaustive scans of unrelated modules. For ERPNext financial/stock or HRMS behavior, verify the business process in the relevant installed-app version rather than extrapolating from generic Frappe patterns.

## Choose, implement, verify

Use the existing app convention and the least invasive native extension point that enforces the requirement at its authoritative boundary. Review version, security, interaction with other apps, upgrade impact, and testability. Load [`extension-points.md`](extension-points.md) when choosing among configuration, metadata customization, scripts, hooks/events, class extensions/overrides, controllers, or new modules.

Implement within the user's stated authorization. Ordinary reversible local code changes do not need redundant approval. Schema design does not authorize a site migration or fixture operation; site, Bench-wide, deployment, and destructive actions follow the specific boundaries in [`operations-safety.md`](operations-safety.md).

Choose verification by risk and behavior: static checks for source/metadata, focused unit tests for pure logic, database-backed integration tests for lifecycle/permissions/data behavior in verified isolated infrastructure, and UI/API contract checks where those are the governing boundary. If the environment is unavailable, document the exact runtime check still needed. Never describe unexecuted examples as tests or static inspection as runtime verification.

## Report evidence and limitations

Report changed or reviewed files, checks actually run and their results, source/runtime evidence level, unresolved assumptions, and migration/fixture/site/deployment steps that remain. Preserve the distinction between confirmed findings, potential risks, and proposed improvements.
