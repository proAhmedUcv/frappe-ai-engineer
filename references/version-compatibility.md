# Version Compatibility and Evidence

This reference separates the versions the skill targets from behavior inspected at specific revisions. The companion [`compatibility-evidence.json`](compatibility-evidence.json) is the compact machine-readable record for the snapshots reviewed on 2026-12-06.

## Status terms

| Label | Meaning |
| --- | --- |
| **Target** | A release line the maintainer wants the skill to address; this label does not establish compatibility. |
| **Source-inspected** | A behavior was checked in the cited source revision. This does not establish runtime behavior or every patch release. |
| **Documented** | The cited official documentation describes the behavior; documentation may apply to a different release than an older source snapshot. |
| **Runtime-verified** | A behavior was exercised in a named, versioned environment. The Phase 0/1 work has no runtime verification. |
| **Conditional metadata** | App dependency metadata permits a version range; app behavior and combined installation are unverified. |
| **Unknown / unverified** | There is not enough direct evidence to make a compatibility claim. |

## Compact compatibility matrix

| Product line | Target status | Evidence currently recorded | Compatibility claim |
| --- | --- | --- | --- |
| Frappe v15 | Primary target | Frappe v15.117.0 source snapshot, commit `6c876ea06963ec90ffbc0673e65b48328680fdd8` | Individual Phase 0 corrections and extension-point findings are source-inspected at this snapshot. Overall v15 compatibility is **unverified**. |
| Frappe v16 | Primary target | Frappe v16.60.2 source snapshot, commit `2df0425571ebbaed878eabc3edc5b7e7c3327ae0` | Individual Phase 0 corrections and extension-point findings are source-inspected at this snapshot. Overall v16 compatibility is **unverified**. |
| ERPNext v15 / v16 | Primary target, assessed separately | Pinned release metadata; v16 `hooks.py` inspected; see JSON | Dependency metadata plus one v16 `Address` class-extension registration inspected. Workflows and combined runtime behavior are unverified. |
| HRMS v15 / v16 | Primary target, assessed separately | Pinned release metadata; v16 `hooks.py` inspected; see JSON | Dependency metadata plus four v16 controller override registrations inspected. Workflows and combined runtime behavior are unverified. |
| Frontend/build tooling, when present | Project-specific; discover the selected UI framework, package manager, Node/runtime constraints, and lockfile independently | No global Vue/Vite/Node support baseline is declared | **Project-dependent and unverified** until checked against that repository's manifests, versions, and build/test configuration. |
| Frappe v14 | Legacy best-effort | No source review recorded in this phase | **Unverified.** Inspect its source before using release-specific guidance. |
| Frappe `develop` and future releases | Experimental | No source review recorded in this phase | **Unverified.** Treat changes as experimental and inspect the target revision. |

The target release line alone does not identify the installed patch release, custom fork, or app combination. For any version-sensitive task, discover the actual source revision and relevant installed-app constraints when available. A declared dependency, repository branch name, Bench version, or documentation page alone is not proof of the code executing in a site.

## Discovery and source selection

1. Prefer the actual installed Frappe source and package/version metadata for the target environment. Record whether this is source code, a declared requirement, or runtime-reported version.
2. When installed source is unavailable, inspect the official source at a pinned tag or commit for the target release. Check ERPNext and HRMS independently when their APIs, controllers, hooks, or business behavior are involved.
3. Use official documentation applicable to that version. Documentation describes a supported contract; source inspection explains the inspected implementation. Record both when they differ or answer different questions.
4. Inspect local project conventions and all relevant app extensions. The final behavior may depend on installed apps, hook resolution, customized metadata, or a fork.
5. Mark conclusions as documented, source-inspected, runtime-verified, conditional, or unresolved. Keep the version, tag/commit, inspected path, date, and claim together.

Do not block source-only work on a running site. If local source, package metadata, or runtime details cannot be observed, use only version-neutral guidance or explicitly qualify the uncertainty. Use [`operations-safety.md`](operations-safety.md) before site inspection.

## Evidence maintenance

The JSON records only the snapshots and claims used by this skill; it is not a compatibility test suite or complete framework API catalog. Add a record only when it improves reproducibility. Pin implementation-level evidence to an official immutable commit URL, keep Frappe and installed applications separate, and revise the status when evidence changes. Never promote a whole release line to “verified” because one snapshot, app, or scenario was inspected.

### Phase 0/1 source anchors

- Frappe v15.117.0 [`base_document.py`](https://github.com/frappe/frappe/blob/6c876ea06963ec90ffbc0673e65b48328680fdd8/frappe/model/base_document.py#L76-L110): controller loading and `override_doctype_class`; no `extend_doctype_class` composition appears in this inspected loader.
- Frappe v16.60.2 [`document.py`](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py#L126-L168) and [extended-class composition](https://github.com/frappe/frappe/blob/2df0425571ebbaed878eabc3edc5b7e7c3327ae0/frappe/model/document.py#L207-L236): the controller override is resolved before class extensions; extensions are applied as mixin bases in hook order.
- Official Frappe [hooks reference](https://docs.frappe.io/framework/user/en/python-api/hooks) labels `extend_doctype_class` as available in v16+, describes hooks resolution, and explains its interaction with controller overrides.
- Official Frappe [DocType customization](https://docs.frappe.io/framework/user/en/basics/doctypes/customize) distinguishes site-specific Custom Fields, Property Setters, Customize Form, Client Scripts, Server Scripts, and Custom DocPerm.
- ERPNext v16.50.0 [`hooks.py`](https://github.com/frappe/erpnext/blob/7474d9e786277383de1242ab882f16856d17a9c9/erpnext/hooks.py#L82) registers an `Address` class extension; HRMS v16.4.1 [`hooks.py`](https://github.com/frappe/hrms/blob/aa42d57833bc6eecf7c8c61633122edf410cea3d/hrms/hooks.py#L151-L156) registers controller overrides for Employee, Timesheet, Payment Entry, and Project. These are registrations only. ERPNext and HRMS v15 hook source was unavailable locally and is not claimed as inspected.
- ERPNext and HRMS pinned commit IDs, tags, and dependency ranges are in the companion JSON and Phase 0 report. These checks do not verify financial, stock, HR, or other business rules.

For mechanism selection, load [`extension-points.md`](extension-points.md). For permissions, lifecycle, ORM, testing, and operational safeguards, use the topic references; their release qualifications remain limited to the evidence stated there.
