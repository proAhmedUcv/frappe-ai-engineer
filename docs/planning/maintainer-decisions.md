# Maintainer Decisions

**Recorded:** 2026-12-06
**Status:** Approved for Phase 0 and subsequent planning

These decisions were provided by the maintainer and are policy, not findings inferred from repository evidence.

| Area | Approved decision |
|---|---|
| Canonical package | Preserve `frappe-ai-engineer` as the canonical core skill and keep the existing installation contract and root `SKILL.md` structure through Phase 0. |
| Framework targets | Target Frappe v15 and v16 as primary release lines. Treat Frappe v14 as legacy best-effort and `develop` as experimental. Do not advertise a line as verified until sufficient evidence exists. |
| ERP applications | Target ERPNext and HRMS v15/v16, with each application's compatibility assessed independently. |
| Agent clients | OpenAI Codex is the primary development and verification client. Claude Code, Cursor, and GitHub Copilot are additional targets. |
| Portability | Keep the canonical core platform-independent. Preserve progressive disclosure and context efficiency. |
| Language | English for canonical technical instructions, references, scripts, and documentation. |
| Modularity | Defer specialized skill packages until later phases. Prefer maintainability, correctness, security, and measurable engineering value over package count. |
| Phase boundary | Phase 0 corrects existing guidance and establishes operational/version evidence baselines. It does not add discovery scripts, specialized skills, evaluation infrastructure, or CI. |

## Approved Phase 1 capability and implementation status

**Extension Point Intelligence** was approved for Phase 1. Phase 1 implements it as instructional guidance in `references/extension-points.md`, with version-sensitive claims routed through `references/version-compatibility.md`. It guides agents to consider native configuration, Custom Fields, Property Setters, hooks, document events, client scripts, class extensions, class overrides, and app-owned controllers/modules, prioritizing source evidence, upgrade compatibility, and preservation of existing behavior. This instructional implementation has not been empirically evaluated across agents or runtime-tested against Frappe sites.

## Evidence boundary

The decisions define targets and direction. They do not establish that Frappe, ERPNext, HRMS, or any client product is runtime-verified. The Phase 0 implementation report records source-inspected snapshots and outstanding validation separately.
