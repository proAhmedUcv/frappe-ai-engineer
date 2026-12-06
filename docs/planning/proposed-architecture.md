# Proposed Architecture

**Status:** proposal for maintainer review. All proposed improvements remain hypotheses until implemented and evaluated.
**Core objective:** retain `frappe-ai-engineer` as the canonical Frappe engineering skill while making its guidance accurate, version-aware, safe, distributable, and measurable.

## Design goals and boundaries

### Goals

- Preserve the current core skill name, root entry point, and existing topic references as the compatibility baseline.
- Make supported framework/app versions explicit and attach source provenance to version-sensitive rules.
- Separate Frappe framework primitives from ERPNext/HRMS business-domain semantics.
- Make operational safety explicit: read-only discovery by default, deliberate site selection, no secret reads, and a distinct authorization gate for state-changing work.
- Keep the common Agent Skills package portable, while validating client-specific loading separately.
- Establish reproducible checks and agent evaluations before adding more skill packages.

### Non-goals for the first evolution

- No automatic migrations, site creation/drop/restore, production changes, secret access, or database mutation from a discovery helper.
- No mandatory MCP server, agent CLI, specific shell, database engine, or paid platform.
- No claim that agents can reliably invoke another skill across products.
- No bulk creation of narrow skills just to mirror each reference file.
- No claim that one documentation skill can safely encode every ERPNext accounting, stock, HR, or localization rule.

## Alternatives considered

| Option | Shape | Advantages | Costs and risks | Decision |
|---|---|---|---|---|
| A. Harden one skill only | Keep one root `SKILL.md`; improve references, scripts, and eval suite in the existing package | Lowest fragmentation; preserves installation; shared source and consistent policy; simplest cross-platform package | All topics share one activation description; ERPNext domain detail could bloat references; no independent versioning for specialized workflows | Viable near-term baseline; use this through correctness repair and first evaluation. |
| B. Core plus a few optional skills in one repository | Core `frappe-ai-engineer`; later add independently installable skills for distinct workflows such as `frappe-code-review` or a validated ERPNext domain | Keeps core stable; enables separate triggers and selective install; shared canonical references can be linked or packaged; mirrors an observed official Frappe pattern | Overlap can drift; install/discovery more complex; consumers may install only the specialist; no guaranteed cross-skill handoff | **Recommended target, phased.** Do not create specialists until evaluation demonstrates distinct tasks and independent value. Every skill must stand alone. |
| C. Split core/domain skills into separate repositories | Separate maintainers, release cycles, and installer identities for framework, ERPNext, frontend, etc. | Independent releases and ownership; tighter packages for distinct audiences | Duplicated safety/version baselines, more release burden, broken links/version skew, discoverability and contribution overhead | Reject for now. Reconsider only with distinct ownership or release cadence and strong evidence of reuse. |

## Recommended package boundaries

```text
frappe-ai-engineer/                    # repository and core skill package
  SKILL.md                              # portable router and non-negotiable workflow
  agents/openai.yaml                    # optional Codex/OpenAI UI metadata
  references/
    workflow.md                         # concise requirements/discovery/impact flow
    versions/                            # versioned behavior and compatibility notes
      frappe-v15.md                     # only if v15 is formally supported
      frappe-v16.md
      erpnext-v16.md                     # separate app version semantics
    topics/                              # canonical DocType/API/security/database/etc guidance
    operations-safety.md                # safe/unsafe command boundaries and approvals
  scripts/
    discover.py                         # read-only, redacted inventory; no site DB access by default
    validate_skill.py                   # local deterministic format/link/version checks
  templates/                            # optional planning/review/report templates
  evals/
    scenarios/                          # bounded task fixtures and expected invariants
    rubric.md
  tests/
  .github/workflows/                    # validation and evaluation CI
  skills/                               # future independent packages, only when justified
    frappe-code-review/SKILL.md
    erpnext-domain-<approved-scope>/SKILL.md
```

