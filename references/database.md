# Database & ORM

Database reads/writes and test commands have different scope and side effects. Apply [`operations-safety.md`](./operations-safety.md) before any site/database operation.

## Reading data

```python
# Get single document (loading does not by itself authorize a read)
doc = frappe.get_doc("Expense", "EXP-0001")
doc.check_permission("read")  # when exposing it to a caller

# Lower-level field access: decide authorization explicitly
amount = frappe.db.get_value("Expense", "EXP-0001", "amount")

# Lower-level field access: decide authorization explicitly
name, amount = frappe.db.get_value("Expense", "EXP-0001", ["name", "amount"])

# Get all matching records
expenses = frappe.db.get_all("Expense",
    filters={"status": "Draft"},
    fields=["name", "title", "amount", "link_field.field"],
    order_by="creation desc",
    limit=20
)

# Permission-aware list (field-level permission still matters)
expenses = frappe.get_list("Expense", filters={"status": "Draft"}, fields=["name", "title", "amount"])

# Count
count = frappe.db.count("Expense", {"status": "Draft"})

# Check existence
exists = frappe.db.exists("Expense", "EXP-0001")
exists = frappe.db.exists("Expense", {"title": "Lunch", "status": "Draft"})
```

## `get_all` vs `get_list`

- `frappe.get_list` / `frappe.db.get_list` — permission-aware row retrieval for the current user; select only required fields and separately consider field-level permissions.
- `frappe.get_all` / `frappe.db.get_all` — bypasses row permissions. Use only within a trusted, bounded operation with explicit authorization and a complete business/public filter.
- `frappe.db.get_value`, `exists`, and `count` are lower-level helpers; do not assume they enforce the caller's document or row permissions.

Prefer permission-aware APIs at user-facing boundaries. Trusted internal code may use lower-level reads when the boundary and intended data scope are explicit.

## Writing data

```python
# Create
doc = frappe.get_doc({"doctype": "Expense", "title": "Lunch", "amount": 50})
doc.insert()

# Update via doc
doc = frappe.get_doc("Expense", "EXP-0001")
doc.amount = 75
doc.save()

# Lower-level update (does not run the normal document validation/lifecycle callbacks)
# Use only when that bypass is intentional and data integrity/concurrency are handled.
frappe.db.set_value("Expense", "EXP-0001", "amount", 75)

# Lower-level bulk update; not equivalent to saving each document.
frappe.db.set_value("Expense", {"status": "Draft"}, "status", "Cancelled")
```

Normal `doc.save()`, `submit()`, and `cancel()` preserve document lifecycle and permission checks. `db_set`, `set_value`, Query Builder updates, raw SQL, and other direct database operations can bypass validation, hooks, permission checks, and state-transition rules. They remain valid for carefully scoped internal maintenance or bulk operations when those effects are deliberately unnecessary; account for atomicity, concurrency, audit trail, cache invalidation, and retries. Never present them as equivalent to a document save.

## Filters syntax

```python
# Dict style (simple equality)
filters = {"status": "Draft", "amount": 100}

# List style (operators)
filters = [
    ["status", "=", "Draft"],
    ["amount", ">", 50],
    ["title", "like", "%lunch%"],
    ["creation", "between", ["2024-01-01", "2024-12-31"]]
]

# Supported operators: =, !=, >, <, >=, <=, like, not like, in, not in, between, is (for NULL)
```

## `frappe.qb.get_query` (version-sensitive API)

Use only after checking availability, signature, and permission behavior in the target version. The API differs across releases. In the inspected v15.117.0 source, `Engine.get_query` has no `ignore_permissions` option and does not apply row permissions. In the inspected v16.60.2 source, `ignore_permissions` exists and defaults to `True`; set it to `False` when its documented permission filtering is appropriate. For a portable permission-aware list, prefer `frappe.get_list`. These source snapshots do not establish every minor release's behavior. Docs: https://docs.frappe.io/framework/get_query

```python
# Basic usage
query = frappe.qb.get_query("User", fields=["name", "email"], filters={"enabled": 1})
users = query.run(as_dict=True)

# Linked document fields (auto-joins via dot notation)
query = frappe.qb.get_query("Sales Order",
    fields=["name", "customer.customer_name as customer_name"],
    filters={"customer.territory": "North America"}
)

# Child table fields
query = frappe.qb.get_query("Sales Order",
    fields=["name", {"items": ["item_code", "qty", "rate"]}],
    filters={"items.item_code": "Item A"},
    distinct=True
)

# Aggregations
query = frappe.qb.get_query("Expense",
    fields=["category", {"SUM": "amount", "as": "total"}],
    group_by="category"
)

# OR conditions
query = frappe.qb.get_query("User", filters=[
    ["first_name", "=", "Admin"],
    "or",
    ["first_name", "=", "Guest"],
])

# Pagination
query = frappe.qb.get_query("User", fields=["name"], limit=20, offset=40)

# Frappe v16 API only: opt in to its supported permission checks.
query = frappe.qb.get_query("Expense", ignore_permissions=False)

# Locking/for-update options are version- and database-dependent; inspect support
# and define transaction/concurrency behavior before using them.

# Large datasets — iterate without loading all into memory
# Confirm unbuffered-cursor availability and transaction/database support first.
with frappe.db.unbuffered_cursor():
    for row in query.run(as_iterator=True, as_dict=True):
        process(row)
```

