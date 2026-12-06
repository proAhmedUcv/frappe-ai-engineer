# Frappe Architecture

## Mental Model

Frappe is a metadata-driven full-stack framework:

- A bench contains apps, sites, config, logs, and process definitions.
- An app contains Python packages, DocTypes, hooks, web assets, portal pages, and tests.
- A site contains database configuration, installed apps, files, private files, and site config.
- A DocType defines a data model, generated database table, permissions, forms, lists, and API surface.
- Controllers add behavior to DocTypes.
- Hooks connect app code to framework events.

## Bench Layout

```text
frappe-bench/
  apps/
    frappe/
    erpnext/
    custom_app/
  sites/
    common_site_config.json
    site.localhost/
      site_config.json
  Procfile
```

## App Layout

```text
apps/custom_app/
  custom_app/
    hooks.py
    modules.txt
    custom_module/
      doctype/
        sales_request/
          sales_request.json
          sales_request.py
          sales_request.js
          test_sales_request.py
    www/
      portal_page.html
      portal_page.py
  pyproject.toml
```

## Request And Document Flow

Typical normal document save (exact callback order varies by operation and release):

1. Client form sends document data.
2. Frappe builds a `Document`.
3. Authentication and relevant document/operation permission checks run; custom APIs still need explicit authorization.
4. Controller methods and document lifecycle callbacks run. See [`controllers.md`](./controllers.md) and inspect target source for ordering.
5. Transaction handling depends on request method and execution context; it is not a universal guarantee for external effects or every path.

Typical API call:

1. User calls `/api/method/...` or `/api/v2/...`.
2. Frappe authenticates unless guest access is allowed.
3. Whitelisted method executes; whitelisting alone is not authorization.
4. Transaction handling follows the target version and request context. See [`database.md`](./database.md).

## Where Code Belongs

- Document invariant: controller method.
- User button on a specific document: whitelisted controller method.
- Cross-document dashboard data: API or service module.
- Background work: enqueue function plus job reference.
- Installation or migration data: fixtures, hooks, or patches.
- Portal rendering: `www/page.py` for context, `www/page.html` for template.
