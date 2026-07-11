# Database And ORM

## Reads

```python
doc = frappe.get_doc("Service Request", name)
subject = frappe.db.get_value("Service Request", name, "subject")
rows = frappe.db.get_list(
    "Service Request",
    filters={"status": "Open"},
    fields=["name", "subject", "status"],
    order_by="creation desc",
    limit=20,
)
```

## `get_list` vs `get_all`

- `frappe.db.get_list`: respects user permissions. Prefer for user-facing APIs.
- `frappe.db.get_all`: ignores permissions. Use for internal trusted logic.

## Writes

```python
doc = frappe.get_doc({
    "doctype": "Service Request",
    "subject": "New request",
})
doc.insert()

doc.status = "Open"
doc.save()
```

Use `frappe.db.set_value` for narrow technical updates, counters, cached values, or fields that do not need controller validation. Avoid it for business transitions.

## Query Builder

Use Query Builder for joins, aggregates, OR filters, and complex conditions:

```python
query = frappe.qb.get_query(
    "Service Request",
    fields=["status", {"COUNT": "name", "as": "count"}],
    group_by="status",
    ignore_permissions=False,
)
rows = query.run(as_dict=True)
```

For lower-level PyPika style in existing code:

```python
ServiceRequest = frappe.qb.DocType("Service Request")
rows = (
    frappe.qb.from_(ServiceRequest)
    .select(ServiceRequest.name, ServiceRequest.status)
    .where(ServiceRequest.status == "Open")
    .limit(20)
).run(as_dict=True)
```

## Transactions

Frappe manages transactions:

- POST/PUT web requests commit on success.
- GET requests do not commit.
- Background jobs commit on success.
- Patches commit on success.
- Uncaught exceptions roll back.

Use savepoints for partial rollback:

```python
frappe.db.savepoint("before_external_sync")
try:
    sync()
except Exception:
    frappe.db.rollback(save_point="before_external_sync")
    raise
```

## Performance Rules

- Avoid query-in-loop patterns.
- Fetch related records in batches.
- Select only fields needed by the UI.
- Paginate lists.
- Use `count` for counts, not full row loading.
- Use unbuffered cursors for very large exports.

## SQL Rule

Use raw SQL only when ORM or Query Builder cannot express the query. Always parameterize values.
