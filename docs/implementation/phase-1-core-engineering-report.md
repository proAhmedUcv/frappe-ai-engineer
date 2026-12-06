# Phase 1: Core Engineering and Version Awareness

**Status:** Documentation implementation complete; agent outcome and runtime verification pending

**Date:** 2026-12-06

**Repository baseline:** `1077ceb37938a4180b024217b92c4bd2f7222b66` (`master`)

**Scope:** Canonical skill, relevant references, Codex metadata, README, compatibility evidence, planning dispositions, and this report. No Frappe site or database was accessed or changed.

## Executive summary

Phase 1 makes `frappe-ai-engineer` a more proportional and project-agnostic coding-agent skill while retaining the root `SKILL.md`, skill name, reference installation layout, and existing installer command. The core now routes tasks by scope and risk, describes discovery across app-only, Bench, source-only, containerized, remote, and planned-project contexts, and sends version-sensitive questions to a compact source-evidence model. A new extension-point reference compares native configuration, custom metadata, scripts, hooks, controller extensions/overrides, and app-owned modules.

Frappe v15 and v16 remain primary targets; ERPNext and HRMS targets remain independently assessed. The pinned Frappe sources establish specific extension-mechanism facts, and the pinned ERPNext/HRMS metadata establishes dependency constraints only. No release line, app combination, client integration, or overall compatibility is claimed as runtime-verified. The eight walkthroughs below are instructional reviews of reference routing, not empirical agent evaluations or runtime tests.

## Implemented capabilities

- **Adaptive workflow:** questions, small changes, ordinary features, complex cross-module work, high-risk business/security tasks, and operational/audit requests have proportionate expectations.
- **Project intelligence:** guidance discovers only relevant repository, app, Bench, source, and tool context; it does not require a running site for source-only work or assume ERPNext/HRMS exists.
- **Version/evidence model:** target, source-inspected, documented, runtime-verified, conditional metadata, and unknown states are separated. A small JSON record pins evidence to tags/commits without duplicating version-specific reference collections.
- **Extension Point Intelligence:** the decision matrix selects a mechanism by behavior ownership, authoritative boundary, installed version, app interaction, upgrade effect, and testability.
- **Context efficiency:** `SKILL.md` routes to on-demand references and keeps detailed version and extension matrices out of the always-loaded core. The general workflow points to the canonical operations policy rather than restating all eight operation classes.
- **Project-agnostic Codex prompt:** the existing OpenAI metadata no longer assumes a Bench/site is available.

## Architectural decisions and rationale

The canonical root skill remains the entry point and uses its current reference package. Adaptive workflow guidance lives in the existing `agent-workflow.md`; the version/evidence model and extension-selection matrix are separate because they are consulted only on those task branches. The JSON companion stores compact provenance and status only; it is not a runtime detector, API catalog, validator, or compatibility test suite.

No specialized skill, executable discovery tool, evaluation harness, CI workflow, dependency, or platform-specific runtime component was added. This preserves the current installation contract while providing a Phase 2 discovery-script contract based on safe, evidence-labeled inspection rather than site-name inference or secret access.

## Changed and created files

**Changed:**

- `SKILL.md`
- `README.md`
- `agents/openai.yaml`
- `references/agent-workflow.md`
- `references/new-app.md`
- `references/existing-app.md`
- `docs/planning/maintainer-decisions.md`
- `docs/planning/proposed-architecture.md`
- `docs/planning/implementation-roadmap.md`
- `docs/planning/gap-analysis.md`
- `docs/planning/current-state-analysis.md` (updated internal anchors after the workflow headings changed)

**Created:**

- `references/version-compatibility.md`
- `references/compatibility-evidence.json`
- `references/extension-points.md`
- `docs/implementation/phase-1-core-engineering-report.md`

All Phase 0 skill/reference edits, the safety policy, Phase 0 report, and pre-existing untracked planning documents were preserved. No commit or push was made.

## Core skill size

The Phase 0 `SKILL.md` measured **938 words and 6,821 characters** before Phase 1 changes. The final `SKILL.md` measures **730 words and 6,134 characters**, a reduction of 208 words and 687 characters (about 22% and 10%, respectively). Character counts use Python Unicode character length; `wc -w` supplies the word count. No exact token-count tool was available, so no token count is claimed. The measurements exclude references and reflect the root skill text including YAML frontmatter.

## Version compatibility and evidence status

