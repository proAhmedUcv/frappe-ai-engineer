# Whitelisted APIs

Whitelisted methods may read or mutate site state. Apply [`operations-safety.md`](./operations-safety.md) before running calls against a site; whitelisting is not user authorization.

## Preferred: Methods in DocType controllers

Place a whitelisted method in the controller when the behavior belongs to that DocType; use an app API module for cohesive cross-document behavior. Whitelisting makes a method routable through Frappe's RPC layer. It does not by itself authorize the user for the document, row, fields, or business action. Confirm supported decorator options and routes against the target Frappe release.

### Doc-level methods (on a specific document)

```python
# apps/<app>/<app>/<module>/doctype/expense/expense.py

import frappe
from frappe.model.document import Document

class Expense(Document):
    @frappe.whitelist(methods=["POST"])
    def approve(self):
        self.check_permission("write")
        if self.docstatus != 0:
            frappe.throw("Only draft expenses can be approved", frappe.ValidationError)
        if "Expense Approver" not in frappe.get_roles():
            frappe.throw("Not permitted", frappe.PermissionError)
        self.status = "Approved"
        self.save()
        return self.status
```

Call from client JS:
```javascript
frappe.call({
    method: "approve",       // just the method name
    doc: frm.doc,
    callback(r) { console.log(r.message); }
});
// or
frm.call("approve");
```

Call from HTTP (v2 API):
```
POST /api/v2/document/Expense/EXP-0001/method/approve/
```

Confirm the exact route and method allowance against the target release's API documentation; client RPC is another supported call path.

### DocType-level functions (module root)

```python
# apps/<app>/<app>/<module>/doctype/expense/expense.py

import frappe

@frappe.whitelist(methods=["GET"])
def get_expense_summary(status=None):
    filters = {"status": status} if status else {}
    return frappe.get_list(
        "Expense", filters=filters, fields=["name", "title", "amount"], limit_page_length=100
    )
```

This example is authenticated and applies the caller's normal list permissions. Validate and bound externally supplied filters in real endpoints. `get_all`, `frappe.db.get_all`, direct Query Builder queries, and `frappe.get_doc` do not automatically enforce every relevant read permission. For a document loaded with `get_doc`, call `doc.check_permission("read")` before exposing protected data; separately consider field-level permissions and business/publication rules.

Call from client JS:
```javascript
frappe.call({
    method: "myapp.mymodule.doctype.expense.expense.get_expense_summary",
    type: "GET",
    args: { status: "Draft" },
    callback(r) { console.log(r.message); }
});
```

The HTTP route for a module-level function uses its dotted method path; verify the API version and route format against the target release rather than assuming a DocType-based URL.

## Standalone API files (for non-DocType logic)

Use only when logic doesn't belong to any DocType:

```python
# apps/<app>/<app>/api.py
import frappe

@frappe.whitelist(methods=["GET"])
def get_dashboard_data():
    return {
        "items": frappe.get_list(
            "Expense", fields=["name", "title"], limit_page_length=100
        )
    }
```

This returns only the caller's permission-filtered rows and bounds the result. If an aggregate is required, calculate it over an explicitly authorized row set or apply a reviewed permission-aware query. Do not expose this example as a public dashboard without an explicit guest/public-data policy.

For larger apps, organize by feature:
```
apps/<app>/<app>/api/
    __init__.py
    expenses.py
    reports.py
```

## Allow guest access

```python
@frappe.whitelist(allow_guest=True, methods=["GET"])
def public_endpoint():
    return {"message": "Public information only"}
```

Without `allow_guest=True`, the endpoint requires authentication. Guest access still requires server-side input validation, bounded output, explicit public eligibility, field minimization, and safe missing-record behavior. Do not use a client-side filter as the security boundary.

## Argument handling

- Add useful type hints where supported, but treat all request values as untrusted. Type hints do not replace validation, authorization, normalization, or bounds checking:
```python
@frappe.whitelist()
def create_expense(title: str, amount: float, tags: list | None = None):
    # Validate length, numeric range, allowed tags, and caller authorization.
    ...
```

- Use `frappe.form_dict` for raw request data:
```python
data = frappe.form_dict
```

## Return values

- Return a dict/list → auto-serialized to JSON under `{"message": <return_value>}`
- For custom HTTP responses:
```python
frappe.response["meta"] = meta
```

## Built-in document APIs (v2)

Frappe provides CRUD APIs automatically via `/api/v2/document/` — no need to write them. Requires **Frappe v15+**.

```
GET    /api/v2/document/<DocType>                          # list (with filters, fields, order_by, limit)
POST   /api/v2/document/<DocType>                          # create
GET    /api/v2/document/<DocType>/<name>/                  # read
PUT    /api/v2/document/<DocType>/<name>/                  # update
DELETE /api/v2/document/<DocType>/<name>/                  # delete
GET    /api/v2/document/<DocType>/<name>/copy              # copy doc
POST   /api/v2/document/<DocType>/<name>/method/<method>/  # call doc method
POST   /api/v2/method/<DocType>/<method>                   # call doctype level method
GET    /api/v2/doctype/<DocType>/meta                      # get DocType meta
GET    /api/v2/doctype/<DocType>/count                     # count records
```

### List query params
`fields` (JSON list), `filters` (JSON dict/list), `order_by`, `start`, `limit` (default 20), `group_by`.

In the inspected Frappe v16.60.2 implementation, list responses include a `has_next_page` boolean. Confirm the response shape against the target release.

Only create custom `@frappe.whitelist()` endpoints for logic that goes beyond CRUD.

## Specify HTTP methods

Declare the narrowest allowed HTTP methods supported by the target release. Read-only methods should use GET; mutations should use POST (or the method appropriate to the documented contract). Frappe request transaction behavior is method- and context-dependent; inspect the target release and [`database.md`](./database.md) instead of relying on an assumed commit rule.

```python
@frappe.whitelist(methods=["GET"])
def get_dashboard_data(): ...

@frappe.whitelist(methods=["POST"])
def submit_entry(name: str): ...

```

Avoid mixed read/write methods. Do not permit state changes through GET. Framework-level request-method checks and transaction behavior do not replace application authorization or validation.

## Anti-patterns

- **Don't wrap doc methods in standalone APIs.** If the controller has `@frappe.whitelist()` on a method, clients call it directly via `frm.call("approve")` or the target-version document-method route. Don't create a separate `api.py` function that just fetches the doc and calls the same method.
- **Don't put doc-scoped logic in standalone APIs.** If the function fetches one doc, validates the caller, and acts on that doc — it belongs as a doc-level `@frappe.whitelist()` method, not in `api/`. Reserve standalone APIs for cross-document operations, aggregations, or endpoints with no document context.
- **Don't leak sensitive fields in guest APIs.** With `allow_guest=True`, only return fields guests need. Never expose `user` (email), internal IDs, or permission-sensitive data.
- Test authenticated and guest paths separately, including denied users, inaccessible documents, disallowed fields, malformed identifiers, and unpublished/private records. Whitelist, HTTP method constraints, and document retrieval each have distinct semantics.