This is a logical target, not authorization to create every directory immediately. Begin with a core package, versioned references, discovery and validation scripts, and evaluation fixtures. Add specialized skills only after a gap has a clear owner and benchmark.

## Core skill responsibilities

The core entry point should own:

1. **Task routing:** detect the relevant Frappe surface and load only the needed reference.
2. **Version-first behavior:** identify Frappe, ERPNext, HRMS, database, and relevant frontend/build versions before version-sensitive advice; if unknown, say so and inspect source/configuration safely.
3. **Extension Point Intelligence (Phase 1 instructional capability):** guide agents toward the least invasive, version-compatible mechanism among native configuration, Custom Fields, Property Setters, hooks, document events, client scripts, class extensions, class overrides, and app-owned controllers/modules. Prioritize upgrade compatibility, preservation of existing behavior, and evidence from the installed framework source. See `references/extension-points.md` and `references/version-compatibility.md`. This guidance is source-informed but has not been runtime-tested or empirically evaluated across agents.
4. **Engineering loop:** establish requirements and acceptance criteria; inspect the existing implementation and impact surface; choose a minimal native extension point; implement only after authorization; validate the governing boundary; report evidence and limitations.
5. **Safety contract:** read-only by default for discovery; never expose credentials; do not infer a production-safe target; apply the canonical operation classes and authorization rules in `references/operations-safety.md`.
6. **Truthfulness:** distinguish framework fact, local repository convention, inference, unsupported version, and unverified runtime behavior.

Keep core workflow policy in one canonical location. Topic references should teach implementation details and link to the safety policy rather than repeating all global rules.

## Version-aware reference model

Each version-sensitive reference should include:

| Field | Purpose |
|---|---|
| Supported line and app | For example, Frappe 16.x; ERPNext and HRMS are recorded separately. |
| Inspected tag/commit | Enables a reviewer to reproduce source checks. |
| Source URL | Prefer official docs and exact source files. |
| Last verified date | Makes stale guidance visible. |
| Compatibility statement | Supported, conditional, unsupported, or not yet verified. |
| Behavioral deltas | Document only differences from the shared baseline. |
| Validation evidence | Link to static/source checks and the scenario that exercises the guidance. |

Use a shared concept reference when semantics match across versions. Put only actual deltas into version overlays; avoid copying whole references per release. When a release is unsupported or unknown, route the agent to inspect installed source and label uncertainty instead of guessing.

## Discovery script contract

The first helper should be a read-only local inventory script. It may inspect filesystem and Git metadata. It should not import application code, initialize a Frappe site, open database connections, read `site_config.json`, enumerate secret values, call the network, or mutate files.

Suggested output fields: repository root/branch/dirty state, probable bench root based on directory structure, checked app names from filesystem metadata, installed code revisions if readable from Git, Python/Node/package manager markers, declared app metadata, and explicit `unknown` values. Site identity and installed-app data should be opt-in and obtained through a clearly labeled site-scoped command only after the user chooses the site. The output should redact paths if requested and must never include config contents or credentials.

This script assists inspection; it is not a trusted version detector for managed/cloud installations and must not choose a target site for writes.

## Safety and permission policy

Separate guidance by operation class:

- **Read-only:** inspect source, metadata, tests, git diff, framework docs; report what was and was not observed.
- **Local code edits:** reversible and confined to requested files; preserve unrelated work.
- **Site reads:** identify the chosen site and why; limit queries to requested records; never print secrets.
- **State changes:** migrations, fixture import/export, install/uninstall, developer-mode/config changes, data writes, backup/restore/drop, service restart, and production build/deploy each require explicit scope and environment confirmation unless already authorized.
- **Public/API code:** whitelisting is not authorization; enforce document, row, field, and publication rules at the server boundary. Treat `frappe.get_doc` and `frappe.qb.get_query` defaults as permission-sensitive; v16 Query Builder `ignore_permissions` defaults to `True`.
- **Retryable work:** define transaction, idempotency, concurrency, and failure/retry behavior before enqueueing or integrating external systems.

