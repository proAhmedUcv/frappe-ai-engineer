# Extension-Point Intelligence

Choose the smallest mechanism that owns the requested behavior, fits the installed framework/app versions, preserves existing behavior, and can be enforced at the correct boundary. Inspect the target app's metadata, controllers, hooks, customizations, installed-app order, callers, and tests before choosing. Load [`version-compatibility.md`](version-compatibility.md) for version and evidence rules.

## Decision matrix

| Requirement | Candidate mechanism | Prefer it when | Check before choosing |
| --- | --- | --- | --- |
| The product already exposes a setting or workflow | Native configuration/business setting | Existing behavior already supports the requirement | Discover the setting, its scope, permission model, and effect in the installed product; do not add parallel custom logic. |
| Add fields or change metadata on an existing DocType | Custom Field or Property Setter, distributed through fixtures when app-managed | The change is site-specific or must be deployable separately from standard source | Determine ownership and distribution. Fixtures package selected records/configuration; they are not a controller or runtime extension point. These metadata objects do not add server-side invariants by themselves. |
| Change field/form interaction | Client Script or app-managed `doctype_js` | The behavior is presentation, validation feedback, or a user interaction | Client logic is not authoritative security or integrity enforcement. Keep server invariants in a controller, hook, or API boundary. |
| Enforce an invariant on an app-owned DocType | Its controller lifecycle method | The rule must hold for Desk, APIs, imports, and jobs that use normal document methods | Inspect lifecycle paths, callers, field metadata, permissions, and tests. |
| React to a specific event on another app's DocType | `doc_events` hook | The behavior is event-oriented or cross-cutting and does not require controller replacement | Check event timing, every registered handler, hook order, recursion, idempotency, transaction context, and interaction with other apps. |
| Add cooperative methods/properties to a standard controller | `extend_doctype_class` | Frappe v16+ source confirms availability and class composition fits | It is absent from the inspected v15.117.0 loader. In v16, inspect mixin order/MRO and all other extensions; compose overrides with `super()` where the contract requires it. |
| Replace or deeply alter a standard controller | `override_doctype_class` | No narrower mechanism fits and the replacement needs controller-level behavior | Available in the inspected v15.117.0 and v16.60.2 sources. Only the resolved override is selected; subclass the effective controller, preserve its behavior, call `super()` for overridden methods where appropriate, and inspect competing apps/order. |
| Change a standard whitelisted method contract | `override_whitelisted_methods` | A demonstrated compatibility gap cannot be solved by a supported extension or separate API | It replaces a globally routed method for all callers. Preserve the signature/response and authorization semantics, review app order and integrations, and test callers. |
| Add a separate data model or user experience | Custom DocType, page, or app-owned module | The domain or UI is distinct and existing extension points cannot represent it cleanly | Check standard DocTypes, relationships, permissions, routes, API contracts, installation and migration effects, and existing conventions first. |
| Perform cross-document or long-running work | Focused module function/service or background job | Shared orchestration or bounded asynchronous processing has a clear owner | Keep domain logic cohesive; define authorization, transaction boundary, retries/idempotency, failure behavior, and job invocation trust. |

Official Frappe documentation marks `extend_doctype_class` as v16+ and recommends it when adding behavior without full replacement. Source inspection found it in the pinned v16 controller loader and not in the pinned v15 loader. These findings apply to the cited snapshots, not every minor release or fork; inspect the installed source for the actual target.

## Selection sequence

1. State the behavior and its authoritative boundary: metadata, server invariant, authorization, user interaction, integration, or operational action.
2. Find an existing standard setting, customization, hook, controller, API, caller, or app convention that already owns part of it.
3. Identify the target Frappe and installed app versions independently. Confirm version-sensitive mechanism availability and contract from installed or pinned official source.
4. Compare the candidates in the matrix. Prefer a local customization or additive hook over replacing upstream behavior when it satisfies the requirement; preserve upstream behavior and integrations. Direct upstream development remains valid when explicitly requested.
5. Trace conflicts and consequences: installed-app hook resolution, controller MRO, permissions, transaction timing, schema/fixture ownership, public APIs, data migration, and upgrade behavior.
6. Record the choice and the rejected nearest alternative when that trade-off affects maintainers. Implement and test the authoritative path, including relevant denied/negative cases.

## Representative choices

- A cosmetic field hint on a standard DocType belongs in a Client Script or app-managed form script. If the value must remain valid in imports or API writes, enforce the invariant on the server as well.
- A rule that runs during validation of an app-owned document belongs in its controller. A rule that observes changes across another app's document may fit a `doc_events` handler; check duplicate handlers and retry/idempotency behavior first.
- A new calculated property on a standard ERPNext DocType can use `extend_doctype_class` on a verified v16 source. For v15, do not copy that hook configuration; evaluate a Custom Field/Property Setter plus an appropriate server mechanism, a doc event, or a carefully justified controller override.
- A requirement that changes accounting or stock outcomes needs ERPNext's existing transaction/controller path and target-version tests. A client script, generic Frappe abstraction, or direct database update is not a substitute for the business invariant.

For standard DocType source versus site-owned metadata, fixtures, and schema synchronization, see [`doctypes.md`](doctypes.md). For controller behavior, hooks, APIs, or permissions, load the corresponding topic reference. Operational changes follow [`operations-safety.md`](operations-safety.md).
