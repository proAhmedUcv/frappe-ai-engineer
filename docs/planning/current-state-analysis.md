# Current-State Analysis

**Audit date:** 2026-12-06
**Repository:** `proAhmedUcv/frappe-ai-engineer`
**Audited revision:** `1077ceb37938a4180b024217b92c4bd2f7222b66` (`master`, matching `origin/master`)
**Working tree:** clean before this audit
**Scope:** analysis and planning only. No existing skill/reference files, runtime site, or database were changed.

## Executive assessment

The project is a useful, clearly scoped Frappe engineering skill with a lightweight entry point, a topic router, and substantial task-specific references. Its strongest current choices are discovery before coding, reusing Frappe-native behavior, attention to permissions, explicit site selection for site-scoped Bench commands, and a broad backend/frontend/testing topic map.

It is not yet a version-aware engineering toolkit. The repository contains documentation only: one root skill, 22 reference Markdown files, a README, an MIT license, and a small `agents/openai.yaml` interface file. There is no project-discovery implementation, version support matrix, source-validation metadata, automated documentation checks, executable validation, install matrix, or agent evaluation corpus. Several operational and framework examples are materially incorrect or unsafe when followed literally.

The work should therefore begin with correctness and operational-safety repairs, followed by a read-only discovery contract and repeatable source/version validation. Splitting out more skills before evaluating these changes would add distribution and maintenance cost without evidence that it improves task outcomes.

## Repository inventory

