# Phase 0: Correctness and Safety Baseline

**Status:** Documentation implementation complete; runtime verification pending
**Date:** 2026-12-06
**Repository revision inspected:** `1077ceb37938a4180b024217b92c4bd2f7222b66` (`master`)
**Scope:** Existing core skill and references, README, planning decision records, and this report. No Frappe/ERPNext/HRMS source repository or site was modified.

## Executive summary

Phase 0 corrected material errors in DocType source/migration guidance, document lifecycle ordering, API and permission examples, Query Builder version assumptions, test isolation/transaction claims, and Bench/site operations. A single canonical operation-safety policy now defines eight classes from repository inspection through destructive operations. The root `frappe-ai-engineer` identity and installation structure were preserved; English, progressive disclosure, and the platform-independent core remain.

The maintainer-approved version/client decisions are recorded in [`../planning/maintainer-decisions.md`](../planning/maintainer-decisions.md). Frappe v15/v16 source behavior was inspected at pinned commits. ERPNext and HRMS release metadata/dependency ranges were checked independently. No runtime compatibility, database behavior on a site, client discovery, or agent task outcome is claimed as verified.

## Implemented changes

- Replaced absolute bans on Bench executable/version/help inspection with target-version discovery guidance and explicit site selection.
- Distinguished standard DocType source export, direct source authoring, Custom DocTypes, Custom Fields, Property Setters, fixtures, and migration synchronization.
- Corrected lifecycle guidance, separated server callbacks from Desk `after_save`, and qualified ordering by operation and release.
- Made whitelisted API examples authenticated/authorized by default, bounded list reads, and explicit about document, row, field, guest, and business authorization.
- Distinguished controller `has_permission` overrides from `hooks.py` hooks and documented v15/v16 hook-composition differences.
- Corrected lower-level ORM/Query Builder assumptions: `get_doc`, `get_value`, `get_all`, `count`, and SQL-building Query Builder paths are not assumed to enforce all caller permissions; v15 and v16 `get_query` differ.
- Removed blanket per-test rollback claims and documented the inspected v15/v16 test bases, setup/cleanup boundaries, isolated test requirement, and a v16 runner flag that exits before running tests.
- Replaced automatic migration/config/install advice with explicit target, authorization, and environment boundaries. Removed site-name inference and brittle `printf` app creation requirements.
- Removed literal reusable `admin` passwords, database-root password persistence guidance, and secret-bearing command examples.
- Updated README to label versions/clients as targets rather than verified support. Recorded Extension Point Intelligence as a planned Phase 1 capability only.

## Source evidence and version status

### Frappe source snapshots

