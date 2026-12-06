# Gap Analysis

**Audit date:** 2026-12-06
**Evidence baseline:** repository revision `1077ceb`; Frappe v16 source cross-check `16.60.2` / `2df0425`; official v16 release references are listed in [competitive analysis](competitive-analysis.md).

**Phase 0 status:** approved target policy and the disposition of confirmed P0 findings are recorded in [`../implementation/phase-0-correctness-and-safety-report.md`](../implementation/phase-0-correctness-and-safety-report.md). This does not close P1/P2 capability gaps or establish runtime compatibility.

## Rating model

- **Classification:** Confirmed issue = directly demonstrated in the audited repository/source; Potential risk = plausible failure or usability problem that needs task/agent testing; Optional improvement = useful capability not required for a correct baseline.
- **Severity:** High = could cause data loss, security exposure, wrong business behavior, or unsafe production action; Medium = likely task failure, compatibility ambiguity, or material maintenance cost; Low = mostly discoverability or efficiency impact.
- **Priority:** P0 = correct unsafe/incorrect guidance before broader distribution; P1 = needed for a credible version-aware core; P2 = extend after core evidence. **Effort** is a planning estimate (S/M/L), not a commitment.

## Findings

| Area | Classification | Severity / priority | Impact | Effort | Supporting evidence |
|---|---|---:|---|---:|---|
| Project and environment discovery | Confirmed issue | Medium / P1 | Shell-only discovery tells the agent to infer a likely site from names and probe candidates; there is no deterministic, redacted inventory of repo root, bench, apps, installed versions, or test tooling. | M | [`agent-workflow.md`](../../references/agent-workflow.md#discover-the-project-without-assuming-its-shape), [`site-management.md`](../../references/site-management.md#discovering-and-selecting-a-site) |
| Version-aware development | Confirmed issue | High / P0 | No supported Frappe/ERPNext range, no feature/version matrix, no source provenance or review date. REST v2 is cited as v15+ while other advice is unqualified. | M | [`SKILL.md`](../../SKILL.md#core-workflow), [`api.md`](../../references/api.md#built-in-document-apis-v2) |
| Requirements engineering | Confirmed issue | Medium / P1 | Workflow has task classification and risk questions, but no explicit acceptance criteria, non-goals, ambiguity handling, stakeholder/data constraints, or change-plan checkpoint. | S | [`agent-workflow.md`](../../references/agent-workflow.md#define-requirements-and-impact) |
| Existing implementation and impact analysis | Confirmed issue | Medium / P1 | “Read nearest example” is useful but there is no required impact map across callers, hooks, fixtures, workflows, API contracts, reports, permissions, assets, or installed apps. | M | [`SKILL.md`](../../SKILL.md#core-workflow), [`existing-app.md`](../../references/existing-app.md#2-define-the-change) |
| DocTypes and schema | Confirmed issue | High / P0 | DocType scaffolding/migration lifecycle is misstated; schema/data migration design, patch ordering/idempotence/recovery, and backward compatibility are not made explicit. | M | [`doctypes.md`](../../references/doctypes.md#creating-a-doctype), [official DocType creation](https://docs.frappe.io/framework/user/en/tutorial/create-a-doctype), [database migrations](https://docs.frappe.io/framework/user/en/database-migrations) |
| Controllers and hooks | Confirmed issue | High / P0 | Lifecycle callback order is wrong, including submit order and a non-standard `after_save` entry; examples could drive incorrect behavior and test assumptions. | S | [`controllers.md`](../../references/controllers.md#document-lifecycle-hooks), [Frappe v16 source](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py) |
| API security and permissions | Confirmed issue | High / P0 | Documentation recognizes permission concepts but examples are not secure-by-default: `get_all` is used in a whitelisted API, a mutating controller method lacks an explicit permission check, and the `Document.has_permission` override can grant access without standard permission checks. `frappe.get_doc` is not a read authorization check. | M | [`api.md`](../../references/api.md#doc-level-methods-on-a-specific-document), [`permissions.md`](../../references/permissions.md#controller-override-example), [`database.md`](../../references/database.md#reading-data), [official security practices](https://docs.frappe.io/framework-git/security/security-best-practices) |
| Permission-query coverage | Potential risk | Medium / P1 | The permission section says pair `permission_query_conditions` with `has_permission`, but does not clearly distinguish list filtering, document checks, `get_query(ignore_permissions=...)`, resource API, report, link search, portal, and guest paths. | M | [`permissions.md`](../../references/permissions.md), [`database.md`](../../references/database.md) |
| ERPNext business processes | Confirmed issue | High / P1 | Skill covers Frappe framework features but has no grounded ERPNext workflow guidance for accounting/GL, stock ledgers, selling/buying, HRMS, submitted/cancel/amend flows, precision, or company context. | L | Repository inventory; only generic `Sales Order` / `Stock Entry` query examples appear in references. Official [ERPNext](https://github.com/frappe/erpnext) and [HRMS](https://github.com/frappe/hrms) are separate applications. |
| Transactions, concurrency, idempotency | Potential risk | Medium / P1 | Automatic transaction guidance exists; recovery after caught exceptions, post-commit side effects, locking, duplicate jobs, retries, and multi-document idempotency are only partial and version-sensitive. | M | [`database.md`](../../references/database.md#transactions), [`background-jobs.md`](../../references/background-jobs.md#enqueue-options) |
| Database performance | Confirmed issue | Medium / P1 | Good Query Builder/N+1 concepts exist, but examples omit query budgets, explicit field minimization, bounded pagination for external inputs, indexes/explain-based evidence, and permission-aware Query Builder defaults. | M | [`database.md`](../../references/database.md); official [`get_query`](https://docs.frappe.io/framework/get_query) states `ignore_permissions=True` by default. |
| Testing and debugging | Confirmed issue | High / P0 | Transaction rollback advice is misleading; no matrix links pure logic, lifecycle, permissions, migration, and UI/API contract tests to authoritative boundaries. | M | [`testing.md`](../../references/testing.md#test-organization-and-base-classes), [`testing-debugging.md`](../../references/testing-debugging.md#test-classes), [official transaction docs](https://docs.frappe.io/framework/user/en/api/database) |
| Migrations, patches, fixtures | Confirmed issue | High / P0 | Workflow treats migrate as routine after schema work, lacks read-only planning vs execution gate, and has no instructions for patch idempotency, data mapping/recovery, permission resets, export diff, or fixture ownership. | M | [`new-app.md`](../../references/new-app.md#4-install-or-synchronize-on-a-site-only-when-authorized), [`hooks.md`](../../references/hooks.md#fixtures-export-data-with-app), [official migrations](https://docs.frappe.io/framework/user/en/database-migrations) |
| Frontend development and UI verification | Potential risk | Medium / P1 | Desk/portal/Vue paths are documented, but API auth/CSRF, route contract checks, accessibility/localization, production bundle validation, and browser acceptance criteria are absent. | M | [`frontend.md`](../../references/frontend.md), [`frontend-vue.md`](../../references/frontend-vue.md) |
| Production safety | Confirmed issue | High / P0 | Fixed `admin` site-password examples, global DB-root password suggestion, global developer mode, unguarded migrate/install/uninstall/build/restore commands, and no environment/write authorization model. | M | [`site-management.md`](../../references/site-management.md#creating-or-configuring-a-site), [`bench-operations.md`](../../references/bench-operations.md#maintenance-fixtures-and-destructive-commands), [`new-app.md`](../../references/new-app.md#4-install-or-synchronize-on-a-site-only-when-authorized) |
| Integration development | Confirmed issue | Medium / P2 | No repeatable guidance for auth/OAuth, secrets, webhooks, retries, rate limits, timeouts, data mapping, or external-system idempotency. | M | No integration-specific reference exists in the repository inventory. |
| Automated validation | Confirmed issue | Medium / P1 | No validator for spec metadata/name matching, reference links, code blocks, version labels, source freshness, or repository docs; no CI configuration. | M | Tracked repository inventory at `1077ceb`. |
| AI agent evaluations | Confirmed issue | High / P1 | No reproducible task set, baseline/no-skill comparison, rubric, metrics, or acceptance gates. Claims about correctness, context savings, and portability are consequently unmeasured. | L | Tracked repository inventory; evaluation guidance is available in [Agent Skills eval guidance](https://agentskills.io/skill-creation/evaluating-skills). |
| Token and context efficiency | Potential risk | Medium / P2 | Router and refs implement progressive disclosure, but duplicated prompts and overlapping testing/operations material can increase retrieval and update costs. No token budget or measured context profile exists. | S | [`README.md`](../../README.md#usage), [`SKILL.md`](../../SKILL.md#reference-router), [`prompting-patterns.md`](../../references/prompting-patterns.md) |
| Cross-platform compatibility | Confirmed issue | Medium / P1 | README claims “any AI agent”; only an OpenAI-specific metadata file exists and platform-specific paths/invocation behavior are undocumented and untested. | M | [`README.md`](../../README.md#use-with-other-agent-products), [`agents/openai.yaml`](../../agents/openai.yaml); official [Codex](https://learn.chatgpt.com/docs/build-skills), [Claude](https://code.claude.com/docs/en/skills), [Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills), [Cursor](https://cursor.com/changelog/2-4). |
| Documentation maintainability | Confirmed issue | Low / P2 | README repeats prompt examples; `testing` and `testing-debugging` and workflow/site/Bench refs overlap; references have no owners, source dates, or link check. | S | [`README.md`](../../README.md#more-example-prompts), [`testing.md`](../../references/testing.md), [`testing-debugging.md`](../../references/testing-debugging.md) |

## Priority interpretation

### P0 — correctness and safety repair

Correct lifecycle, DocType creation, testing transaction, API authorization, password, global config, and migrate guidance before presenting the current manual as production-safe. Add visible rules separating read-only inspection, reversible code edits, and state-changing operations.

### P1 — establish a trustworthy core

Choose a support matrix, add a source/version evidence format, formalize requirements and impact analysis, produce a safe read-only discovery report, add automated docs/spec checks, and create baseline agent-evaluation scenarios. These create measurable value before any additional skill package.

### P2 — expand from evidence

Add only demonstrated needs: ERPNext domain references, integration practices, UI browser verification, broader platform adapters, or additional specialty skills. Use evaluation results and maintainer priorities to choose the domain and scope.

## Important dependencies and uncertainty

- The maintainer has approved Frappe v15/v16 targets and ERPNext/HRMS v15/v16 targets independently. This resolves the policy question, not the compatibility evidence gap; see [`maintainer-decisions.md`](maintainer-decisions.md).
- ERPNext and HRMS versions should be independently declared because app release lines are not guaranteed to match Frappe version numbers exactly.
- Some details in Frappe source/docs evolve quickly; all examples should be tied to a support target and rechecked when updating that target.
- Severity indicates consequence if adopted as written, not observed production impact.

## Phase 1 disposition

The following disposition records the documentation scope completed in Phase 1; it does not erase the original audit finding or claim runtime/agent performance evidence.

| Original gap | Phase 1 disposition | Remaining boundary |
| --- | --- | --- |
| Project/environment discovery and proportional task flow | Improved the instructional discovery contract and adaptive workflow in [`agent-workflow.md`](../../references/agent-workflow.md). | Executable discovery remains Phase 2; no script, site probing, or platform matrix was introduced. |
| Version-aware development and evidence provenance | Added [`version-compatibility.md`](../../references/version-compatibility.md) and [`compatibility-evidence.json`](../../references/compatibility-evidence.json), separating targets, source snapshots, metadata-only evidence, and runtime status. | The records cover limited pinned snapshots; overall compatibility remains unverified and the records need maintainers to refresh them over time. |
| Requirements and impact analysis | Added risk-proportionate acceptance criteria and impact tracing guidance to `agent-workflow.md`. | No empirical agent evaluation establishes improved task outcomes. |
| Existing extension mechanisms and version-compatible selection | Added the instructional decision model in [`extension-points.md`](../../references/extension-points.md), including the verified v15/v16 controller-extension distinction. | Workflow integrations and interactions with installed app stacks still require project-specific source inspection and tests. |
| ERPNext/HRMS business workflows | Kept app version targets and Frappe dependency metadata separate. | Accounting, stock, selling/buying, and HRMS business semantics remain outside Phase 1 and unverified. |
| Automated validation and agent evaluations | Added no tools or infrastructure. | Static checks performed for this implementation are manual/ad hoc; a repeatable validator and with/without-skill evaluation remain Phase 2/3 roadmap work. |