| Product/release | Pinned evidence reviewed | Phase 1 finding | Status |
| --- | --- | --- | --- |
| Frappe v15.117.0 | Commit [`6c876ea06963ec90ffbc0673e65b48328680fdd8`](https://github.com/frappe/frappe/tree/6c876ea06963ec90ffbc0673e65b48328680fdd8), including `frappe/model/base_document.py` | The inspected loader resolves `override_doctype_class`; it contains no `extend_doctype_class` composition. | **Source-inspected** for this snapshot; overall v15 compatibility **unverified**. |
| Frappe v16.60.2 | Commit [`2df0425571ebbaed878eabc3edc5b7e7c3327ae0`](https://github.com/frappe/frappe/tree/2df0425571ebbaed878eabc3edc5b7e7c3327ae0), including `frappe/model/document.py` | The loader resolves the controller override, then composes registered extension classes as mixin bases. The inspected override path checks that the chosen class subclasses the original controller. | **Source-inspected** for this snapshot; overall v16 compatibility **unverified**. |
| ERPNext v15.121.3 / v16.50.0 | Pinned commits [`26f06878346fb6861229ccb1fe3a53dc1bf5bad3`](https://github.com/frappe/erpnext/tree/26f06878346fb6861229ccb1fe3a53dc1bf5bad3) / [`7474d9e786277383de1242ab882f16856d17a9c9`](https://github.com/frappe/erpnext/tree/7474d9e786277383de1242ab882f16856d17a9c9), `pyproject.toml`; v16 `hooks.py` | Frappe dependency ranges are recorded in JSON. ERPNext v16 `hooks.py` registers an `Address` class extension; no ERPNext workflow was audited or executed. | **Conditional metadata plus one v16 hook registration source-inspected**; app compatibility/runtime **unverified**. |
| HRMS v15.64.11 / v16.4.1 | Pinned commits [`befd764cb6145432af47124164cce2ee0b71ff2a`](https://github.com/frappe/hrms/tree/befd764cb6145432af47124164cce2ee0b71ff2a) / [`aa42d57833bc6eecf7c8c61633122edf410cea3d`](https://github.com/frappe/hrms/tree/aa42d57833bc6eecf7c8c61633122edf410cea3d), `pyproject.toml`; v16 `hooks.py` | Frappe/ERPNext dependency ranges are recorded in JSON. HRMS v16 registers overrides for Employee, Timesheet, Payment Entry, and Project; no HR workflow was audited or executed. | **Conditional metadata plus v16 hook registrations source-inspected**; app compatibility/runtime **unverified**. |
| Frontend/build tooling, when present | Project-local manifests, lockfiles, and runtime requirements | No universal framework or toolchain baseline was introduced. | **Project-dependent; unverified** until checked in the target app. |
| Frappe v14 / `develop` and future lines | No new source review in Phase 1 | Retain maintainer policy: legacy best-effort / experimental. | **Unverified.** |

The official [Frappe hooks documentation](https://docs.frappe.io/framework/user/en/python-api/hooks) marks `extend_doctype_class` as v16+ and describes hook resolution, extension ordering, and interaction with `override_doctype_class`. ERPNext v16.50.0 source registers an `Address` extension; HRMS v16.4.1 source registers controller overrides for four DocTypes. The ERPNext/HRMS v15 pinned source objects were unavailable locally, and external source access was unavailable; v15 app hook registrations are therefore **unverified**. These source checks record configuration only, not workflow behavior. Official [DocType customization documentation](https://docs.frappe.io/framework/user/en/basics/doctypes/customize) describes Custom Fields, Property Setters, Customize Form, Client Scripts, Server Scripts, and Custom DocPerm as site-specific customization mechanisms. The Phase 0 report contains additional pinned evidence for lifecycle, permissions, Query Builder, tests, and operational commands; Phase 1 retains those claims and status boundaries.

## Extension-point decision model

The decision matrix is in [`references/extension-points.md`](../../references/extension-points.md). It first identifies the behavior owner and enforcement boundary, then checks target version, existing customization, installed-app interactions, upgrade impact, and tests. Key version result: use `extend_doctype_class` only when the target source confirms it; the cited v15 snapshot does not include it, while the cited v16 snapshot does. `override_doctype_class` remains a narrower-than-upstream alternative only when additive mechanisms cannot fulfill the requirement; competing overrides and `super()` behavior must be investigated. Client scripts remain UX; they do not replace server validation or authorization.

These are source-informed selection rules, not a guarantee that a mechanism is safe for every DocType, ERPNext workflow, custom fork, or application stack. Existing project conventions and active installed hooks may change the best choice.

## Adaptive workflow

`SKILL.md` holds the short always-loaded route and invariants. [`references/agent-workflow.md`](../../references/agent-workflow.md) scales from direct answers and narrow edits to acceptance criteria and impact mapping for cross-module, financial/stock, HR, integration, security, migration, and audit tasks. Discovery branches cover app repositories, multi-app Bench workspaces, standalone source, container/managed/remote limits, and planned apps. It treats site access as optional for source tasks and site selection as explicit and authorized when needed.

## Instructional scenario walkthroughs

These are manual checks of the written workflow and reference routing. They are not agent executions, runtime tests, or empirical improvement results.

| Scenario | References routed | Sufficiency and proportionality review |
| --- | --- | --- |
| Create a standalone Frappe app | `agent-workflow.md`, `new-app.md`, then `doctypes.md` or another topic only as needed | The agent can create/review source without a local site, discover actual conventions/dependencies, and separate source work from installation/migration. Sufficient for workflow guidance; Bench command details still require installed-version help/source. |
| Fix a small bug in a custom app | `agent-workflow.md`, `existing-app.md`, one relevant implementation reference and nearest test | The narrow task path avoids a full requirements artifact or whole-repository scan; verification follows the suspected boundary. Proportionate. |
| Extend a standard ERPNext DocType without upstream edits | `extension-points.md`, `version-compatibility.md`, then `hooks.md`/`controllers.md` and relevant ERPNext source | Guides local additive extension first, checks v15/v16 support and other installed extensions, and preserves upstream behavior. Sufficient to choose and investigate a mechanism; workflow-specific ERPNext correctness still requires the target ERPNext source/tests. |
| Implement a version-sensitive extension | `version-compatibility.md`, `extension-points.md`, relevant topic reference | Requires exact installed/pinned source and separates documented/source/runtime evidence; warns against carrying `extend_doctype_class` into v15. Sufficient for the selection workflow, not runtime verification. |
| Investigate a complex cross-document business requirement | `agent-workflow.md`, `extension-points.md`, applicable DocType/controller/API/database/permissions/testing references, plus ERPNext/HRMS source if installed | Requires acceptance criteria, owner/relationship map, permissions, workflow/API/report/job and transaction impact where relevant. Broad but conditional routing keeps unrelated material out. Domain rules remain an explicit evidence limitation. |
| Work in an app repository without a running Bench | `agent-workflow.md`, `existing-app.md` or `new-app.md`, relevant code reference | Source and metadata inspection can proceed; inaccessible runtime/site claims remain unknown and are reported. Sufficient for source-only work. |
| Work with an unknown or newer Frappe release | `version-compatibility.md`, `extension-points.md`, relevant framework source/docs | Directs inspection of installed source, fork/app constraints, or pinned official source; if evidence is unavailable, avoids assuming the nearest release. Sufficient safe fallback; actual compatibility remains unresolved until evidence exists. |
| Make a small UI change | `agent-workflow.md`, `frontend.md`, then only Desk, portal, or Vue reference matching discovered structure | One focused UI slice and its contract are inspected; no backend architecture review is required unless authorization/data behavior changes. Proportionate. |

## Context efficiency assessment

The router retains the existing task-specific references and adds two conditional routes: version/evidence and extension choice. Detailed tables and commit provenance are not injected into every request. Existing topic references remain in place; no full v15/v16 reference duplication or specialized package was introduced. The eight walkthroughs show direct routing sufficiency at the instructional level. Whether this reduces agent tokens, improves retrieval, or improves task outcomes has not been measured; the report therefore makes no comparative efficiency claim.

## Verification results

**Static verification passed** for the following checks:

- Root Agent Skills YAML frontmatter parsed; package `name` remains `frappe-ai-engineer`; required `description` remains present and within the [Agent Skills specification](https://agentskills.io/specification)'s 1024-character limit.
- Local Markdown targets and anchors, code-fence balance, trailing whitespace, JSON syntax, and consuming-agent path portability checked across 35 Markdown files covering the skill, references, README, and planning/implementation documents. The first pass found stale anchors after heading edits; those links were corrected and the full check rerun successfully.
- Compatibility evidence records parse as JSON and point to immutable commits for implementation-level findings.
- Phase 0 safety reference remains linked from the core; no absolute maintainer-specific paths or runnable credentials were added to consuming-agent instructions.
- Changed files and full working-tree diff reviewed for scope; `git diff --check` exited successfully. Phase 0 work and unrelated pre-existing changes preserved.

No database-backed tests, Bench commands, site inspection, migrations, fixture operations, builds, deployments, or agent evaluations were executed. Source review and static checks do not constitute runtime verification. Runtime checks remain pending.

## Unresolved findings and limitations

- Overall Frappe v15/v16, ERPNext, and HRMS compatibility remains unverified. Evidence covers selected source snapshots and package metadata only.
- There is no empirical with-skill/without-skill evidence for task quality, retrieval accuracy, token savings, tool use, or activation across Codex, Claude Code, Cursor, and GitHub Copilot.
- The Codex metadata text is statically updated only; skill installation, discovery, invocation, and reference loading were not tested. Additional clients remain targets without runtime claims.
- No executable discovery or validation scripts, automated test suite for the skill, evaluation scenarios/fixtures, or CI have been introduced.
- ERPNext accounting, stock, selling/buying, and HRMS business rules need separate target-version source and representative isolated runtime verification before being called verified.
- Source facts can drift as minor releases and installed apps evolve. The JSON is deliberately small and requires maintainer refresh; it does not continuously validate repository claims.

## Required future verification

1. Re-run the Phase 0 correction checks against isolated, pinned Frappe v15 and v16 environments, keeping runtime observations separate by version.
2. In those environments, verify extension choice and interaction for standard DocTypes: app-owned controller behavior, `doc_events`, Custom Field/Property Setter distribution, `override_doctype_class`, and `extend_doctype_class` only on v16; include another installed app's hooks where applicable.
3. Independently install the pinned ERPNext and HRMS combinations and verify only the business workflows selected for the later evaluation scope. Dependency metadata alone does not satisfy this step.
4. Install and invoke the unchanged package contract in Codex, then separately verify discovery/reference loading in Claude Code, Cursor, and GitHub Copilot before advertising those clients as supported.
5. For Phase 2, test any discovery/validation tooling on synthetic app-only, Bench, source-only, remote, and malformed-package fixtures; establish that it does not inspect secrets or mutate sites. Comparative agent outcome evaluation remains a separate Phase 3 activity.

## Readiness for Phase 2

**Ready to begin Phase 2 planning** for a read-only, network-free project-discovery helper and deterministic package validation, subject to maintainer review of the Phase 1 report. Phase 1 provides the instructional discovery contract and compatibility evidence shape; it does not authorize site selection, site reads, database access, secret/config reads, or writes by a future helper. Define and test the output/redaction contract on synthetic repositories before considering runtime metadata. Phase 3 evaluation remains a separate roadmap gate and must report measured outcomes rather than inferred benefit.

## Objective traceability

| Approved Phase 1 objective | Implementation | Verification evidence/status |
| --- | --- | --- |
| Preserve a project-agnostic canonical Agent Skill | Root `SKILL.md`, `README.md`, `agents/openai.yaml` | Name, root identity, and installer command retained; frontmatter and internal links statically checked. Client behavior **runtime pending**. |
| Adaptive engineering workflow | `SKILL.md`, `references/agent-workflow.md` | Eight instructional walkthroughs; not empirical evaluation. |
| Project/environment discovery across contexts | `references/agent-workflow.md`, `references/new-app.md`, `references/existing-app.md` | App-only, Bench, source, container/remote, and planned-app routes reviewed; no executable discovery or runtime site checks. |
| Version-aware behavior and evidence | `references/version-compatibility.md`, `references/compatibility-evidence.json`, `SKILL.md`, `README.md` | Frappe v15/v16 controller source inspected independently; ERPNext/HRMS metadata recorded separately. Overall compatibility **unverified**. |
| Extension Point Intelligence | `references/extension-points.md`, compatibility reference/JSON | Official hooks/customization documentation and pinned v15/v16 controller source reviewed; runtime interactions **pending**. |
| Requirements and impact analysis | `references/agent-workflow.md` | Scaled criteria and impacted surfaces included; no task outcome benchmark run. |
| Preserve Phase 0 safety and evidence | Existing `references/operations-safety.md`, Phase 0 report, updated links in core/reference planning | Canonical safety route retained; links/static content checked. Runtime verification remains Phase 0 follow-up. |
| Context efficiency and size measurement | `SKILL.md`, `references/agent-workflow.md`, this report | Before/after word/character counts recorded; no exact token tool or comparative agent measurement. |
| Update support and maintainer records | `README.md`, `docs/planning/maintainer-decisions.md`, `proposed-architecture.md`, `gap-analysis.md`, `implementation-roadmap.md` | Status updated to documentation implementation and remaining evidence gates; cross-links statically checked. |
