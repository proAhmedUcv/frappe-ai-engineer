# DocTypes

## Creation Rules

- Do not create DocType folders with `mkdir`.
- Create or edit the DocType JSON definition.
- Run `bench --site <site> migrate`.
- Add controller/test/client files only when needed.

Path:

```text
apps/<app>/<app>/<module>/doctype/<doctype_snake>/<doctype_snake>.json
```

Minimal JSON:

```json
{
  "doctype": "DocType",
  "name": "Service Request",
  "module": "Support",
  "engine": "InnoDB",
  "autoname": "format:SR-{####}",
  "naming_rule": "Expression",
  "fields": [
    {
      "fieldname": "subject",
      "fieldtype": "Data",
      "label": "Subject",
      "reqd": 1
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status",
      "options": "Draft\nOpen\nClosed",
      "default": "Draft"
    }
  ],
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

## Field Choices

| Need | Fieldtype |
| --- | --- |
| Short text | Data |
| Long plain text | Small Text or Text |
| Rich HTML | Text Editor |
| Number | Int or Float |
| Money | Currency |
| Date/time | Date or Datetime |
| Dropdown | Select |
| Foreign key | Link |
| Child rows | Table |
| Boolean | Check |
| File | Attach or Attach Image |

## Child Tables

Child DocType:

```json
{
  "doctype": "DocType",
  "name": "Service Request Item",
  "module": "Support",
  "istable": 1,
  "fields": [
    {
      "fieldname": "description",
      "fieldtype": "Data",
      "label": "Description",
      "reqd": 1
    }
  ]
}
```

Parent table field:

```json
{
  "fieldname": "items",
  "fieldtype": "Table",
  "label": "Items",
  "options": "Service Request Item"
}
```

Child tables inherit parent permissions. Do not add standalone permissions unless the model is not actually a child table.

## Naming

- `format:SR-{####}` for readable series.
- `field:title` when a natural unique field is stable.
- `hash` for internal records.
- `naming_series:` when users need configurable series.
- Avoid user-entered names unless business users expect to manage identifiers.

## Schema Anti-Patterns

- Do not add system fields: `name`, `owner`, `creation`, `modified`, `modified_by`, `docstatus`, `idx`.
- Do not store comma-separated values when a child table or Link is the real model.
- Do not use Data for values that should be Link, Select, Date, or Currency.
- Do not make a DocType submittable unless the business process needs draft/submit/cancel/amend.
- Do not change fieldnames casually after data exists.
