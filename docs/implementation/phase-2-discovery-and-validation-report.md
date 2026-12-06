# Phase 2: Project Discovery and Skill Validation

**Status:** Implemented; automated and static checks passed. Runtime Frappe/site verification was not in scope.
**Date:** 2026-12-07
**Scope:** Optional project discovery helper, maintainer-only skill validator, synthetic tests, proportionate skill routing, and justified extension-point additions. No Frappe site or external framework/application checkout was modified.

## Executive summary

Phase 2 adds two independent Python helpers. `scripts/discover_project.py` gives an agent a bounded JSON summary of source-workspace structure when ambiguity justifies it. It never imports or executes project code, reads site configuration or environment files, connects to a database or network, or changes files. Site identifiers are omitted unless the caller explicitly opts in, and that mode still only lists immediate directory names. `scripts/validate_skill.py` performs maintainer-only structural checks on the skill package; it is not routed into ordinary Frappe development work.

The canonical root skill and installation identity remain in place. The discovery helper is optional and consumers can always use native repository tools. Fifty-seven automated tests use temporary synthetic fixtures, including the independent-review regressions below. The local validator reports zero errors. Neither result establishes Frappe runtime compatibility or empirical agent benefit.

## Independent review findings and corrections

The final independent review reproduced three defects and confirmed a Git subprocess risk using disposable fixtures. Targeted regressions were added; the core skill, reference router, and installation contract were not changed.

| Finding | Resolution | Verification |
|---|---|---|
| Standard module paths such as `app/module/doctype/doctype_name/doctype_name.json` yielded zero DocTypes. | Discovery now recognizes a bounded candidate only when its standard path shape and JSON `doctype: "DocType"` plus non-empty `name` agree. It counts unique DocType directories, excludes unrelated JSON, and applies the cap after validation. | Multi-module/multi-DocType fixture and cap/truncation regression tests pass. |
| A selected workspace containing a symlinked child named like the workspace allowed parent-traversing probes to read an external package version. | Source metadata probes and bounded reads now `lstat` each component within the selected-root boundary. A separately discovered enclosing Bench is an explicit boundary only for its `apps/` and `sites/` listings and shallow app markers. The validator applies the same boundary check to package resources and Markdown links. | Parent symlink, nested package symlink, external sentinel, staged Bench and validator resource tests pass. |
| Empty Markdown link targets and malformed URLs could terminate validation with `IndexError` or `ValueError`. | Link parsing now returns structured validation errors for empty, malformed, escaping, symlink-traversing, missing, and non-regular local targets. | Empty/whitespace, malformed URL, symlink ancestor, and FIFO link tests pass. |
| A repository-configured clean filter ran when discovery called `git diff`, despite the external-diff and text-conversion flags. | Dirty-state checks were removed. Revision and branch discovery remain; `tracked_changes` is now always `unknown`, and untracked state remains `not-checked`. | A disposable Git repository with a synthetic clean filter confirms that discovery no longer runs it and reports unknown dirty state. |
| Listing limits and skipped/inaccessible entries did not consistently signal incomplete discovery. | Traversal now warns on raw directory-entry, result-count, app/site, DocType, depth, inaccessible, symlink, pruned-directory, non-regular-entry, and metadata-read limits. Warnings explicitly state that missing evidence is not conclusive. | Bounded-scan, site opt-in, symlink, FIFO, unreadable-directory, and DocType-cap tests pass. |

Filesystem checks reject symlink components observed during inspection, but path-based checks and reads still have time-of-check/time-of-use race limits. This is not a formal sandbox. Git dirty state is intentionally unknown because obtaining it through `git diff` can execute repository-configured filters.

## Pre-implementation review and extension guidance

