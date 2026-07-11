# APIs

## Prefer Existing APIs First

Frappe already provides document APIs. Do not create custom endpoints for plain CRUD.

Use custom `@frappe.whitelist()` methods for:

- Business actions.
- Aggregations.
- Integrations.
- Workflows that need validation beyond CRUD.
- Data shaped specifically for a UI.

## Document Method

Use this for actions on one document:

```python
import frappe
from frappe.model.document import Document


class ServiceRequest(Document):
    @frappe.whitelist(methods=["POST"])
    def close(self, resolution: str):
        if not resolution:
            frappe.throw("Resolution is required.")
        self.resolution = resolution
        self.status = "Closed"
        self.save()
        return {"status": self.status}
```

Client:

```javascript
frm.call("close", { resolution: values.resolution }).then((r) => {
  frappe.show_alert({ message: __("Closed"), indicator: "green" });
});
```

## Module-Level Method

Use this for cross-document data:

```python
import frappe


@frappe.whitelist(methods=["GET"])
def get_service_summary(status: str | None = None):
    filters = {"status": status} if status else {}
    return {
        "count": frappe.db.count("Service Request", filters),
        "items": frappe.db.get_list(
            "Service Request",
            filters=filters,
            fields=["name", "subject", "status"],
            limit=20,
        ),
    }
```

## Guest APIs

Guest access is public. Return only what an anonymous user should see:

```python
@frappe.whitelist(allow_guest=True, methods=["GET"])
def public_status():
    return {"ok": True}
```

Do not return emails, internal IDs, private file URLs, roles, comments, or raw document dicts from guest endpoints.

## Argument Rules

- Add type hints to whitelisted parameters.
- Treat request values as untrusted.
- Validate DocType names, fieldnames, and method names if they come from the client.
- Use `frappe.only_for("Role")` or explicit permission checks for privileged operations.

## API Anti-Patterns

- Do not wrap a controller method in an API file just to call it.
- Do not write POST behavior under `methods=["GET"]`; GET requests do not auto-commit.
- Do not use `ignore_permissions=True` in user-facing endpoints unless the business case is explicit and safe.
- Do not return full `doc.as_dict()` when the UI needs a few fields.
