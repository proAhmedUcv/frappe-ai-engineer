# Controllers

Controllers add server-side logic to DocTypes via Python classes.

## File location

```
apps/<app>/<app>/<module>/doctype/<doctype_name>/<doctype_name>.py
```

## Basic controller

```python
import frappe
from frappe.model.document import Document

class Expense(Document):
    def validate(self):
        if self.amount <= 0:
            frappe.throw("Amount must be positive")

    def before_save(self):
        self.total = sum(item.amount for item in self.items)
```

The class name is the DocType name with spaces removed (e.g. "Expense Category" → `ExpenseCategory`).

## Document lifecycle hooks

Lifecycle order depends on the operation and internal path; use this as a path summary, not one universal sequence. Check the installed version's `frappe/model/document.py` and `frappe/model/naming.py` before relying on subtle ordering. The pinned v15/v16 sources inspected for this baseline are linked in the Phase 0 report.

### Insert path

The normal `insert()` path checks create permission unless bypassed, then performs validation and insertion. Relevant controller callbacks include `before_insert`, naming callbacks (`before_naming`, `autoname`, or configured naming), `before_validate`, `validate`, `before_save`, database insertion, `after_insert`, and post-save callbacks. `before_insert` precedes naming. Naming behavior varies by configured naming method. `on_update` is also part of post-save processing on insert. There is no general Python controller `after_save` callback in the inspected v15/v16 `Document` implementation; client form `after_save` and Server Script events are separate mechanisms.

### Save/update path

Normal `save()` checks write permission, runs validation/save callbacks, persists the document, and invokes post-save processing. Do not infer a callback list from the insert path; insert and update differ. Lower-level database methods can bypass controller validation and lifecycle processing.

### Submit, cancel, and update-after-submit

These are distinct state transitions with their own validation callbacks and post-save callbacks. In the inspected v15.117.0 and v16.60.2 paths, submit runs `before_validate`, `validate`, and `before_submit`, writes the document, then runs `on_update` before `on_submit`. Cancel runs `before_cancel`, writes the status change, then runs `on_cancel`. Update-after-submit validates fields allowed to change and uses `before_update_after_submit` and `on_update_after_submit`. Exact ordering may change by release and method; check target source before depending on it. `docstatus` and allowed field changes are enforced by normal document methods.

### Delete

Normal delete uses trash/delete callbacks and permission checks; exact callback order depends on the delete path. Use `frappe.delete_doc` when lifecycle behavior is required. Direct database deletion is a lower-level operation and may skip document hooks.

## Common patterns

### Set defaults before validation
```python
def before_validate(self):
    if not self.currency:
        self.currency = frappe.defaults.get_global_default("currency")
```

### Throw validation errors
```python
frappe.throw("Error message")                    # general error
frappe.throw("Message", frappe.ValidationError)  # with exception type
```

### Access current user
```python
frappe.session.user  # email of logged-in user
```

### Set field values
```python
def before_save(self):
    self.full_name = f"{self.first_name} {self.last_name}"
```

### Interact with other DocTypes
```python
def on_submit(self):
    frappe.get_doc(
        doctype="Notification Log",
        subject=f"Expense {self.name} approved"
    ).insert()
```

This example relies on normal create permission. A trusted internal workflow may use a narrowly scoped permission bypass only when its authorization boundary is explicit; see [`permissions.md`](./permissions.md).

### Access flags
```python
# Set a flag to skip validation in specific cases
doc.flags.ignore_validate = True
doc.save()
```

Use validation bypass flags only for a narrowly justified, trusted path with an explicit integrity plan. They are not a routine way to make invalid data save.

## Anti-patterns

- **Do not use `frappe.db.set_value` when the required invariant depends on document validation or lifecycle callbacks.** It performs a lower-level update and does not run the normal `validate`, `before_save`, or update hooks. It remains appropriate for deliberate internal maintenance where those effects are not required; check API behavior for the target release and preserve transaction/concurrency semantics.
  ```python
  # BAD — skips controller validation
  frappe.db.set_value("Expense", name, "status", "Approved")
  # GOOD
  doc = frappe.get_doc("Expense", name)
  doc.status = "Approved"
  doc.save()
  ```
- **Don't call `frappe.db.commit()` in controller methods or request handlers.** See the Transactions section in [database](./database.md) reference.
- **Authorize each exposed action at its actual boundary.** A whitelisted controller method is not automatically protected by the document permission checks used by `save()`. Check the document permission and any business-specific authorization before reading sensitive fields or mutating state. Keep authorization in reusable domain logic only when every caller uses that logic.
  ```python
  # BAD — check in api.py wrapper
  def _get_manager_doc(name):
      if "Expense Manager" not in frappe.get_roles(): ...
  # GOOD — check in the controller method itself
  class Expense(Document):
      @frappe.whitelist(methods=["POST"])
      def approve(self):
          self.check_permission("write")
          if "Expense Manager" not in frappe.get_roles():
              frappe.throw("Not allowed", frappe.PermissionError)
          if self.docstatus != 0:
              frappe.throw("Only drafts can be approved", frappe.ValidationError)
          self.status = "Approved"
          self.save()
  ```
- Use normal document methods to retain lifecycle checks. Add role checks only for requirements not already represented by DocType permissions; do not substitute a role-only check for document and row-level authorization.
