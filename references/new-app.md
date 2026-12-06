# New App Workflow

Creating a local app is a code-generation operation; site creation, installation, configuration, migration, and deployment are separate state changes. Apply [`operations-safety.md`](./operations-safety.md) to each operation rather than running every step automatically.

## 1. Discover the environment

Apply the proportional discovery steps in [`agent-workflow.md`](agent-workflow.md). Identify the available repository/bench roots, Frappe source/version, Python environment, dependencies, and app naming/module conventions. A Bench/site is not required to create or review app source. Inspect `bench --help` or command source if invocation details are uncertain.

## 2. Create app source

Use the installed Bench version's documented interaction. Do not assume piped prompts or flags are stable across releases:

```bash
bench new-app <app-name>
```

Review the generated files and metadata. Preserve existing workspace changes. A local app creation request authorizes this scoped source change; it does not authorize global Developer Mode, site creation, installation, or migration.

## 3. Build the feature

Read the relevant references and repository examples. Follow the standard DocType source workflow or the Custom DocType/Custom Field/Property Setter and fixture workflows described in [`doctypes.md`](./doctypes.md). Developer Mode is a configuration choice, not a universal app-creation prerequisite. Do not assume `migrate` creates source scaffolding.

## 4. Install or synchronize on a site only when authorized

If a site is required, use the exact user-selected target and verify it without exposing secrets. Site creation and `install-app` are separate mutations. `migrate` may run patches and change data; do not run it automatically because files changed. Confirm the user authorized the operation and environment first.

```bash
bench --site <explicit-site> install-app <app-name>
bench --site <explicit-site> migrate
```

Inspect the resulting metadata/schema through an authorized method and review the app diff. A successful command output alone is not proof of the feature's behavior.

## 5. Verify and report

Use static checks and, when requested and isolated, focused tests. Identify whether source review, static checks, and runtime verification were performed. Report required migrations, fixtures, app installation, configuration changes, and operational steps as separate actions with their authorization status.
