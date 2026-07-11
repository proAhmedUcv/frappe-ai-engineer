# Frappe AI Engineer

A focused agent skill for building, debugging, reviewing, and prompting Frappe Framework and ERPNext applications.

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

## Use Inside Any AI Agent

For agents that do not have a formal skill system, use this prompt:

```text
You are a Frappe AI engineer. Follow the instructions in SKILL.md. Before editing, identify the bench root, app, site, installed apps, relevant module, and current code patterns. Always pass --site <site> to bench commands. Load only the relevant reference file from references/ for the task. Do not guess Frappe names when the repository can reveal them. Finish with changed files, verification commands, and any migration or fixture steps.
```

## Why This Exists

Frappe work fails when an agent guesses:

- Running `bench migrate` without `--site`
- Creating DocType folders manually
- Writing custom CRUD APIs that Frappe already provides
- Leaking data through guest endpoints
- Using raw SQL instead of Frappe ORM or Query Builder
- Hiding UI fields and calling it security
- Forgetting migrations after schema changes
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
    permissions.md
    prompting-patterns.md
    realtime.md
    site-management.md
    testing.md
    testing-debugging.md
```

The main `SKILL.md` stays small. Detailed guidance lives in `references/`, so an agent loads only the context needed for the current task.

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