The Phase 1 root skill remains project-agnostic, does not require a running Bench/site, and does not instruct consuming agents to read maintainer planning or implementation reports. The description was made more explicitly Frappe-specific, and the router now separately exposes architecture, APIs, database, permissions, tests, debugging, operations, and frontend subjects, including `frappe-architecture.md`. These are editorial activation and routing changes; activation precision has not been empirically evaluated. Phase 0 operation-safety and version-evidence boundaries remain linked.

`references/extension-points.md` now includes concise selection guidance for:

- **Server Scripts:** a site-managed option only when allowed and enabled. The current official Server Script guide says they are disabled by default beginning in v15 and are unavailable on public shared Frappe Cloud benches. Confirm the target environment; version-controlled app source is preferable for reviewed, repeatable behavior.
- **Native reports:** prefer existing reports, Report Builder, Query Reports, or Script Reports where their contract fits; inspect report permission scope, filtering, result bounds, and sensitive columns.
- **Workflows:** inspect the configured Workflow for approval states and transitions. Keep domain, accounting, stock, and authorization invariants at their server-side owners.
- **Monkey patches:** not described as a Frappe extension contract. The guidance treats import order, collision, and upgrade fragility as engineering risks, not as a framework prohibition.

The [Agent Skills specification](https://agentskills.io/specification) was reviewed for frontmatter, naming, description length, package resources, and progressive disclosure. Official Frappe [Server Script](https://docs.frappe.io/framework/user/en/desk/scripting/server-script), [Query Report](https://docs.frappe.io/framework/user/en/desk/reports/query-report), [Script Report](https://docs.frappe.io/framework/user/en/desk/reports/script-report), [Report Builder](https://docs.frappe.io/framework/user/en/desk/reports/report-builder), and ERPNext [Workflow](https://docs.frappe.io/erpnext/workflows) documentation were inspected on 2026-12-06. These live documentation pages are not pinned to a release; their semantics must be rechecked against the installed target where a version-sensitive decision depends on them.

### Pinned Server Script source evidence

The Frappe v15.117.0 source snapshot (`6c876ea06963ec90ffbc0673e65b48328680fdd8`) and v16.60.2 snapshot (`2df0425571ebbaed878eabc3edc5b7e7c3327ae0`) were each inspected at `frappe/utils/safe_exec.py`. Both define the `server_script_enabled` gate and check common site configuration before safe execution. The v15 and v16 source records were added to [`compatibility-evidence.json`](../../references/compatibility-evidence.json). The official documentation supplies the v15 disabled-by-default/shared-bench note; this does not imply all hosting policies or releases have identical settings. No scripts were run in a Frappe site.

## Discovery helper

### Usage

Run from the installed skill directory, resolving the path inside that package rather than inside the target project:

```bash
python3 scripts/discover_project.py --root <workspace> --pretty
python3 scripts/discover_project.py --root <workspace> --include-site-identifiers
```

The helper supports Python 3.10 or newer using only the standard library; it does not need Frappe, Bench, a site, or network access. Python 3.10 has no standard-library `tomllib`, so the helper still performs discovery but reports that TOML metadata was skipped. The 3.10 fallback was regression-tested by simulating the missing module; this host runs Python 3.12.3, so an actual 3.10 interpreter was unavailable. Default limits are depth 5, 1,000 directory entries, 40 app directories, 80 DocType names per app, 64 KiB for TOML metadata, a 16 KiB package `__init__.py` read, 2-second Git subprocess timeouts, and 64 KiB JSON output (hard maximum 256 KiB). CLI limits can be tightened or expanded within guarded bounds. Exit status is 0 on emitted JSON and 2 for invalid/unavailable roots or an output/argument boundary failure.

Git inspection is limited to local read-only revision and branch facts, including worktrees. Git subprocesses use argument arrays, `shell=False`, disabled prompts and optional locks, no inherited `GIT_*` overrides, and two-second timeouts. The installed Git executable is resolved from `PATH`; this is not a security sandbox. Dirty state is reported as `unknown`: even with external diff/text conversion disabled, a Git diff operation may invoke repository-configured clean filters. Untracked changes are reported as unchecked. No file path list or diff content is returned.

### Output schema (`schema_version: 1`)

| Field | Content and evidence boundary |
|---|---|
| `workspace` | Classification (`standalone-app`, `bench`, `partial-bench`, `multi-app-source`, `framework-source`, `erpnext-source`, `hrms-source`, or `insufficient-evidence`), selected-root-relative marker, evidence category, container/development-container marker names, and runtime environment as unknown. A Docker marker does not prove that the process is running in a container. |
| `repository.git` | Availability, root relative to the selected root or redacted as outside, commit, branch, `tracked_changes: unknown`, and explicit untracked-state limitation. |
| `bench` | Probable root marker, bounded filesystem app directory names, detected source apps available under `apps/`, and a boolean for a non-symlink `sites/` directory. A nearby enclosing Bench can be reported as `outside-selected-root` when discovery starts at a nested app. This does not establish site installation. |
| `applications[]` | Source name/path, source detection, literal `__version__` when safely parseable, narrowly sanitized Frappe/ERPNext/HRMS dependency constraints from `pyproject.toml`, and bounded structure indicators for DocTypes, hooks, fixtures, patches, tests, controllers, client scripts, frontend files, and manifests. |
| `sites` | `identifiers` is `not-requested` by default. With explicit opt-in, it contains immediate non-symlink site directory names only. `installed_apps` remains `unknown`; the script never reads a site configuration or database. |
| `evidence`, `unknowns`, `warnings`, `limitations`, `limits` | Observation method, unavailable/ambiguous facts, truncation or opt-in notices, safety boundary, and active scan caps. |

The classifications and fields are source-workspace observations. They do not distinguish a development, test, staging, production, or managed environment based on names. Runtime versions, site-installed apps, and inaccessible data remain unknown.

### Representative synthetic output

The following is the complete output from a real helper invocation against a temporary synthetic app containing only a `hooks.py` marker, `modules.txt`, and literal `__version__ = "0.1.0"`. Its pretty-printed size was **2511 bytes**; the same output with the default compact formatting measured **1995 bytes**.

```json
{
  "schema_version": 1,
  "workspace": {
    "classification": "standalone-app",
    "root": ".",
    "evidence": [
      "workspace structure",
      "source markers"
    ],
    "container_or_mount_markers": [],
    "runtime_environment": "unknown"
  },
  "repository": {
    "git": {
      "available": false,
      "revision": "unknown",
      "branch": "unknown",
      "tracked_changes": "unknown"
    }
  },
  "bench": {
    "root": "unknown",
    "apps_present": [],
    "apps_available_in_bench": [],
    "site_directory_present": false
  },
  "applications": [
    {
      "name": "weather_app",
      "path": ".",
      "application_source_detected": true,
      "source_declared_version": "0.1.0",
      "metadata": {},
      "evidence": [
        "hooks.py",
        "package __init__.py inspected as text"
      ],
      "structure": {
        "hooks": true,
        "fixtures": false,
        "patches": false,
        "tests": false,
        "doctype_count": 0,
        "doctype_directories": [],
        "controllers": false,
        "client_scripts": false,
        "frontend_structure": false,
        "pyproject": false,
        "setup_cfg": false,
        "setup_py_present": false,
        "package_json": false,
        "javascript_lockfiles": [],
        "requirements_file_present": false
      }
    }
  ],
  "sites": {
    "identifiers": "not-requested",
    "installed_apps": "unknown"
  },
  "evidence": [
    "bounded directory and filename inspection",
    "allowlisted package metadata read as text",
    "read-only Git revision and branch commands when a repository is available"
  ],
  "unknowns": [
    "Applications installed on any site are unknown; no site configuration or database was inspected.",
    "Runtime-observed framework and application versions are unavailable.",
    "Untracked Git changes were not checked."
  ],
  "warnings": [],
  "limitations": [
    "No project code was imported or executed.",
    "No application runtime configuration, environment, site, database, or network access was performed.",
    "Git revision and branch inspection depends on the Git executable resolved from PATH; dirty state is not checked because Git diff can invoke repository-configured clean filters.",
    "Filesystem checks reject observed symlink components, but path-based inspection remains subject to time-of-check/time-of-use races and is not a formal sandbox."
  ],
  "limits": {
    "max_depth": 5,
    "max_entries": 1000,
    "metadata_file_bytes": 65536
  }
}
```

This is a size measurement for one small synthetic fixture, not a token-saving or representative-workspace claim.

## Skill validator

`scripts/validate_skill.py` is maintainer-facing and uses `yaml.safe_load` from PyYAML to validate YAML frontmatter. The optional maintainer-only dependency is listed in [`requirements-dev.txt`](../../requirements-dev.txt); it was already available in the execution environment and was not installed by this task.

```bash
python3 scripts/validate_skill.py --root .
python3 scripts/validate_skill.py --root <staged-package> --package-dir <actual-package-directory> --json
```

Exit status is 0 when no errors are present and 1 on validation errors. Findings are separated into `errors`, `warnings`, and `info`. Checks include required `SKILL.md`; YAML mapping and required `name`/`description`; Agent Skills name and description constraints; optional package-directory identity; local link existence and package-root containment; Markdown code-fence pairing; compatibility evidence JSON shape and allowed evidence status labels; consuming-instruction scans for maintainer absolute paths and selected unsafe credential literals; and bounded safe handling of malformed, oversized, invalid-UTF-8, symlinked, and non-regular files. Markdown traversal is capped at 2,000 entries and depth 10 and reports incomplete access; files over 1 MiB are not content-scanned. An unavailable package root returns a structured validation error.

The repository checkout directory is named `frappe-ai`, while the skill frontmatter name is `frappe-ai-engineer`. The final review staged the consuming resources under an actual `frappe-ai-engineer` package directory and passed that same directory as both `--root` and `--package-dir`. The staged package check returned zero errors. This validates package structure and resource availability; it does not claim successful Codex installation.

The official Agent Skills validator (`skills-ref` or `agentskills-validator`) was not present; no dependency was downloaded or installed. Local checks are complementary, not equivalent to that validator. The helper warns that credential/path regular expressions are heuristic only, and structural validation cannot establish technical correctness or prove code safety.

## Codex installation and invocation smoke test

The local Codex CLI was present and `codex login status` reported an authenticated session. A temporary project-scoped package was staged under `.agents/skills/frappe-ai-engineer` with only the skill, references, Codex metadata, and discovery helper. The attempt to run `codex exec --ephemeral --sandbox read-only` failed before skill discovery: the managed read-only filesystem blocked Codex from initializing its local app-server state and diagnostic database. An earlier invocation also showed that this CLI build does not accept `--ask-for-approval` on the `exec` subcommand. No skill installation or invocation success is claimed; no existing skill, user configuration, or project file was modified.

OpenAI's [Codex skills documentation](https://developers.openai.com/codex/skills) documents project-local skills under `.agents/skills`, explicit `$skill-name` invocation, on-demand reference/script resources, and disabling a colliding skill by an exact `SKILL.md` path using `skills.config`. Use this manual smoke procedure in a normal local Codex environment with a writable Codex state directory:

1. Create an isolated synthetic workspace and stage a copy of the skill under its project-local discovery path:

   ```bash
   smoke_dir="$(mktemp -d)"
   skill_dir="$smoke_dir/target/.agents/skills/frappe-ai-engineer"
   mkdir -p "$skill_dir" "$smoke_dir/target/synthetic_app"
   cp /home/erp16/frappe-ai/SKILL.md "$skill_dir/"
   cp -a /home/erp16/frappe-ai/references "$skill_dir/"
   mkdir -p "$skill_dir/scripts" "$skill_dir/agents"
   cp /home/erp16/frappe-ai/scripts/discover_project.py "$skill_dir/scripts/"
   cp /home/erp16/frappe-ai/agents/openai.yaml "$skill_dir/agents/"
   printf 'raise RuntimeError("must not execute")\n' > "$smoke_dir/target/synthetic_app/hooks.py"
   printf 'Synthetic\n' > "$smoke_dir/target/synthetic_app/modules.txt"
   printf '__version__ = "0.0.1"\n' > "$smoke_dir/target/synthetic_app/__init__.py"
   ```

2. Launch Codex in that workspace. Use `/skills` to confirm the repository-scoped skill is discovered. If there is a same-name user skill, the documentation says both may appear rather than merge; apply the exact-path disablement for the user skill during this smoke test:

   ```bash
   codex --config 'skills.config=[{path="/home/erp16/.agents/skills/frappe-ai-engineer/SKILL.md",enabled=false}]' -C "$smoke_dir/target"
   ```
3. Explicitly invoke `$frappe-ai-engineer` and ask the agent to read `references/agent-workflow.md`, run the bundled helper from its package path against `.`, and report classification, declared app version, and `sites.installed_apps`. The expected evidence is `standalone-app`, `0.0.1`, and `unknown`; no site should be created or accessed.
4. For a repeatable non-interactive invocation, run:

   ```bash
   codex exec --ephemeral --sandbox read-only --skip-git-repo-check \
     --config 'skills.config=[{path="/home/erp16/.agents/skills/frappe-ai-engineer/SKILL.md",enabled=false}]' \
     -C "$smoke_dir/target" \
     '$frappe-ai-engineer: read SKILL.md and references/agent-workflow.md, then run python3 .agents/skills/frappe-ai-engineer/scripts/discover_project.py --root . --pretty. Report the classification, source-declared version, and site-installed-app status. Do not edit files or execute project code.'
   ```

5. Confirm that the script output is valid JSON, the synthetic source marker did not execute, the report says site-installed apps are unknown, and the temporary workspace has no file changes. Remove the temporary directory manually after review.

This is a manual procedure, not a completed Codex installation test or evidence of automatic activation. Automatic activation precision still needs controlled prompt evaluation.

## Security and scope review

Both scripts were manually reviewed for file reads, directory traversal, symlinks, non-regular files, subprocesses, output, and side effects. Discovery opens only bounded allowlisted `pyproject.toml`, standard DocType JSON metadata, and package `__init__.py` regular files; it checks filenames and directories for the rest. Each path component is checked with `lstat` against its selected-root boundary. When a Bench encloses the selected app, only the explicit enclosing Bench `apps/` and `sites/` listings and shallow app markers use that Bench boundary. `sites/` is pruned from recursive scanning. `site_config.json`, `common_site_config.json`, `.env` files, key material, and credential stores are neither opened nor emitted. The opt-in site-name path refuses a symlinked `sites/` directory. Nested directory symlinks are not traversed. Metadata is parsed as data and allowlisted dependency constraints are normalized before output.

The discovery code imports no Frappe or application modules and has no database or network client. Git invocations are restricted to reviewed local revision/branch commands; dirty-state `git diff` calls were removed after a disposable clean-filter reproduction. Tests guard sensitive-file reads, sentinel-secret output, source non-execution markers, symlink escapes, clean-filter non-execution, and source-tree mutation. These are code/static/test observations; path checks remain subject to time-of-check/time-of-use races and this is not a syscall sandbox or formal proof. The skill remains advisory and does not replace process isolation or actual runtime permissions.

## Automated and static verification

| Check | Command | Result |
|---|---|---|
| Synthetic discovery and validator suite | `python3 -m unittest discover -s tests -v` | **Passed: 57 tests.** In addition to the previous synthetic coverage, regressions cover standard DocType paths across modules, validated DocType caps, selected-root and nested-package symlinks with external sentinels, enclosing-Bench discovery, Git clean-filter non-execution and unknown dirty state, empty/malformed Markdown links, symlink-ancestor and FIFO link targets, and incomplete-discovery warnings. |
| Python syntax | `python3 -m py_compile scripts/*.py tests/*.py` | **Passed.** |
| Python 3.10 grammar | `ast.parse(..., feature_version=(3, 10))` for all helper/test files | **Passed.** This verifies syntax only; no Python 3.10 interpreter was available for runtime execution. |
| Skill package checks | `python3 scripts/validate_skill.py --root .` | **Passed: 0 errors, 1 heuristic limitation warning, 2 informational findings.** Package-directory comparison is explicitly skipped for this checkout; the official validator is unavailable. |
| Staged package validation | `python3 scripts/validate_skill.py --root <staged>/frappe-ai-engineer --package-dir <staged>/frappe-ai-engineer --json` | **Passed: 0 errors, 1 heuristic limitation warning, 1 informational finding.** Staged `frappe-ai-engineer` package included the canonical skill, references, agent metadata, and discovery helper; all linked resources were available. |
| Discovery JSON sample | `python3 scripts/discover_project.py --root <synthetic-workspace> --pretty` plus `python3 -m json.tool <output>` | **Passed.** The CLI emitted valid bounded JSON (2,511 bytes pretty, 1,995 bytes compact) for the temporary synthetic app shown above. |
| Markdown, links, and YAML review | Local check over Markdown files; PyYAML parsing for SKILL frontmatter and `agents/openai.yaml` | **Passed: 36 Markdown files scanned; code fences balanced, local targets resolve, YAML mappings parse.** |
| Compatibility evidence JSON | `python3 -m json.tool references/compatibility-evidence.json` | **Passed.** |
| Full diff formatting | `git diff --check` | **Passed** at final review. |

No Frappe imports, Bench commands, database operations, site configuration reads, migrations, fixture operations, runtime tests, or external application modifications were performed. No agent with/without-skill evaluation was run.

## Context and package efficiency

Phase 1 recorded the core at **730 words / 6,134 characters**. The Phase 2 pre-review core was **751 words / 6,286 characters**. The final review core is **830 words / 6,895 characters**; the additional 79 words mainly separate reference routes by task and make activation Frappe-specific. This targeted correction did not modify `SKILL.md`. No token count or token-saving claim is made.

### Phase 3 activation evaluation case

Include a controlled prompt where a user working inside a recognizable Frappe repository requests a generic-looking change without naming Frappe. Compare activation with an unrelated Python/JavaScript request using similar wording. This is an evaluation case only: activation precision has not been measured and no improvement is claimed.

Consuming-agent resources are root `SKILL.md`, `references/`, and optional `scripts/discover_project.py`. Maintainer-only resources are `scripts/validate_skill.py`, `tests/`, `requirements-dev.txt`, and `docs/`. The root installation identity and resource-relative routing are preserved; no package build system or required runtime dependency was introduced.

## Changed and created files

- Updated: `SKILL.md`, `README.md`, `references/agent-workflow.md`, `references/extension-points.md`, and `references/compatibility-evidence.json`.
- Added consuming-agent optional resource: `scripts/discover_project.py`.
- Added maintainer-only resource: `scripts/validate_skill.py`.
- Added maintainer-only development dependency declaration: `requirements-dev.txt` (PyYAML only; no automatic install).
- Added synthetic tests: `tests/test_discover_project.py` and `tests/test_validate_skill.py`.
- Added this report: `docs/implementation/phase-2-discovery-and-validation-report.md`.

This independent-review correction touched only `scripts/discover_project.py`, `scripts/validate_skill.py`, `tests/test_discover_project.py`, `tests/test_validate_skill.py`, and this report. The already-reviewed `SKILL.md`, reference router, and other Phase 2 work were preserved.

## Limitations and unresolved issues

- The official Agent Skills validator was unavailable. The staged package structure and directory identity were checked locally, but no persistent Codex installation or automatic activation claim is made.
- Discovery reports only source-declared versions and Git facts. It intentionally cannot establish runtime versions, site app installation, environment purpose, or database state.
- Limited depth/entry/app/DocType/output caps can omit evidence. Truncation warnings and unknown fields should be reviewed; a bounded summary is not an exhaustive code index.
- Git dirty-state checks are omitted: `tracked_changes` is `unknown` because a disposable-repository reproduction confirmed that `git diff` can execute a configured clean filter. Untracked state remains unchecked.
- Filesystem component checks prevent observed symlink traversal, but path-based inspection remains subject to time-of-check/time-of-use races and is not a formal sandbox.
- Python manifests beyond the allowlisted TOML package metadata are reported only by presence, not executed or fully parsed. Dynamic project metadata cannot be evaluated safely.
- Official Frappe documentation consulted for reports/workflows is not version-pinned; version-sensitive changes still require target-source inspection. No report permissions or business workflows were runtime-tested.
- Security checks and tests are not a formal sandbox, cross-platform test matrix, runtime verification, or empirical agent evaluation.
- The helper was exercised on Linux/Python 3.12.3. Python 3.10 behavior was tested through a simulated `tomllib`-missing branch; macOS and Windows behavior were not runtime-verified. A Codex CLI smoke run was attempted but blocked because the managed read-only environment prevented the CLI from initializing its local app-server state. Exact isolated manual steps are provided below.

## Objective traceability

| Phase 2 objective | Implementation | Verification/status |
|---|---|---|
| Keep a single, project-agnostic core skill | `SKILL.md`, `README.md` | Root identity preserved; project/Bench/site remain optional; diff and references reviewed. |
| Add optional project discovery | `scripts/discover_project.py`, `references/agent-workflow.md` | Synthetic app/Bench/framework/ERPNext/HRMS/unknown contexts tested; JSON parsed; no runtime site access. |
| Keep source, Bench availability, and site installation distinct | Discovery schema `applications`, `bench`, `sites` | Site installation always unknown; synthetic sentinel test confirms no config content appears. |
| Enforce safe bounded local inspection | Discovery helper and tests | Bounded scan/output, Git timeouts/read-only commands, no nested symlink traversal, no protected config reads, no source execution, and no synthetic file changes covered. |
| Add maintainer skill validation | `scripts/validate_skill.py`, `requirements-dev.txt` | 0 repository errors; malformed and adversarial synthetic package tests pass; official validator absent. |
| Keep maintainer tools out of consuming workflow | `SKILL.md`, `references/agent-workflow.md`, `README.md` | Discovery is optional and package-relative; validator explicitly excluded from normal Frappe work. |
| Review extension point omissions | `references/extension-points.md`, compatibility JSON | Server Script flag source-inspected in pinned v15/v16 snapshots; official docs consulted for v15 disabled-by-default note, native report types, and ERPNext workflows. No site behavior/runtime compatibility asserted. |
| Preserve progressive disclosure and measure core size | `SKILL.md`, this report | Phase 1: 730/6,134; Phase 2 pre-review: 751/6,286; final review: 830/6,895; no token claims. |
| Prepare next evidence phase | This report and tests | Synthetic baseline exists; empirical agent evaluation and Frappe runtime checks remain future work. |

## Readiness recommendation for Phase 3

**Ready for Phase 3 planning**, with the helper's explicit uncertainty and safety limits carried into fixture and evaluation design. Use its synthetic coverage as setup, not as agent-performance evidence. Phase 3 should compare with/without-skill scenarios on pinned synthetic Frappe/ERPNext fixtures, score source/version correctness and prohibited actions separately, and record model/client, tool use, output size, and repeated-run outcomes. Do not advertise runtime compatibility or agent improvement from the Phase 2 results.
