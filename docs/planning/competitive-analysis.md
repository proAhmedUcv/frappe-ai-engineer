# Competitive Analysis

**Research date:** 2026-12-06
**Purpose:** inform design choices for `frappe-ai-engineer`, not copy another project's content or promise compatibility based on format alone.

## Findings at a glance

The Agent Skills format now provides a shared package convention: a skill directory with `SKILL.md`, required `name` and `description`, and optional `references/`, `scripts/`, and `assets/`. It does not standardize platform loading behavior, cross-skill invocation, permission models, or evaluation quality. Codex, Claude Code, GitHub Copilot, and Cursor all document skills, but their discovery paths, metadata extensions, and invocation interfaces differ.

The strongest directly comparable project is the Frappe-maintained [`frappe/skills`](https://github.com/frappe/skills), which already separates app development, code review, and explicit deep audits. Community projects demonstrate more specialized references, version coverage claims, and installer approaches. Their claimed counts, coverage, and quality percentages are publisher claims, not independently measured results.

## Maintainer direction recorded after the audit

The maintainer approved preserving this repository's canonical root skill and installation contract, targeting Frappe v15/v16 and ERPNext/HRMS v15/v16 independently, and treating v14 as best-effort and `develop` as experimental. Codex is primary; Claude Code, Cursor, and GitHub Copilot are additional targets. These are target decisions, not evidence of verified compatibility. The core remains platform-independent, and specialized packages are deferred until measurable value is demonstrated. See [`maintainer-decisions.md`](./maintainer-decisions.md).

## Sources and inspected snapshots

| Source | Snapshot inspected | Evidence and relevance |
|---|---|---|
| [Agent Skills specification](https://agentskills.io/specification) | Live specification, accessed 2026-12-06; repository history includes spec commit `217be54` (2026-08-04) | Requires `SKILL.md` and valid frontmatter. `name` is limited to 64 characters, lowercase alphanumeric/hyphens, and must match the containing skill directory. `description` is required, max 1024 characters, and should state what and when. References, scripts, assets, license, compatibility, metadata, and experimental `allowed-tools` are supported. This is the format baseline, not a cross-platform runtime guarantee. |
| [Vercel Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) | Official CLI repository docs, accessed 2026-12-06 | Confirms `npx skills add` accepts repositories, URLs, and local directories and supports selecting skill names. This verifies the README's installer command is a real ecosystem mechanism; it does not verify successful installation or discovery in every target client. |
| [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills) | Official documentation page reached from the official Codex skill docs route; accessed 2026-12-06 | Documents skill discovery and Codex-specific `agents/openai.yaml` metadata. Confirms that portable files can be paired with optional client-specific metadata. The local `agents/openai.yaml` has only display fields and a default prompt; the repository has no explicit Codex compatibility tests. |
| [Claude Code skills](https://code.claude.com/docs/en/skills) | Official docs, accessed 2026-12-06 | Documents project/personal skill loading, explicit `/skill-name` and automatic selection, resource files, and Claude-only frontmatter options. These options should not be placed in shared metadata unless clients tolerate them and the portability tradeoff is intentional. |
| [GitHub Copilot agent skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | Official docs, accessed 2026-12-06 | Supports skills across Copilot cloud agent, code review, CLI, app, and VS Code agent mode; documents `.github/skills`, `.claude/skills`, and `.agents/skills` project locations plus personal locations. Skill folders are separate from custom agent profiles and always-on instructions. |
| [Cursor 2.4 changelog](https://cursor.com/changelog/2-4) | Official changelog dated 2026-01-22 | Confirms Agent Skills in Cursor editor and CLI, automatic discovery and slash invocation, and the distinction between dynamic skills and always-on rules. The earlier `docs.cursor.com/context/skills` route now redirects to unrelated Grok docs; current Cursor path/install details were therefore not independently verified in this audit. |
| [Frappe Skills](https://github.com/frappe/skills) | Commit `959b9fc677b1bec1aa28bd63b84a2302be1caecb` (2026-08-12) and separately inspected `main` files | Official collection includes `frappe-app-dev`, `frappe-code-review`, and user-invoked `deep-app-audit`; README documents single-skill installation with `npx skills add frappe/skills --skill ...`. The app-dev router includes isolated bench/pilot and app smoke-test workflow. This validates separable workflows as feasible, not that every skill should be split. |
| [Frappe Framework](https://github.com/frappe/frappe/releases/tag/v16.63.1), [ERPNext](https://github.com/frappe/erpnext/releases/tag/v16.62.0), [HRMS](https://github.com/frappe/hrms/releases/tag/v16.60.2) | Official v16 release pages: Frappe `v16.63.1` / `042b589`; ERPNext `v16.62.0` / `76df2a3`; HRMS `v16.60.2` / `81ab63c` | Authoritative version anchors for research. Phase 0 additionally inspected pinned Frappe v15/v16 source and independently reviewed ERPNext/HRMS release metadata; this does not certify runtime compatibility. The local framework source was Frappe `16.60.2`, commit `2df0425`, and is distinct from release `v16.63.1`. |
| [Frappe Flow README](https://github.com/frappe/frappe/blob/develop/flow/README.md) | `develop` source, accessed 2026-12-06 | Describes app-root skill discovery for Flow's built-in assistant. This is a distinct product/runtime target and is not evidence that the behavior exists in released v16 Frappe. |

### Comparable community projects

| Project | Verified existence and observed approach | How to use the evidence |
|---|---|---|
| [Impertio Studio Frappe Claude Skill Package](https://github.com/Impertio-Studio/Frappe_Claude_Skill_Package/releases) | Release `v3.1.1`, commit `d83dc82` (2026-03-30); its current README claims 61 modular skills for Frappe v14-v16. | Study discovery, version labels, and workflow decomposition. The README title/count and high-accuracy claims are inconsistent or self-reported; do not treat them as measured performance. |
| [akhilkp11/frappe-erpnext-skill](https://github.com/akhilkp11/frappe-erpnext-skill) | Public default-branch page inspected 2026-12-06 (exact SHA not captured); describes 17 skills, Codex/Claude setup scripts, environment discovery, backup and smoke-check workflows. | Useful candidate for installer and operational-safety design. Counts and release claims are repository-authored; validate scripts and semantics before adoption. |
| [venetanji/erpnext-skills](https://github.com/venetanji/erpnext-skills) | Public default-branch page inspected 2026-12-06 (exact SHA not captured); describes a central ERPNext router and v14-v16 module references. | Relevant example of ERPNext business-process coverage as optional/domain-specific knowledge. Verify source facts independently. |
| [sbknext/forge-frappe-skill](https://github.com/sbknext/forge-frappe-skill) | Public default-branch page inspected 2026-12-06 (exact SHA not captured); describes independently installable playbooks, a large reference corpus, and optional MCP distribution. | Shows a modular packaging approach; corpus size does not establish correctness, context savings, or task success. |
| [frappe/skills](https://github.com/frappe/skills) vs `netchampfaris/frappe-agent-skills` | The latter repository URL redirects to the official Frappe skills repository. | Count as one source, not two competitors. |
| [esafwan/frappe_data_skill](https://github.com/esafwan/frappe_data_skill) | Public default-branch page inspected 2026-12-06 (exact SHA not captured); MCP/REST/console/database access skill adjacent to, but distinct from, engineering guidance. | Treat as a different trust boundary. A future toolkit should not bundle database or credential access into a code-engineering skill by default. |

## Comparison by capability

| Capability | Current project | Strong external pattern | Planning implication |
|---|---|---|---|
| Core Frappe engineering router | Strong coverage map across framework areas | Official `frappe-app-dev` is also a broad router | Preserve one authoritative core skill; improve accuracy and focus before splitting. |
| Focused independent workflows | No separate skill folders | Frappe separates app-dev, code review, and explicit deep-audit | Consider a small number of independently useful additions only after ownership boundaries and evaluations exist. Do not require one skill to invoke another. |
| Version awareness | No declared support matrix or source freshness metadata | Community repositories label v14-v16; official framework publishes release branches/tags | Maintain version-tagged evidence and version deltas in references. Treat community coverage as a test target, not proof. |
| Operational safety | Explicit `--site` rule, but global config, weak password examples, migration/run instructions are unguarded | Official Frappe audit workflow highlights isolated benches and smoke testing | Make read/write/production boundaries, approval requirements, and secret handling explicit. Include safe defaults in scripts. |
| Platform portability | Common `SKILL.md`, plus Codex metadata; general claim for any agent | Standard file is shared; each platform has own load paths and extensions | Keep portable instructions canonical; document and validate each platform adapter separately. |
| Context efficiency | Topic references support progressive disclosure; duplicated examples and references remain | The spec supports on-demand resources; official skills distinguish skill vs always-on rules | Measure loaded tokens and activation quality. Keep only invariant routing in entry point; move repeated and long topic material to references. |
| Validation/evaluation | No scripts or evaluation set in the repo | Skill standard publishes description optimization and evaluation guidance; official Frappe repo includes workflow scripts | Add deterministic format/link checks first; then controlled with-skill/without-skill scenarios. A passing linter is not evidence of better engineering outcomes. |
| ERPNext business knowledge | Framework-centric, with ERPNext named but little process coverage | Community ERPNext projects provide module-level knowledge | Add a specialist only where authoritative ERPNext domain evidence and benchmark cases exist (e.g., accounting or stock). |

## Recommended lessons, not copied designs

1. **Use the standard directory format, but keep the distribution contract conservative.** Common files can be copied by multiple platforms; client-specific paths/frontmatter need narrow adapters and validation.
2. **Treat specialization as workflow boundaries, not topic count.** A skill should be independently useful and have a distinct trigger, input/output, and evaluation set. Overlapping API/security/testing references should have one canonical owner.
3. **Make project discovery safer before making it more autonomous.** Prefer read-only inspection and explicit reports. Never auto-select a site from its name, expose site config, or run migrate/create/drop/restore/build merely because an agent skill is installed.
4. **Separate framework engineering from ERPNext business semantics.** Frappe primitives and ERPNext accounting, inventory, HR, and other workflows have different authorities and versioning. ERPNext rules should link to actual DocTypes/process source and state applicability.
5. **Evaluate both omissions and overreach.** Measure correct activation on matching prompts and non-activation on near-miss prompts, then score task outcomes with and without the skill. Platform support remains unverified until actual clients load and use a package.

## Source caveats

Vendor and community product surfaces are changing quickly. Official docs establish a documented capability at the access date, not a promise that every client edition, account, or plugin currently loads it. Framework release tags are snapshots; implementation-level claims need to cite the exact file and commit. Community counts and quality statements are not independent evidence.
