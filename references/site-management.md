# Site Management

Site selection and operations are governed by [`operations-safety.md`](./operations-safety.md). Never infer the intended target from a site name, folder name, app name, or ordering.

## Discovering and selecting a site

Repository inspection may show site directory names, but a name does not prove environment, ownership, or installed apps. Do not enumerate sites by repeatedly querying them until a matching app is found. Ask the user or use an explicitly authorized site. Then verify only the necessary non-sensitive metadata:

```bash
bench --site <explicit-site> list-apps
```

Do not print site or common configuration contents. Site-level reads still require an authorized target; protect business records and secrets.

## Creating or configuring a site

Use the installed Bench version's help/source to confirm supported prompts/options. Site creation may prompt for database and Administrator credentials. Enter them through a secure interactive prompt or managed secret mechanism; never use reusable literal examples, command-line secret values, or persistent global root-password configuration.

```bash
bench new-site <site-name>
```

Creating a site and setting Developer Mode are state changes. Confirm scope, environment, required credentials, and recovery expectations under [`operations-safety.md`](./operations-safety.md). Do not use a site-name convention as proof that it is disposable or safe.

## Other site operations

Examples below show command shape only; verify exact options with installed Bench before use and get authorization appropriate to the operation:

```bash
bench --site <explicit-site> list-apps
bench --site <explicit-site> backup
bench --site <explicit-site> restore <backup-path>
bench --site <explicit-site> clear-cache
bench --site <explicit-site> console
bench --site <explicit-site> execute <dotted.path.to.function>
bench --site <explicit-site> set-config <key> <non-secret-value>
```

`execute` runs application code in site context and may write or commit. Use it only for a reviewed, authorized function; do not treat it as inherently read-only. Avoid credential-bearing arguments. Global config, app install/uninstall, migration, site drop, restore, and production service operations are covered by the operation classes in [`operations-safety.md`](./operations-safety.md).