Document examples must use placeholders or secure interactive inputs, never reusable literal credentials. Do not require global Bench configuration when a site-specific or environment-scoped action is appropriate.

## Specialized skills policy

Candidate skills should be proposed only when all are true:

1. The workflow has a distinct trigger and user outcome.
2. The instructions can stand alone without assuming another skill gets invoked.
3. It avoids duplicating core requirements, safety rules, and version policy.
4. It has an owner, source set, supported versions, and evaluation cases.
5. Selective installation measurably reduces irrelevant context or improves a task compared with core-only.

Initial candidates are a focused code-review workflow and one maintainer-selected ERPNext business domain. Do not commit to finance vs stock vs HRMS scope until owners and scenarios are agreed. Keep app audits explicitly user-invoked or otherwise carefully scoped because broad repository scans can be expensive and can touch sensitive project content.

## Packaging and portability

- Keep standard `SKILL.md` files and referenced local resources self-contained inside each package. The standard package format does not guarantee platform behavior.
- Treat `agents/openai.yaml` as a Codex/OpenAI adapter, not canonical policy.
- Publish a concise platform matrix with tested version/client, repository and personal discovery paths, invocation behavior, installation command, and unsupported features.
- Verify each path in the target product before describing it as supported. Avoid putting client-specific frontmatter in the core unless its behavior is known in other clients.
- Do not assume installed skills can invoke each other. Each package must say when to load its own local references and provide a standalone fallback.
- Preserve the root `frappe-ai-engineer` name and existing `npx skills add ... --skill frappe-ai-engineer` path while package layout is validated. Any nested package should have a spec-compliant name matching its directory.

## Validation and evaluation components

These are separate layers with different claims:

1. **Static package validation:** required frontmatter, name/directory match, reference paths, code fence balance, duplicate/conflicting instruction checks, sensitive literal patterns, version metadata presence, and docs link validity.
2. **Source refresh review:** scripts may flag old references; a human/research workflow verifies framework claims against pinned official source. A passing link check does not prove a technical statement is true.
3. **Runtime distribution validation:** test installation, discovery, automatic trigger, manual invocation, and loading of references in each supported client/version. Keep results per platform.
4. **Agent outcome evaluation:** run the same controlled tasks with and without the skill. Score correctness, compatibility, security, business logic, safety, test quality, task completion, and costs. The detailed proposal belongs to the implementation roadmap and an eventual evaluation specification.

CI should run deterministic local checks on pull requests and scheduled source-link checks. It should not run a Bench migration against a maintainer's live site. Framework compatibility experiments belong in isolated pinned environments, with no production credentials or data.

## Key trade-offs

- **Small core vs completeness:** a small router reduces always-on tokens but depends on accurate descriptions and retrievable, relevant references. Measure activation and retrieval failures.
- **Version overlays vs drift:** deltas reduce duplication but rely on disciplined source provenance and release review. If a delta becomes large, reconsider a separate reference rather than cloning whole docs by default.
- **Scripts vs instructions:** scripts can make inventory and validation deterministic, but they expand supply-chain and execution risk. Keep scripts optional, auditable, network-free, and read-only unless a later reviewed use case justifies more.
- **Specialization vs fragmentation:** independent skills improve selective install only if boundaries are real. Underlying safety/version rules should remain centralized in source with generated/package-local distribution or a small shared policy, not manually copied many times.
- **Breadth vs measured quality:** a v14-v16 claim increases maintenance costs. Start with the support line maintainers can validate; expand only after passing checks and scenarios on each target.

## Approved decisions and remaining choices

Approved support/client/packaging decisions and planned Extension Point Intelligence are recorded in [`maintainer-decisions.md`](./maintainer-decisions.md). Remaining choices include community-reference acceptance and citation/license review, the first ERPNext specialist domain and owner, evaluation budget/providers, and whether hosted or private code is excluded from evaluation (recommended default: synthetic/public fixtures only). Specialized packages remain deferred until measured value and maintainers justify them.
