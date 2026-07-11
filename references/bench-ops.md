# Bench Operations

## Rules

- Use bare `bench`.
- Always use `--site <site>` for site operations.
- Do not run bare `bench migrate`, `bench console`, or `bench run-tests`.
- Check whether a server is already running before starting another one.
- Run `bench start` only in a background process when needed by the task.

## Site And App

```bash
bench --site <site> list-apps
bench --site <site> install-app <app>
bench --site <site> uninstall-app <app>
```

## Migration

```bash
bench --site <site> migrate
bench --site <site> clear-cache
```

Run migrate after:

- DocType JSON changes.
- Patch changes that need execution.
- Fixture changes that affect schema or metadata.

## Fixtures

After changing exported fixtures in the UI:

```bash
bench --site <site> export-fixtures
```

Then inspect the generated JSON diff.

## Tests

```bash
bench --site <test-site> run-tests --app <app>
bench --site <test-site> run-tests --doctype "<DocType>"
bench --site <test-site> run-tests --module <python.module.path>
```

## Console

Use only with explicit site:

```bash
bench --site <site> console
```

## Background Workers

For queued job issues, inspect logs and worker process state. Prefer reproducing the enqueued function directly in a test or console before changing queue configuration.