| Area | Observed state | Evidence |
|---|---|---|
| Entry point | `SKILL.md` (93 lines): metadata, non-negotiable rules, task router, defaults, output expectations | [`SKILL.md`](../../SKILL.md) |
| User documentation | `README.md` (148 lines): install/use instructions, generic prompt fallback, coverage, philosophy | [`README.md`](../../README.md) |
| Platform metadata | `agents/openai.yaml` (3 lines): display name, description, default prompt | [`agents/openai.yaml`](../../agents/openai.yaml) |
| References | 22 files covering workflow, Frappe architecture, DocTypes, controllers, APIs, permissions, hooks, DB, jobs, cache, realtime, Desk, portal, Vue, Bench, sites, testing, debugging, and prompt patterns | [`references/`](../../references/) |
| License | MIT, copyright dated 2026 | [`LICENSE`](../../LICENSE) |
| Install/discovery | README links to GitHub and `npx skills add`; manual clone/copy guidance; no in-repo installer or platform-by-platform support verification | [`README.md` installation](../../README.md#installation) |
| Automation/evaluation | No project scripts, tests, fixtures, benchmark scenarios, CI workflow, or source-freshness checks present in the tracked tree | Repository inventory at audited revision |
| Git history | 26 commits, all dated 2026-07-11 in the local clone; mostly additive documentation, one major refactor; no release tags are present in the local clone | `git log --reverse --format='%h %cs %s'`; `git tag -l` |

The README describes the entry point as small and progressive-disclosure based, and most references are separated by task. However, prompt examples are duplicated in the README, core skill, and `prompting-patterns.md`; several concepts are repeated between `testing.md` and `testing-debugging.md`, and site/Bench guidance overlaps with the general workflow. These are maintainability opportunities, not evidence that modular references themselves are harmful.

## Cross-version evidence boundary

The skill does not declare supported Frappe or ERPNext versions. Its REST v2 guidance says v15+ in [`api.md`](../../references/api.md#built-in-document-apis-v2), while the remainder often describes behavior without a version boundary. Thus the documented feature floor is at least v15 for those examples, but the support promise is unstated.

For a concrete source check, this environment had Frappe `16.60.2`, branch `version-16`, commit `2df0425571ebbaed878eabc3edc5b7e7c3327ae0`. This is an audit cross-check only, not a version pinned by the project. Official release pages available during research showed Frappe `v16.63.1` (`042b589`), ERPNext `v16.62.0` (`76df2a3`), and HRMS `v16.60.2` (`81ab63c`). Version-sensitive claims should use pinned source from the declared support matrix rather than treating either local or latest as universal.

## Confirmed technical issues

These findings were checked against the repository and, where relevant, official Frappe v16 documentation or framework source. They identify incorrect guidance; they do not claim that a user followed it or that a production incident occurred.

| Severity | Finding | Evidence and impact |
|---|---|---|
| **High** | New-site examples set the Administrator password to the literal `admin`; instructions also recommend persisting the database root password in global bench configuration or pass it on a shell command line. | [`site-management.md`](../../references/site-management.md#creating-or-configuring-a-site) and [`bench-operations.md`](../../references/bench-operations.md#app-and-site-lifecycle). These are insecure defaults and expose secrets through shell history/process arguments or broaden their storage scope. Official Frappe CLI accepts secure interactive inputs; it does not require these sample values. |
| **High** | DocType guidance says migration creates the DocType folder structure after writing JSON. Standard DocType files are exported to the app when a standard DocType is created/saved in developer mode; migration synchronizes existing app metadata to a site. | [`SKILL.md`](../../SKILL.md#safety-invariants), [`doctypes.md`](../../references/doctypes.md#creating-a-doctype), and the [official Create a DocType tutorial](https://docs.frappe.io/framework/user/en/tutorial/create-a-doctype). The current instruction can leave an implementer attempting to write into a nonexistent folder and misstate the role of migration. |
| **High** | The controller lifecycle table gives a wrong order: `before_naming` follows `before_insert`; submit lists `on_submit` before `on_update`; it lists `after_save`, which is not a standard lifecycle call in the audited v16 `Document.run_post_save_methods`. | [`controllers.md`](../../references/controllers.md#document-lifecycle-hooks); [v16.60.2 `document.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py) and [`naming.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/naming.py). Hook ordering mistakes can produce incorrect side effects and tests. |
| **High** | The testing reference says each test method runs in a transaction that rolls back and needs no cleanup. Current Frappe docs describe commits at test-module boundaries (and other test-runner transaction behavior); the v16 integration test base commits setup test records and rolls back at class cleanup. | [`testing.md`](../../references/testing.md#test-organization-and-base-classes); [official database transaction docs](https://docs.frappe.io/framework/user/en/api/database); [v16.60.2 `integration_test_case.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/tests/classes/integration_test_case.py). Test isolation must be stated at the correct boundary. |
| **High** | A read-only database safety habit is contradicted by the write workflows: new-app and existing-app flows require enabling developer mode globally and running site migration as a routine completion step. | [`new-app.md`](../../references/new-app.md#3-build-the-feature), [`existing-app.md`](../../references/existing-app.md#3-make-scoped-local-changes), and [`bench-operations.md`](../../references/bench-operations.md#development-and-site-scoped-commands). Global configuration affects every site on that bench; migrate applies patches/schema work. These actions need explicit target, environment, and authorization gates. |
| **Medium** | `bench new-app` is constrained to a specific piped `printf` interaction, forbidding other input modes without a documented framework requirement. | [`new-app.md`](../../references/new-app.md#2-create-app-source) and [`bench-operations.md`](../../references/bench-operations.md#app-and-site-lifecycle). This is brittle shell guidance, couples to prompts/defaults, and is harder to safely adapt than using the installed command's supported interaction. |
| **Medium** | The multi-app behavior, optional flags, authentication, supported methods, permission checks, and exact REST v2 routes are presented as a stable API contract without a compatibility table or reference date. | [`api.md`](../../references/api.md#built-in-document-apis-v2). The v15+ floor is noted, but v15 and v16 differences are not scoped. This creates drift risk; it is not a claim that every listed route is invalid. |
| **Medium** | The generic custom API example calls `frappe.db.get_all` in a whitelisted method; the controller example mutates and saves a document without showing an authorization check. Separate prose warns about some permission hazards but does not make the examples safe-by-default. | [`api.md`](../../references/api.md#doctype-level-functions-module-root) and [`api.md`](../../references/api.md#doc-level-methods-on-a-specific-document). Frappe documentation states that whitelisting does not itself enforce document permission and that `frappe.get_doc` does not check read permission by default: [security best practices](https://docs.frappe.io/framework-git/security/security-best-practices). Examples can be copied without required guards. |
| **High** | The custom `Document.has_permission` example returns `True` for its own department condition and `False` for everything else. This replaces the normal permission decision, so matching the condition can grant access without the standard role/document checks. | [`permissions.md`](../../references/permissions.md#controller-override-example); [v16.60.2 `Document.has_permission`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py) delegates to Frappe permissions in the base implementation. A custom override needs explicit composition/authorization semantics and negative tests. |
| **Medium** | The generic lifecycle and process instructions present `bench set-config -g developer_mode 1` as the standard development action, but do not distinguish bench-wide vs site-level scope or warn that changing it affects other sites. | [`new-app.md`](../../references/new-app.md#3-build-the-feature) and [`bench-operations.md`](../../references/bench-operations.md#development-and-site-scoped-commands). Frappe documents site-specific developer-mode configuration as well as bench-level configuration: [Enable Developer Mode](https://docs.frappe.io/framework/user/en/guides/app-development/how-enable-developer-mode-in-frappe). |
| **Low** | The README says “any AI agent” while only documenting the common `SKILL.md` fallback and an OpenAI-specific metadata file; it contains no tested matrix for the named platforms. | [`README.md`](../../README.md#use-with-other-agent-products) and [`agents/openai.yaml`](../../agents/openai.yaml). The skill format is portable, but loading, discovery paths, metadata support, and invocation semantics are client-specific. |

## Sound patterns to preserve

- Require local discovery instead of guessing site, app, DocType, method, role, or queue names ([`SKILL.md`](../../SKILL.md#safety-invariants)).
- Prefer standard Frappe APIs, controllers, hooks, ORM, and Query Builder, and distinguish user-facing permission-aware reads from intentional bypasses ([`database.md`](../../references/database.md#reading-data), [`permissions.md`](../../references/permissions.md#bypassing-permissions)).
- Put authoritative invariants on the server and do not treat client-side hiding as security ([`frontend-desk.md`](../../references/frontend-desk.md), [`permissions.md`](../../references/permissions.md)).
- Use explicit `--site` for commands that operate on a particular site; discover and confirm the site before acting ([`agent-workflow.md`](../../references/agent-workflow.md#discover-the-project-without-assuming-its-shape)).
- Keep references routed by task instead of injecting every topic into every request ([`SKILL.md`](../../SKILL.md#reference-router)).

## Confirmed gaps vs unverified concerns

**Confirmed:** incorrect lifecycle ordering; inaccurate DocType scaffolding/migration description; misleading test transaction language; unsafe fixed-password/global-secret examples; no declared supported version range; no evaluation or automated validation code; no ERPNext business-process reference set; no platform support matrix.

**Potential risks, not demonstrated failures:** broad trigger description may cause over-activation; app-specific CLI behavior and frontend patterns may vary by release; reference examples may not have been executed on supported framework branches; arbitrary query examples might be copied into permission-sensitive APIs; and operational actions may be taken in production because environment distinction is absent. Trigger and task performance require agent evaluation rather than inference from prose.

## Audit limitations

The tracked source tree and complete local Git history available in this clone were inspected. No live website or runtime site was probed, no package installation was attempted, no protected account/credential access was used, and no test suite or database operation was run. Current third-party repository branch state is time-dependent; the competitive analysis records inspected snapshots and marks maintainer-only claims as such.
