# Bench CLI Reference

Bench commands and options can vary by version and deployment. Inspect the installed command's help or source when uncertain; do not rely on an unverified flag. Apply [`operations-safety.md`](./operations-safety.md) before execution. Site-scoped commands require an explicitly selected `--site <site>`; global commands have bench-wide impact.

## App and site lifecycle

```bash
# Create an app interactively; check installed Bench help for supported options.
bench new-app <app-name>

# Site creation prompts for administrator and database credentials when needed.
# Do not use reusable sample passwords or persist root credentials globally.
bench new-site <site-name>

# Site mutations: run only when specifically authorized for this site.
bench --site <site> install-app <app-name>
bench --site <site> uninstall-app <app-name>
bench --site <site> migrate

# Read-only site metadata inspection
bench --site <site> list-apps

# Changes bench default-site selection (bench-level state)
bench use <site>
```

`migrate` can synchronize app metadata and execute patches. `install-app`, `uninstall-app`, `new-site`, and default-site changes mutate state. Consult the installed version and the selected deployment workflow before using them.

## Development and site-scoped commands

```bash
# Starts local bench processes; confirm this is a local development environment.
bench start

# Developer Mode changes configuration. Prefer a site-level setting when supported
# and appropriate; inspect command help and apply the operations policy.
bench --site <site> set-config developer_mode 1

bench --site <site> console
bench --site <site> execute <dotted.path.to.function>

# Tests require a confirmed isolated test site/database.
bench --site <test-site> run-tests --app <app-name>

# Build/watch can create files and should be scoped to the requested checkout.
bench build --app <app-name>
bench watch
```

Do not enable Developer Mode globally as a routine prerequisite. Standard DocType source export workflows may require it; scope and authorize the configuration change, and see [`doctypes.md`](./doctypes.md).

## Maintenance, fixtures, and destructive commands

```bash
# Site/database operations; require selected target and authorization.
bench --site <site> backup
bench --site <site> restore <backup-path>
bench --site <site> clear-cache
bench --site <site> clear-website-cache
bench --site <site> mariadb

# Site or bench configuration changes; see operations-safety.md.
bench --site <site> set-config <key> <value>
bench set-config -g <key> <value>

# Destructive operation: requires explicit authorization for the exact target.
bench drop-site <site>

# Fixture export reads site data and writes app files; inspect hooks.py, scope,
# authorization, and generated diff before doing this.
bench --site <site> export-fixtures --app <app-name>
```

Restore, config changes, fixture export, cache operations, and console access have different side effects and scopes. Confirm exact installed syntax and expected effects before execution. Never place secret values in shell history or command arguments when a secure prompt or secret manager is available.
