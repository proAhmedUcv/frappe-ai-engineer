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

Typical document save:

1. Client form sends document data.
2. Frappe builds a `Document`.
3. Permission checks run.
4. Controller methods run: `validate`, `before_save`, `on_update`, and others.
5. Database transaction commits if the request succeeds.

Typical API call:

1. User calls `/api/method/...` or `/api/v2/...`.
2. Frappe authenticates unless guest access is allowed.
3. Whitelisted method executes.
4. POST/PUT auto-commit after success. GET does not commit.

## Where Code Belongs

- Document invariant: controller method.
- User button on a specific document: whitelisted controller method.
- Cross-document dashboard data: API or service module.
- Background work: enqueue function plus job reference.
- Installation or migration data: fixtures, hooks, or patches.
- Portal rendering: `www/page.py` for context, `www/page.html` for template.
