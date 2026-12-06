# Frappe AI Engineer

An installable, platform-independent Agent Skill that gives coding agents project-aware guidance for building, extending, debugging, reviewing, and maintaining Frappe Framework projects. Frappe/ERPNext sites do not install it as an app or runtime dependency.

Most AI agents know Python and JavaScript. Frappe needs more than that: Bench context, sites, installed apps, DocType metadata, controller lifecycle, hooks, permissions, migrations, fixtures, portal pages, Desk scripts, and framework-specific testing.

This skill gives an AI agent the missing operating manual.

## Installation

Install directly from the GitHub repository:

```text
https://github.com/proAhmedUcv/frappe-ai-engineer
```

For Codex-style skill installers:

```bash
npx skills add proAhmedUcv/frappe-ai-engineer --skill frappe-ai-engineer
```

If you prefer to clone it manually:

```bash
git clone https://github.com/proAhmedUcv/frappe-ai-engineer.git
```

If your agent does not support skill installers, copy `SKILL.md` into the agent's system/developer instructions and keep the `references/` folder available as on-demand context.

## Usage

Once installed, ask your agent to use the skill by name:

```text
Use frappe-ai-engineer. Inspect this Frappe app and explain its modules, DocTypes, hooks, and safest next steps.
```

```text
Use frappe-ai-engineer. Add a DocType for customer onboarding with child checklist items, validation, permissions, and tests.
```

```text
Use frappe-ai-engineer. Review this whitelisted API for permission leaks, unsafe guest access, and Frappe anti-patterns.
```

```text
Use frappe-ai-engineer. Debug this migrate failure and fix the root cause without guessing the site name.
```

The skill is designed for progressive disclosure: the agent starts with `SKILL.md`, then reads only the relevant file from `references/` for the current task.

## Use With Other Agent Products

The canonical package is platform-independent. Product discovery paths, metadata, automatic activation, and reference loading differ by client; this repository has not runtime-verified each client integration. Codex has `agents/openai.yaml` metadata. Claude Code, Cursor, and GitHub Copilot are additional targets, not claims of tested support.

For clients without a formal skill loader, the root skill and relevant references can be supplied manually with this prompt:

```text
You are a Frappe AI engineer. Follow SKILL.md and its referenced policy. Inspect the repository and existing patterns before editing. Use only a site explicitly selected and authorized for any site-scoped command. Read only the relevant reference for the task. Do not guess version-sensitive behavior or Frappe names when source/repository evidence is available. Finish with changed files, actual verification, and any migration or fixture actions still requiring authorization.
```

## Version Policy

Declared targets are Frappe v15 and v16, with ERPNext and HRMS v15/v16 assessed independently. Frappe v14 is best-effort legacy; Frappe `develop` is experimental. Targets are not verified compatibility claims. [`references/version-compatibility.md`](references/version-compatibility.md) and its JSON record identify the limited source evidence; overall Frappe, ERPNext, HRMS, and client runtime compatibility has not been verified. The skill does not require a running Bench for source-only work.

## Why This Exists

Frappe work fails when an agent guesses:

- Running `bench migrate` without `--site`
- Confusing standard DocType source export with migration-based site synchronization
- Writing custom CRUD APIs that Frappe already provides
- Leaking data through guest endpoints
- Using raw SQL instead of Frappe ORM or Query Builder
- Hiding UI fields and calling it security
- Running migrations without checking their site scope and patch effects
- Writing tests without Frappe's test base classes

`frappe-ai-engineer` turns those pitfalls into explicit rules and reference routes.

## What It Covers

- Bench, sites, apps, and Frappe project discovery
- New-app and existing-app workflows
- DocTypes, child tables, fields, naming, and schema changes
- Controllers, lifecycle methods, validation, hooks, and permissions
- Whitelisted APIs, REST v2 patterns, and guest API safety
- ORM, Query Builder, transactions, and performance
- Hooks, fixtures, patches, install hooks, and scheduled jobs
- Background jobs, queues, realtime events, and Redis caching
- Desk scripts, portal pages, and Vue/frappe-ui frontends
- Tests, debugging flow, migrations, fixtures, and common failures
- Prompt templates for other AI coding agents

## Skill Structure

```text
frappe-ai/
  SKILL.md
  scripts/
    discover_project.py       # optional consuming-agent helper
    validate_skill.py         # maintainer-only validator
  agents/
    openai.yaml
  references/
    agent-workflow.md
    api.md
    background-jobs.md
    bench-operations.md
    caching.md
    controllers.md
    database.md
    doctypes.md
    existing-app.md
    frontend.md
    frontend-desk.md
    frontend-portal.md
    frontend-vue.md
    frappe-architecture.md
    hooks.md
    new-app.md
    operations-safety.md
    permissions.md
    prompting-patterns.md
    realtime.md
    site-management.md
    testing.md
    testing-debugging.md
    version-compatibility.md
    compatibility-evidence.json
    extension-points.md
  tests/                      # maintainer-only synthetic tests
  requirements-dev.txt        # maintainer-only validation dependency
```

The main `SKILL.md` stays small. Detailed guidance lives in `references/`, so an agent loads only the context needed for the current task.

The optional `scripts/discover_project.py` helper is bundled for consuming agents and can provide a bounded, read-only JSON summary when workspace structure is unclear. It does not replace normal repository inspection and does not read site configuration. `scripts/validate_skill.py`, `tests/`, and `requirements-dev.txt` are maintainer-only resources; they are not required to install or use the skill for Frappe work.

The discovery helper supports Python 3.10 and newer without third-party runtime dependencies. On Python 3.10, which does not include `tomllib`, it skips TOML parsing and reports that limitation; other discovery fields remain available. The maintainer validator has a separate optional PyYAML development dependency.

## More Example Prompts

```text
Use frappe-ai-engineer. Add a DocType for customer onboarding with child checklist items, validation, and tests.
```

```text
Use frappe-ai-engineer. Review this whitelisted API for permission leaks and Frappe anti-patterns.
```

```text
Use frappe-ai-engineer. Debug this migrate failure and fix the root cause without guessing the site name.
```

## Design Philosophy

- Progressive disclosure: read only the reference needed now.
- Site safety: every bench operation is explicit.
- Framework idioms: use Frappe's built-in patterns before custom code.
- Permission-first thinking: data access is product behavior.
- Prompt portability: includes reusable prompts for any AI agent.

## License

MIT
