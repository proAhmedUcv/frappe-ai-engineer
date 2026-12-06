# DocTypes

DocTypes are the core data model in Frappe. Each DocType becomes a database table and gets auto-generated CRUD APIs, forms, and list views.

## Creating a DocType

Choose the source workflow from the DocType type and repository conventions:

- **Standard DocType**: app-owned metadata tracked in source. Frappe's developer workflow commonly creates it in Desk with Developer Mode enabled and exports its JSON/Python/JS source into the app. Directly creating or editing those source files is also valid when following the app's established structure and complete metadata conventions. Do not assume migration generates missing source scaffolding.
- **Custom DocType**: site-owned metadata created through Customize Form/DocType tooling and stored in the site database; it is not automatically app source.
- **Custom Field / Property Setter**: site-level changes to an existing DocType. Use fixtures or another repository-approved export workflow when they must be distributed with an app.
- **Fixtures**: serialized records/configuration declared by an app and explicitly exported/imported; they are distinct from standard DocType source and migration.

For standard DocTypes, inspect neighboring DocTypes, module metadata, and version-specific source conventions before adding files. Developer Mode controls source export behavior; enabling it is a configuration change and must follow [`operations-safety.md`](./operations-safety.md). Migration synchronizes app metadata and runs applicable patches on an explicitly selected site; it does not create the source definition.

File path: `apps/<app>/<app>/<module>/doctype/<doctype_name>/<doctype_name>.json`

Minimal example:
```json
{
    "name": "Expense",
    "module": "Expense Tracker",
    "doctype": "DocType",
    "engine": "InnoDB",
    "fields": [
        {
            "fieldname": "title",
            "fieldtype": "Data",
            "label": "Title",
            "reqd": 1
        },
        {
            "fieldname": "amount",
            "fieldtype": "Currency",
            "label": "Amount",
            "reqd": 1
        },
        {
            "fieldname": "status",
            "fieldtype": "Select",
            "label": "Status",
            "options": "Draft\nApproved\nRejected",
            "default": "Draft"
        }
    ],
    "autoname": "format:EXP-{####}",
    "naming_rule": "Expression",
    "is_submittable": 0,
    "permissions": [
        {
            "role": "System Manager",
            "read": 1,
            "write": 1,
            "create": 1,
            "delete": 1
        }
    ]
}
```

The standard source layout commonly includes an `__init__.py` alongside the JSON and controller:
```
apps/<app>/<app>/<module>/doctype/<doctype_name>/__init__.py
```

## Common field types

| fieldtype | Use for |
|-----------|---------|
| Data | Short text (140 chars) |
| Small Text | Multi-line text |
| Text Editor | Rich text (HTML) |
| Int | Integer |
| Float | Decimal |
| Currency | Money amounts |
| Date | Date only |
| Datetime | Date + time |
| Select | Dropdown (options separated by `\n`) |
| Link | Foreign key to another DocType |
| Table | Child table (one-to-many) |
| Check | Boolean (0/1) |
| Attach | File attachment |

## Naming patterns

- `autoname: "format:EXP-{####}"` — sequential (EXP-0001, EXP-0002)
- `autoname: "field:title"` — use field value as name
- `autoname: "hash"` — random hash
- `autoname: "naming_series:"` — user-configurable series
- `autoname: "prompt"` — user enters name manually

## Child DocTypes

For one-to-many relationships (e.g. Expense Items inside an Expense):

1. Create a child DocType JSON with `"istable": 1`
2. Add a `Table` field in the parent pointing to it:
```json
{
    "fieldname": "items",
    "fieldtype": "Table",
    "label": "Items",
    "options": "Expense Item"
}
```

Child DocType must have `"istable": 1` and no permissions (inherits from parent).

## Synchronizing a changed schema

After source changes, verify the diff and use an isolated or otherwise authorized site to synchronize metadata when required. `migrate` can apply schema changes and patches and is a site mutation; it is not an automatic harmless verification step. Obtain authorization for that site operation under [`operations-safety.md`](./operations-safety.md).

When migration is required and authorized, the command shape is:
```bash
bench --site <explicit-site> migrate
```

## Other useful JSON keys

```json
{
    "sort_field": "modified",
    "sort_order": "DESC",
    "track_changes": 1,
    "is_submittable": 1
}
```

These are illustrative metadata values; confirm each property and its semantics in the target release and neighboring DocTypes.

Submittable DocTypes get a `docstatus` field automatically: `0` = Draft, `1` = Submitted, `2` = Cancelled. Users cannot edit submitted documents — they must cancel and amend.

Do NOT add `creation`, `modified`, `owner`, `modified_by`, or `docstatus` as fields — Frappe creates these automatically.