### When to use what

| Need | Use |
|------|-----|
| Simple CRUD, single doc | `frappe.get_doc`, `frappe.db.get_value`, `frappe.db.set_value` |
| User-facing list with simple filters | `frappe.get_list` / `frappe.db.get_list` |
| Trusted internal list intentionally bypassing row permissions | `frappe.get_all` / `frappe.db.get_all`, with bounded scope |
| Joins, aggregations, OR logic, child table queries | `frappe.qb.get_query` |
| Composable query — pass query object to other functions to add clauses | `frappe.qb.get_query` |

The lower-level `frappe.qb.from_(...)` SQL builder constructs queries; it is not a permission-aware DocType API. Apply an explicit authorization and row-scope strategy before returning results. A field list or filter is not authorization.

## Transactions

Frappe manages transactions by execution context, but exact behavior depends on framework version and request/job/test/patch path. The inspected v15.117.0 and v16.60.2 request handlers commit successful mutating HTTP methods and do not commit ordinary GET requests by default; do not generalize this to every execution context or method without checking its implementation.

- Successful write request, background job, and patch transactions have framework-managed behavior; verify the exact transaction owner and exception handling for the target version/context.
- Uncaught exceptions do not universally imply that every external side effect or explicit commit is rolled back. A database rollback cannot undo emails, external API calls, or already committed work.

Do not add manual commits to ordinary request/controller logic. Use explicit commits only where the execution contract requires them and the boundary is designed for partial failure. For jobs that depend on committed writes, prefer supported enqueue-after-commit patterns when available. Use savepoints only within a transaction and understand that their rollback is database-scoped.

```python
# Use savepoints for partial rollback within a transaction
frappe.db.savepoint("before_risky_op")
try:
    ...
except Exception:
    frappe.db.rollback(save_point="before_risky_op")
```

## PyPika query builder (`frappe.qb`)

You may encounter `frappe.qb.DocType("...")` in existing codebases — this is the lower-level PyPika builder. It constructs SQL and does not automatically enforce document permissions. Prefer a permission-aware API where appropriate; otherwise establish authorization and row scope explicitly. Preserve the established style when editing code:

```python
Expense = frappe.qb.DocType("Expense")
query = (
    frappe.qb.from_(Expense)
    .select(Expense.name, Expense.amount)
    .where(Expense.status == "Draft")
    .orderby(Expense.creation, order=frappe.qb.desc)
    .limit(20)
)
results = query.run(as_dict=True)
```

## Anti-patterns

- **Don't use raw SQL when `frappe.qb` works.** Prefer the query builder for UPDATE/INSERT. Use `frappe.db.sql` only for queries `frappe.qb` cannot express (CTEs, etc.).
  ```python
  # BAD
  frappe.db.sql("UPDATE `tabExpense` SET `amount` = `amount` + 1 WHERE name = %s", (name,))
  # GOOD
  Expense = frappe.qb.DocType("Expense")
  frappe.qb.update(Expense).set(Expense.amount, Expense.amount + 1).where(Expense.name == name).run()
  ```
  Query Builder writes are still direct database updates: they do not run document validation/lifecycle callbacks or automatically authorize the caller.
- **Don't make multiple queries when one will do.** Use OR filters via `frappe.qb.get_query` instead of chaining `frappe.db.get_value(...) or frappe.db.get_value(...)`.
- **Use `frappe.db.delete` for bulk deletion only when bypassing per-document permissions and `on_trash`/`after_delete` hooks is explicitly intended and authorized.** It runs a direct delete query. Use `frappe.delete_doc` when document permissions and lifecycle behavior must run, while accounting for transaction size and partial failure.
- **Batch-fetch related records instead of querying in a loop.**
  ```python
  # BAD — N+1
  for exp in expenses:
      exp.category_label = frappe.db.get_value("Expense Category", exp.category, "label")
  # GOOD
  cat_ids = {e.category for e in expenses if e.category}
  cat_map = {c.name: c.label for c in frappe.get_all("Expense Category", filters={"name": ["in", list(cat_ids)]}, fields=["name", "label"])}
  for exp in expenses:
      exp.category_label = cat_map.get(exp.category)
  ```