| Release snapshot | Pinned commit | Inspected behavior | Evidence level |
|---|---|---|---|---|
| [Frappe v15.117.0](https://github.com/frappe/frappe/releases/tag/v15.117.0) | [`6c876ea06963ec90ffbc0673e65b48328680fdd8`](https://github.com/frappe/frappe/tree/6c876ea06963ec90ffbc0673e65b48328680fdd8) | DocType export path, insert/submit/cancel/update-after-submit lifecycle, controller and hook permission behavior, Query Builder API, request transaction handling, test base/runner, Bench prompts and commands. | **Corrected and source-verified** for the inspected snapshot; not runtime-tested. |
| [Frappe v16.60.2](https://github.com/frappe/frappe/releases/tag/v16.60.2) | [`2df0425571ebbaed878eabc3edc5b7e7c3327ae0`](https://github.com/frappe/frappe/tree/2df0425571ebbaed878eabc3edc5b7e7c3327ae0) | Same topic set, independently compared with v15. Notable deltas: `get_query(ignore_permissions=False)` exists and defaults to bypass; permission-hook falsy handling differs; v16 integration test base/runner differs. | **Corrected and source-verified** for the inspected snapshot; not runtime-tested. |

Selected source anchors:

- DocType source export: [v15 `doctype.py`](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/core/doctype/doctype/doctype.py#L519-L545), [v16 `doctype.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/core/doctype/doctype/doctype.py#L554-L581); official [Create a DocType](https://docs.frappe.io/framework/user/en/tutorial/create-a-doctype) and [database migrations](https://docs.frappe.io/framework/user/en/guides/deployment/migrations).
- Lifecycle: [v15 insert path](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/model/document.py#L295-L335), [v15 callbacks](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/model/document.py#L1126-L1205), [v16 callbacks](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py#L1661-L1746), and [v16 Desk `after_save`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/public/js/frappe/form/form.js#L893-L909). The callback tables in `controllers.md` are operation summaries, not a universal sequence.
- Permission composition: [v15 `permissions.py`](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/permissions.py#L442-L460), [v16 `permissions.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/permissions.py#L483-L500), and the official [v16 permission migration note](https://github.com/frappe/frappe/wiki/Migrating-to-version-16#permission-system-breaking-changes). Controller overrides and hooks have distinct contracts; hook aggregation differs across the inspected snapshots.
- Query Builder: [v15 `query.py`](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/database/query.py#L30-L89) has no `ignore_permissions` argument and applies no ORM permission filtering; [v16 `query.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/database/query.py#L224-L294) has the option, defaulting to `True`. See official [Query Builder security practices](https://docs.frappe.io/framework-git/security/security-best-practices).
- Tests: [v15 `FrappeTestCase`](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/tests/utils.py#L20-L48), [v16 `IntegrationTestCase`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/tests/classes/integration_test_case.py#L20-L73), and [v16 runner early return](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/commands/testing.py#L343-L364). Official [transaction documentation](https://docs.frappe.io/framework/user/en/api/database#database-transaction-model) is also linked from `testing.md`.
- Secrets and command behavior: [v15 `new-site` prompts](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/database/mariadb/setup_db.py#L119-L137), [v16 prompts](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/database/mariadb/setup_db.py#L125-L151); global config writes to `common_site_config.json` in [v15](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/commands/utils.py#L1054-L1079) and [v16](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/commands/utils.py#L947-L972). `bench execute` accepts `--args`/`--kwargs` and commits successful calls in these inspected sources; classify it by the callable's effects.

Official documentation reviewed includes the Frappe [controller reference](https://docs.frappe.io/framework/user/en/basics/doctypes/controllers), [Document API](https://docs.frappe.io/framework/user/en/api/document), [security best practices](https://docs.frappe.io/framework-git/security/security-best-practices), [Developer Mode guide](https://docs.frappe.io/framework/user/en/guides/app-development/how-enable-developer-mode-in-frappe), and [database transaction API](https://docs.frappe.io/framework/user/en/api/database). Documentation establishes documented behavior; source links above establish implementation details at their pinned snapshots. Neither demonstrates runtime behavior in a site.

### ERPNext and HRMS metadata checks

These checks verify declared package constraints at pinned app releases only; they do not execute the apps together or verify business workflows.

| App snapshot | Pinned commit | Source finding | Status |
|---|---|---|---|
| [ERPNext v15.121.3](https://github.com/frappe/erpnext/releases/tag/v15.121.3) | `26f06878346fb6861229ccb1fe3a53dc1bf5bad3` | `pyproject.toml` declares Frappe `>=15.111.0,<16.0.0`. [Source](https://github.com/frappe/erpnext/blob/26f06878346fb6861229ccb1fe3a53dc1bf5bad3/pyproject.toml#L29-L30) | **Corrected with conditional compatibility**; declared range only. |
| [ERPNext v16.50.0](https://github.com/frappe/erpnext/releases/tag/v16.50.0) | `7474d9e786277383de1242ab882f16856d17a9c9` | `pyproject.toml` declares Frappe `>=16.50.0,<17.0.0`. [Source](https://github.com/frappe/erpnext/blob/7474d9e786277383de1242ab882f16856d17a9c9/pyproject.toml#L44-L45) | **Corrected with conditional compatibility**; declared range only. |
| [HRMS v15.64.11](https://github.com/frappe/hrms/releases/tag/v15.64.11) | `befd764cb6145432af47124164cce2ee0b71ff2a` | `pyproject.toml` declares Frappe and ERPNext `>=15.0.0,<16.0.0`; `hooks.py` requires `frappe/erpnext`. [Source](https://github.com/frappe/hrms/blob/befd764cb6145432af47124164cce2ee0b71ff2a/pyproject.toml#L74-L76) | **Corrected with conditional compatibility**; declared range only. |
| [HRMS v16.4.1](https://github.com/frappe/hrms/releases/tag/v16.4.1) | `aa42d57833bc6eecf7c8c61633122edf410cea3d` | `pyproject.toml` declares Frappe and ERPNext `>=16.0.0,<17.0.0`; `hooks.py` requires `frappe/erpnext`. [Source](https://github.com/frappe/hrms/blob/aa42d57833bc6eecf7c8c61633122edf410cea3d/pyproject.toml#L71-L73) | **Corrected with conditional compatibility**; declared range only. |

### Overall compatibility claims

| Product line | Declared target | Evidence in Phase 0 | Verification status |
|---|---|---|---|
| Frappe v15 / v16 | Primary targets | Two pinned framework source snapshots inspected for corrected behaviors | **Source-verified corrections only; overall compatibility unverified. Runtime verification pending.** |
| Frappe v14 | Legacy best-effort | No Phase 0 source comparison | **Unverified.** |
| Frappe `develop` | Experimental | No Phase 0 source comparison | **Unverified.** |
| ERPNext v15 / v16 | Target, independently assessed | Pinned app metadata constraints checked; no workflow/source execution | **Conditional metadata evidence only; compatibility unverified.** |
| HRMS v15 / v16 | Target, independently assessed | Pinned app metadata constraints checked; no workflow/source execution | **Conditional metadata evidence only; compatibility unverified.** |
| Codex / Claude Code / Cursor / GitHub Copilot | Primary/additional client targets per maintainer | Static structure/documentation review only in Phase 0 | **Client discovery, install, invocation, and reference loading runtime verification pending.** |

## P0 findings and resolutions

| Original P0 finding | Corrected files | Resolution | Evidence | Verification status |
|---|---|---|---|---|
| Version-sensitive instructions had no declared target or support/evidence boundary. | `SKILL.md`, `README.md`, `docs/planning/maintainer-decisions.md` | Recorded approved target policy; labeled target versus verified status; added per-example version caveats where behavior differs. | Pinned Frappe sources and independently checked ERPNext/HRMS metadata above. | **Corrected with conditional compatibility. Runtime verification pending.** |
| DocType scaffold creation and migrate behavior were conflated; source authoring was over-restricted. | `references/doctypes.md`, `SKILL.md`, `references/prompting-patterns.md` | Distinguished standard source/export, custom metadata, fixtures, and site migration. | v15/v16 DocType export source and official DocType/migration docs above. | **Corrected and source-verified.** |
| Lifecycle callback order and `after_save` were inaccurate. | `references/controllers.md` | Replaced universal table with operation-specific summaries; corrected submit ordering and distinguished Desk JS event. | Pinned `document.py` and Desk `form.js` anchors above. | **Corrected and source-verified.** |
| Whitelisted APIs and `has_permission` sample could bypass authorization. | `references/api.md`, `references/permissions.md`, `references/database.md`, `references/frontend-portal.md`, `references/hooks.md` | Added secure authenticated examples, explicit method constraints, read/write checks, bounded list access, negative-case guidance, and separate controller/hook semantics. | Pinned permission sources, official security docs, and Query Builder source above. | **Corrected and source-verified** for the demonstrated cases; endpoint/product acceptance remains runtime pending. |
| Test transaction behavior was described as per-method rollback. | `references/testing.md`, `references/testing-debugging.md`, `references/operations-safety.md` | Replaced with version-specific base classes, setup/cleanup caveats, isolated-site requirement, runner verification, and early-return warning. | Pinned v15/v16 test bases and v16 runner source above; official transaction docs. | **Corrected and source-verified. Runtime verification pending.** |
| Migration, fixture, install, and Developer Mode operations were presented as routine. | `references/operations-safety.md`, `references/agent-workflow.md`, `references/new-app.md`, `references/existing-app.md`, `references/doctypes.md`, `references/bench-operations.md`, `references/site-management.md`, `references/hooks.md` | Centralized eight operation classes; changed workflows to require explicit target, environment, and authorization; removed automatic migrate/Developer Mode requirements. | Pinned Bench/config source; operation semantics also linked in policy. | **Corrected and source-verified** for inspected command/config behavior; no command executed. |
| Reusable `admin` passwords and global DB-root credential persistence were recommended. | `references/operations-safety.md`, `references/site-management.md`, `references/bench-operations.md`, `references/testing.md` | Removed reusable values and global root-password procedure; documentation now uses interactive/managed-secret guidance and forbids printing config values. | Pinned v15/v16 prompt and global config implementation sources above. | **Corrected and source-verified. Static secret scan passed.** |

## Security and operational safety

`references/operations-safety.md` is the canonical policy for repository inspection, local edits, site reads, isolated tests, site/database mutations, Bench-wide configuration, production operations, and destructive operations. It clarifies that existing user authorization applies to its stated target/scope, and does not call for redundant approval for ordinary scoped code edits. It requires target verification for site work, protects configuration secrets, and states that skill prose does not replace runtime permissions/isolation.

API and permission references now distinguish authentication, whitelisting, HTTP method constraints, document access, row filtering, field visibility, guest/public rules, controller overrides, permission hooks, and lower-level data access. The `get_doc`, `get_all`, `get_value`, `count`, `frappe.qb.from_`, and v15/v16 `get_query` paths are not presented as interchangeable permission-aware APIs.

## Changed and created files

- Changed: `SKILL.md`, `README.md`, references `agent-workflow.md`, `api.md`, `bench-operations.md`, `controllers.md`, `database.md`, `doctypes.md`, `existing-app.md`, `frappe-architecture.md`, `hooks.md`, `new-app.md`, `permissions.md`, `prompting-patterns.md`, `site-management.md`, `testing-debugging.md`, and `testing.md`.
- Created: `references/operations-safety.md`, `docs/planning/maintainer-decisions.md`, and this report.
- Updated prior planning records: `docs/planning/current-state-analysis.md`, `docs/planning/competitive-analysis.md`, `docs/planning/gap-analysis.md`, `docs/planning/implementation-roadmap.md`, and `docs/planning/proposed-architecture.md`.
- The five original `docs/planning/` audit documents were pre-existing untracked files and were preserved. No unrelated tracked source or runtime files were changed.

## Static verification results

**Static verification passed** for the following review activities:

- Searched all skill/reference/README content for Bench operations, migration, credentials, permission APIs, lifecycle hooks, and transaction claims; corrected repeated unsafe guidance in `prompting-patterns.md` as well as the core references.
- Re-read every reference after edits and checked the README, root skill, and references for cross-reference consistency.
- Checked local Markdown links and anchors across all 32 repository Markdown files; checked balanced code fences and trailing whitespace. Parsed `SKILL.md` YAML frontmatter with the already-installed PyYAML and validated `name`/`description`.
- Searched for literal sample passwords, root-password persistence instructions, command-line secret values, and instructions to print configuration contents.
- Reviewed all changed API/permission examples and the complete working-tree diff for scope, unrelated files, and accidental sensitive data.

No test suite, Bench command, application code, migration, fixture operation, site inspection, database operation, build, or deployment was executed. Static review does not establish runtime behavior. Exact command transcripts and any remaining static-check findings are described in the final implementation handoff; runtime verification remains pending.

## Unresolved findings and limitations

- Overall Frappe v15/v16 compatibility is **unverified**; two snapshots validate only the corrections listed here. v14 and `develop` were not source-reviewed in Phase 0.
- ERPNext and HRMS metadata was inspected independently, but app behavior, business transitions, and Frappe+ERPNext+HRMS combinations were not runtime-tested. No accounting, stock, selling, buying, or HRMS business rule is claimed as verified.
- API v2 endpoint behavior, decorator options, test discovery, database drivers, and Bench CLI details may vary across minor releases and deployments. Instructions direct agents to inspect target source/help where uncertainty remains.
- Permission-hook composition is a major-version compatibility boundary. Existing third-party hooks can affect the result; source evidence does not establish the exact composition in every installed app stack.
- No Codex, Claude Code, Cursor, or Copilot installation, skill discovery, invocation, or automatic activation was tested.
- No new static validation tooling was added; package-wide automated link/fence/frontmatter/credential checks remain a Phase 1+ improvement.

## Required future runtime verification

In isolated, disposable environments only, maintainers should verify:

1. Standard DocType creation/export, source-file synchronization, and site migration behavior on pinned Frappe v15 and v16, separately.
2. Insert/save/submit/cancel/update-after-submit callbacks and permission checks using version-specific test cases.
3. API authentication, allowed methods, denied users, inaccessible documents, field restrictions, guest/public filters, and `get_list`/Query Builder results.
4. Test runner selection, setup commits, class/module cleanup, and test-site recovery behavior on each target release.
5. ERPNext and HRMS app installation/dependency combinations and representative business workflows against their independently pinned supported releases.
6. Skill install/discovery/manual invocation/reference loading in Codex, then separately in Claude Code, Cursor, and GitHub Copilot.

The isolated environments and exact site/app versions must be verified before running these checks; none should use production data or credentials.

## Phase 1 readiness recommendation

**Ready to begin Phase 1 planning and implementation after maintainer review of this report.** Keep target and verified status separate. Prioritize a compact version/evidence model and the planned Extension Point Intelligence capability, which should compare the least invasive native configuration, Custom Field/Property Setter, hook/event, client script, class extension/override, or controller option using installed-source evidence. Do not add specialized packages, discovery scripts, or evaluation infrastructure until their later roadmap gates.
